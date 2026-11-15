"""Aprendizado: o modelo de imitação, o gravador de partidas e o torneio
campeã x desafiante."""

import json
import os
import shutil
import threading
import time
from pathlib import Path

import numpy as np

from . import regua
from .config import ACOES, ARQUIVO_DESAFIANTE, ARQUIVO_MODELO, ARQUIVO_TORNEIO, PASTA_GRAVACOES
from .conectoma import CAMADAS_CONECTOMA, RedeConectoma
from .estimulos import VERSAO_HUD, LeitorHUD
from .olho import cinza, tamanho_entrada


class Imitacao:
    """O cérebro treinado: olho -> ... -> zonas de comando. Duas arquiteturas:

    - "mlp": rede pequena olho -> 64 interneurônios inventados -> teclas;
    - "conectoma": a fiação real da mosca (ver mosca/conectoma.py).

    Treinado pelo `treinar.py` com as partidas gravadas (suas e da mosca).
    """

    def __init__(self, pesos):
        self.arquitetura = str(pesos["arquitetura"]) if "arquitetura" in pesos else "mlp"
        if self.arquitetura == "conectoma":
            nomes = ["A", "a", "bc", "bd", "R", "r", *CAMADAS_CONECTOMA]
            self.rede = RedeConectoma({k: pesos[k] for k in nomes})
            self.w1 = pesos["A"]  # entrada: confere o olho abaixo
            self.grupos = {k: pesos[f"grupos_{k}"] for k in ("visual", "central", "descendente")}
        else:
            self.w1, self.b1 = pesos["w1"], pesos["b1"]
            self.w2, self.b2 = pesos["w2"], pesos["b2"]
        self.media, self.desvio = pesos["media"], pesos["desvio"]
        self.acoes = [str(a) for a in pesos["acoes"]]
        self.n_quadros = int(pesos["n_quadros"])
        self.metodo = str(pesos["metodo"]) if "metodo" in pesos else "imitação"
        # Modelos de antes do olho v2 não guardam a versão: são do olho 1
        self.versao_olho = int(pesos["versao_olho"]) if "versao_olho" in pesos else 1
        if self.w1.shape[0] != tamanho_entrada(self.versao_olho):
            raise ValueError(f"o modelo não bate com o olho versão {self.versao_olho}")
        self.treino_id = None  # número do treino no Supabase, se foi registrado
        self.papel = None  # "campeã" ou "desafiante", quando está num torneio

    @classmethod
    def carregar(cls, arquivo=ARQUIVO_MODELO):
        if not Path(arquivo).exists():
            return None
        with np.load(arquivo) as pesos:
            modelo = cls({k: pesos[k] for k in pesos.files})
        info = Path(arquivo).with_suffix(".json")  # escrito pelo treinar.py
        if info.exists():
            modelo.treino_id = json.loads(info.read_text()).get("treino_id")
        return modelo

    def interneuronios(self, x):
        return np.maximum(0, ((x - self.media) / self.desvio) @ self.w1 + self.b1)

    def atividades(self, x):
        """Atividade de cada camada (conectoma: visual, central, descendente) e as
        probabilidades das teclas. O painel acende os neurônios reais com isto."""
        if self.arquitetura == "conectoma":
            f = self.rede.frente((x - self.media) / self.desvio)
            return {"visual": f["v"], "central": f["c2"], "descendente": f["d"], "prob": f["prob"]}
        z = self.interneuronios(x) @ self.w2 + self.b2
        return {"prob": 1 / (1 + np.exp(-np.clip(z, -30, 30)))}

    def prever(self, x):
        """Probabilidade de cada tecla estar apertada, na ordem de self.acoes."""
        return self.atividades(x)["prob"]


class Gravador:
    """Guarda (tela reduzida, teclas apertadas) enquanto alguém joga: você
    (gravacoes/) ou a mosca sozinha (gravacoes_mosca/).

    Salva em <pasta>/<data>/parte_NNN.npz a cada QUADROS_POR_PARTE quadros,
    numa thread, para não travar o painel. As telas vão em tons de cinza:
    o olho não usa cor e o arquivo fica 3x menor (~8 KB por quadro).
    """

    QUADROS_POR_PARTE = 900  # ~30 s

    def __init__(self, base=PASTA_GRAVACOES, sufixo=""):
        nome = time.strftime("%Y-%m-%d_%H%M%S") + sufixo
        self.pasta = base / nome
        n = 2
        while self.pasta.exists():  # duas gravações no mesmo segundo
            self.pasta, n = base / f"{nome}_{n}", n + 1
        self.pasta.mkdir(parents=True)
        self.inicio = time.monotonic()
        self.total = 0
        self._parte = 0
        self._telas, self._teclas = [], []
        self._recompensas, self._vidas = [], []
        self._marcas = {chave: [] for chave in self.MARCAS.values()}
        self._contagens, self._jogo = [], []
        self._salvando = []

    # evento -> marca por quadro no arquivo. A recompensa já inclui todos; as
    # marcas deixam o treino reajustar se o peso de um evento mudar depois
    MARCAS = {"sala_nova": "salas_novas", "presa": "presas", "loop": "loops", "dano": "danos", "morte": "mortes"}
    # Quantas vezes cada evento aconteceu em cada quadro, com os pesos da época
    # ("valores"): o treino tira o valor antigo e põe o atual, exato, para
    # qualquer mudança de peso
    EVENTOS = tuple(LeitorHUD.RECOMPENSA)
    # Estado do jogo pelo plugin (mod/MoscaEventos), quadro a quadro: com ele dá
    # para recalcular recompensas novas depois (NaN = sem plugin naquele quadro)
    CAMPOS_JOGO = ("vida", "vida_azul", "geo", "alma", "golpes", "inimigos_mortos", "x", "y", "vx", "vy",
                   "morta", "curando", "no_chao", "na_parede", "dano_chefe", "sombra", "geo_sombra")

    def adicionar(self, reduzida, teclas, recompensa=0.0, vida=None, eventos=(), jogo=None):
        """`recompensa`, `vida` e `eventos` vêm do HUD (ou do plugin) e dos
        detectores; `jogo`: o último estado do plugin, se ele estiver ativo."""
        self._telas.append(cinza(reduzida))
        self._teclas.append(teclas)
        self._recompensas.append(recompensa)
        self._vidas.append(-1 if vida is None else vida)
        for evento, chave in self.MARCAS.items():
            self._marcas[chave].append(evento in eventos)
        self._contagens.append([list(eventos).count(e) for e in self.EVENTOS])
        self._jogo.append(jogo)
        self.total += 1
        if len(self._telas) >= self.QUADROS_POR_PARTE:
            self._salvar()

    def _salvar(self):
        if not self._telas:
            return
        arquivo = self.pasta / f"parte_{self._parte:03d}.npz"
        telas, teclas = np.stack(self._telas), np.stack(self._teclas)
        recompensas = np.array(self._recompensas, dtype=np.float32)
        vidas = np.array(self._vidas, dtype=np.int8)
        marcas = {chave: np.array(v, dtype=bool) for chave, v in self._marcas.items()}
        contagens = np.array(self._contagens, dtype=np.int8)
        jogo = self._estado_do_jogo(self._jogo)
        self._telas, self._teclas = [], []
        self._recompensas, self._vidas = [], []
        self._marcas = {chave: [] for chave in self.MARCAS.values()}
        self._contagens, self._jogo = [], []
        self._parte += 1
        t = threading.Thread(
            target=np.savez_compressed,
            args=(arquivo,),
            kwargs=dict(
                telas=telas, teclas=teclas, recompensas=recompensas, vidas=vidas, **marcas,
                versao_hud=VERSAO_HUD,
                **{f"valor_{e}": LeitorHUD.RECOMPENSA[e] for e in ("presa", "loop", "dano", "morte")},
                eventos=contagens, eventos_nomes=np.array(self.EVENTOS),
                valores=np.array([LeitorHUD.RECOMPENSA[e] for e in self.EVENTOS], dtype=np.float32),
                **jogo,
                acoes=np.array(ACOES),
            ),
        )
        t.start()
        self._salvando.append(t)

    @classmethod
    def _estado_do_jogo(cls, estados):
        """jogo_<campo> (float32, NaN sem plugin) e a sala: jogo_cena (índice em
        jogo_cenas, -1 sem plugin)."""
        valores = np.full((len(estados), len(cls.CAMPOS_JOGO)), np.nan, np.float32)
        cenas, indice = [], []
        for i, e in enumerate(estados):
            if e is None:
                indice.append(-1)
                continue
            valores[i] = [float(e.get(c, np.nan)) for c in cls.CAMPOS_JOGO]  # plugin antigo: sem os novos
            if e["cena"] not in cenas:
                cenas.append(e["cena"])
            indice.append(cenas.index(e["cena"]))
        saida = {f"jogo_{c}": valores[:, k] for k, c in enumerate(cls.CAMPOS_JOGO)}
        saida["jogo_cena"] = np.array(indice, np.int16)
        saida["jogo_cenas"] = np.array(cenas, dtype=str)
        return saida

    def parar(self):
        self._salvar()
        for t in self._salvando:
            t.join()
        if self.total == 0:
            self.pasta.rmdir()

    def descartar(self):
        """Joga fora a gravação inteira (um toque sem querer no teclado)."""
        for t in self._salvando:
            t.join()
        shutil.rmtree(self.pasta, ignore_errors=True)
        self._telas, self._teclas = [], []
        self.total = 0

    def ajustar_ultima(self, valor):
        """Soma `valor` à recompensa do último quadro ainda não salvo. Devolve
        False se não há quadro (acabou de salvar uma parte)."""
        if not self._recompensas:
            return False
        self._recompensas[-1] += valor
        return True


class Torneio:
    """Campeã x desafiante: a mosca só troca de cérebro quando o novo prova que
    luta melhor.

    Todo treino gera uma desafiante (modelo_desafiante.npz); a campeã
    (modelo_mosca.npz) segue sendo a versão que joga. Com o "Controlar jogo"
    ligado, as duas se alternam, uma luta de chefe cada, e cada luta é uma
    amostra: os pontos dela (mosca/regua.py: quanto do chefe tirou, mais a
    vitória). Com MINIMO_LUTAS de cada uma, na mesma arena:
    - a desafiante vira campeã se fizer mais de regua.MARGEM pontos por luta a
      mais E a diferença for maior que 2x a incerteza: não ganha por sorte;
    - é descartada se fizer MARGEM a menos E a diferença for maior que 2x a
      incerteza (não perde por azar), ou se chegar a MAXIMO_LUTAS sem vencer; se
      nessa hora ela estiver mais de MARGEM na frente, a disputa segue até
      MAXIMO_NA_FRENTE (mais lutas, menos incerteza).
    Fora das arenas não há o que medir: as duas se revezam a cada RODADA_S, e a
    disputa espera as lutas. Na dúvida, a campeã fica. Descartada, continua no
    Supabase.

    Até 15/11 a amostra era a recompensa por minuto de cada rodada de 1 min: nas
    arenas isso premiava morrer devagar (ver mosca/regua.py), e a derrota (-8)
    caía na sala das estátuas, na conta de quem estivesse na vez.
    """

    RODADA_S = 60  # fora das arenas: tempo de cada uma antes de passar a vez
    MINIMO_LUTAS = 8
    MAXIMO_LUTAS = 20
    MAXIMO_NA_FRENTE = 40
    PAPEIS = ("campea", "desafiante")

    def __init__(self, arquivo=ARQUIVO_TORNEIO, campea=ARQUIVO_MODELO, desafiante=ARQUIVO_DESAFIANTE):
        self.arquivo, self.campea, self.desafiante = Path(arquivo), Path(campea), Path(desafiante)
        self.estado = {"lutas": self._lutas_zeradas(), "vez": "desafiante", "na_vez": 0.0,
                       "mosca_desde_treino": 0.0}
        if self.arquivo.exists():
            self.estado.update(json.loads(self.arquivo.read_text()))
        velho = [self.estado.pop(k, None) for k in ("placar", "rodada", "rodadas", "na_rodada")]
        # Placar da régua antiga (por minuto), ou desafiante treinada fora do painel
        # (treinar.py à mão): o placar era de outra disputa
        if self.em_disputa and (any(v is not None for v in velho)
                                or self.estado.get("desafiante_id") != self._id_desafiante()):
            self._zerar_disputa()
            self.salvar()

    def _lutas_zeradas(self):
        return {papel: [] for papel in self.PAPEIS}  # [arena, pontos] de cada luta

    def _id_desafiante(self):
        """Número (ou data) da desafiante, pelo arquivo de informação do treino."""
        info = self.desafiante.with_suffix(".json")
        if not info.exists():
            return None
        dados = json.loads(info.read_text())
        return dados.get("treino_id") or info.stat().st_mtime

    def _zerar_disputa(self):
        self.estado.update(lutas=self._lutas_zeradas(), vez="desafiante", na_vez=0.0,
                           desafiante_id=self._id_desafiante())

    def salvar(self):
        self.arquivo.write_text(json.dumps(self.estado))

    @property
    def em_disputa(self):
        return self.desafiante.exists() and self.campea.exists()

    def nova_desafiante(self):
        """Uma desafiante acabou de ser treinada. Sem campeã ainda, ela já assume."""
        self._zerar_disputa()
        self.salvar()
        if not self.campea.exists():
            self._promover()
            return "primeira versão treinada: já é a campeã"
        return None

    def quem_joga(self):
        return self.estado["vez"] if self.em_disputa else "campea"

    def _passar_a_vez(self, papel):
        self.estado["vez"] = "campea" if papel == "desafiante" else "desafiante"
        self.estado["na_vez"] = 0.0

    def contar(self, papel, segundos, na_arena=False):
        """Um quadro de jogo da mosca. Devolve True quando é hora de trocar de
        versão: só fora das arenas, onde elas se revezam pelo tempo (numa arena, a
        luta inteira é de quem a começou)."""
        self.estado["mosca_desde_treino"] += segundos
        if not self.em_disputa or na_arena:
            return False
        self.estado["na_vez"] += segundos
        if self.estado["na_vez"] >= self.RODADA_S:
            self._passar_a_vez(papel)
            self.salvar()
            return True
        return False

    def contar_luta(self, papel, arena, pontos):
        """Uma luta de chefe terminou, jogada inteira por `papel`: vira amostra, e a
        próxima luta é da outra."""
        if not self.em_disputa:
            return
        self.estado["lutas"][papel].append([arena, float(pontos)])
        self._passar_a_vez(papel)
        self.salvar()

    def lutas(self, papel):
        return [tuple(luta) for luta in self.estado["lutas"][papel]]

    def diferenca(self):
        """Pontos por luta a mais da desafiante, nas arenas em que as duas lutaram."""
        return regua.comparar(self.lutas("desafiante"), self.lutas("campea"))[0]

    def incerteza(self):
        """Erro padrão da diferença de pontos por luta, pela variação entre as lutas."""
        return regua.comparar(self.lutas("desafiante"), self.lutas("campea"))[1]

    def por_luta(self, papel):
        return regua.media(self.lutas(papel))

    def veredito(self):
        """None (ainda disputando), "venceu" ou "perdeu" (para a desafiante)."""
        if not self.em_disputa:
            return None
        return regua.veredito(self.lutas("desafiante"), self.lutas("campea"),
                              self.MINIMO_LUTAS, self.MAXIMO_LUTAS, self.MAXIMO_NA_FRENTE)

    def encerrar(self, resultado):
        """Aplica o veredito: promove ou descarta a desafiante."""
        if resultado == "venceu":
            self._promover()
        else:
            for arquivo in (self.desafiante, self.desafiante.with_suffix(".json")):
                arquivo.unlink(missing_ok=True)
        self._zerar_disputa()
        self.salvar()

    def _promover(self):
        info = self.desafiante.with_suffix(".json")
        if info.exists():
            os.replace(info, self.campea.with_suffix(".json"))
        os.replace(self.desafiante, self.campea)

    def ciclo_cumprido(self, segundos):
        return self.estado["mosca_desde_treino"] >= segundos

    def zerar_ciclo(self):
        self.estado["mosca_desde_treino"] = 0.0
        self.salvar()
