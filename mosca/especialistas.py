"""Especialistas por chefe: um cérebro para cada arena do Salão dos Deuses.

Um cérebro só (64 interneurônios na rede inventada) para mais de 40 chefes
aprende um e esquece parte do outro. Cada arena ganha uma versão própria, que
parte da campeã geral (ou do especialista anterior) e é afinada só com as lutas
daquela arena, suas e dela (treinar.py --especialista CENA).

- Treino: quando há exemplos seus novos naquela arena (uma gravação ou correções;
  o painel pede). Com as partidas dela no treino (config.IMITAR_A_MOSCA), também a
  cada LUTAS_PARA_TREINAR lutas da arena sem candidato pendente.
- Avaliação: o candidato reveza as lutas com quem jogava antes (o especialista
  atual, ou a versão geral), e os dois são comparados pelos pontos por luta desse
  mesmo período (mosca/regua.py: quanto do chefe tirou, mais a vitória). Com
  LUTAS_AVALIACAO lutas de cada um, o candidato assume se fizer mais de
  regua.MARGEM pontos por luta a mais E a diferença for maior que 2x a incerteza;
  sai se fizer MARGEM a menos com a mesma certeza, ou se chegar a LUTAS_MAXIMO sem
  vencer (na frente sem certeza, segue até LUTAS_NA_FRENTE). Empate não promove.
  Até 21/10 o candidato jogava todas as lutas da avaliação: o especialista da
  Gruz Mother que vencia 7 de 10 ficou de fora enquanto um candidato perdia 6 de 6.
  Até 15/11 valiam as vitórias em 10 lutas, "pelo menos tanto quanto o rival": 6
  dos 10 especialistas em uso assumiram com 0 contra 0.
- No jogo: dentro da arena joga o especialista; fora dela, a campeã ou a
  desafiante geral, como sempre.

Arquivos em especialistas/: <cena>.npz (o atual) e <cena>.candidato.npz, cada um
com o .json do treino. O estado (lutas de cada um) fica em especialistas/estado.json.
"""

import json
import shutil
from pathlib import Path

from . import regua
from .config import PASTA

PASTA_ESPECIALISTAS = PASTA / "especialistas"


class Especialistas:
    LUTAS_PARA_TREINAR = 10
    LUTAS_AVALIACAO, LUTAS_MAXIMO, LUTAS_NA_FRENTE = 10, 20, 30  # de cada um (candidato e rival)

    def __init__(self, pasta=PASTA_ESPECIALISTAS, carregar=None):
        self.pasta = Path(pasta)
        self.arquivo_estado = self.pasta / "estado.json"
        self.estado = json.loads(self.arquivo_estado.read_text()) if self.arquivo_estado.exists() else {}
        self._carregar = carregar  # Imitacao.carregar (injetado: os testes não carregam redes)
        self._modelos = {}  # arquivo -> (mtime, modelo)

    def _da_arena(self, cena):
        """O estado da arena: "lutas" (1 = venceu; as últimas, para mostrar) e
        "pontos" (regua.pontos_da_luta de cada luta) de cada um que jogou lá."""
        a = self.estado.setdefault(cena, {"lutas": {"atual": [], "candidato": [], "geral": []},
                                          "desde_treino": 0})
        if "pontos" not in a:  # estado de antes dos pontos: só a vitória de cada luta é conhecida
            a["pontos"] = {quem: [regua.pontos_da_luta(v) for v in lutas] for quem, lutas in a["lutas"].items()}
        return a

    def arquivo(self, cena, quem):
        return self.pasta / (f"{cena}.npz" if quem == "atual" else f"{cena}.candidato.npz")

    def quem_joga(self, cena):
        """'candidato' (na vez dele, em avaliação), 'atual' ou None (a versão geral)."""
        atual = "atual" if self.arquivo(cena, "atual").exists() else None
        if self.arquivo(cena, "candidato").exists():
            vez = self.estado.get(cena, {}).get("vez", "candidato")
            return "candidato" if vez == "candidato" else atual
        return atual

    def modelo(self, cena):
        """(modelo, quem) do especialista desta arena, ou (None, None)."""
        quem = self.quem_joga(cena)
        if quem is None or self._carregar is None:
            return None, None
        caminho = self.arquivo(cena, quem)
        mtime = caminho.stat().st_mtime
        guardado = self._modelos.get(caminho)
        if guardado is None or guardado[0] != mtime:
            try:
                guardado = (mtime, self._carregar(caminho))
            except Exception as e:  # arquivo pela metade, olho de outra versão...
                print(f"⚠ especialista de {cena} não carregou ({e}): joga a versão geral")
                return None, None
            self._modelos[caminho] = guardado
        return guardado[1], quem

    def registrar_luta(self, cena, quem, venceu, pontos=None):
        """Uma luta nesta arena terminou, jogada por `quem` ('atual', 'candidato'
        ou 'geral'). `pontos`: os da régua (sem eles, só a vitória conta). Devolve
        avisos (o candidato assumiu ou foi descartado)."""
        a = self._da_arena(cena)
        pontos = regua.pontos_da_luta(venceu) if pontos is None else float(pontos)
        avaliando = self.arquivo(cena, "candidato").exists()
        # o rival do candidato (quem jogava antes), no mesmo período
        for k in (quem, "rival") if avaliando and quem != "candidato" else (quem,):
            a["lutas"].setdefault(k, []).append(1 if venceu else 0)
            a["pontos"].setdefault(k, []).append(pontos)
        for k in a["lutas"]:
            del a["lutas"][k][:-max(self.LUTAS_AVALIACAO, self.LUTAS_PARA_TREINAR)]
            del a["pontos"].setdefault(k, [])[:-self.LUTAS_NA_FRENTE]
        a["desde_treino"] += 1
        avisos = []
        if avaliando:
            a["vez"] = "rival" if quem == "candidato" else "candidato"  # revezam
            veredito = self._veredito(cena)
            if veredito:
                avisos.append(veredito)
        self.salvar()
        return avisos

    def _placar(self, cena):
        """(pontos por luta do candidato, do rival, lutas de cada um) na avaliação."""
        pontos = self._da_arena(cena)["pontos"]
        candidato, rival = pontos.get("candidato", []), pontos.get("rival", [])
        return (sum(candidato) / len(candidato) if candidato else 0.0, sum(rival) / len(rival) if rival else 0.0,
                len(candidato), len(rival))

    def _veredito(self, cena):
        """Decide o candidato pela régua (ver o topo do arquivo). Devolve o aviso, ou
        None (ainda avaliando)."""
        a = self._da_arena(cena)
        pontos = a["pontos"]
        resultado = regua.veredito([(cena, p) for p in pontos.get("candidato", [])],
                                   [(cena, p) for p in pontos.get("rival", [])],
                                   self.LUTAS_AVALIACAO, self.LUTAS_MAXIMO, self.LUTAS_NA_FRENTE)
        if resultado is None:
            return None
        media, rival, lutas, _ = self._placar(cena)
        cand = self.arquivo(cena, "candidato")
        nome = cena.removeprefix("GG_")
        placar = f"{media:.0f} contra {rival:.0f} pontos por luta, em {lutas} lutas"
        if resultado == "venceu":
            atual = self.arquivo(cena, "atual")
            for origem, destino in ((cand, atual), (cand.with_suffix(".json"), atual.with_suffix(".json"))):
                if origem.exists():
                    origem.replace(destino)
            a["lutas"]["atual"], pontos["atual"] = list(a["lutas"]["candidato"]), list(pontos["candidato"])
            texto = f"🎯 Especialista de {nome} assumiu: {placar}"
        else:
            for arquivo in (cand, cand.with_suffix(".json")):
                arquivo.unlink(missing_ok=True)
            texto = f"🎯 Especialista novo de {nome} descartado: {placar}"
        for k in ("candidato", "rival"):
            a["lutas"][k], pontos[k] = [], []
        a.pop("vez", None)
        a["desde_treino"] = 0
        return texto

    def precisa_treinar(self):
        """Uma arena com lutas novas suficientes e nenhum candidato em avaliação."""
        for cena, a in self.estado.items():
            if a["desde_treino"] >= self.LUTAS_PARA_TREINAR and not self.arquivo(cena, "candidato").exists():
                return cena
        return None

    def treinou(self, cena):
        """Treino desta arena terminou (com candidato novo ou sem novidade)."""
        a = self._da_arena(cena)
        a["desde_treino"] = 0
        for k in ("candidato", "rival"):
            a["lutas"][k], a["pontos"][k] = [], []
        a["vez"] = "candidato"
        self.salvar()

    def guardar_dominado(self, cena, origem):
        """O cérebro que aprendeu a vencer este chefe: fica guardado para sempre em
        dominados/ e vira o especialista da arena (se ela ainda não tinha um).
        `origem`: o arquivo .npz do cérebro que jogava. Devolve o treino dele."""
        origem = Path(origem)
        info = origem.with_suffix(".json")
        treino = json.loads(info.read_text()).get("treino_id") if info.exists() else None
        destinos = [self.pasta / "dominados" / f"{cena}.npz"]
        if not self.arquivo(cena, "atual").exists():
            destinos.append(self.arquivo(cena, "atual"))
        for destino in destinos:
            destino.parent.mkdir(parents=True, exist_ok=True)
            if destino.resolve() != origem.resolve():
                shutil.copyfile(origem, destino)
            destino.with_suffix(".json").write_text(json.dumps({"treino_id": treino, "especialista": cena,
                                                                "dominado": True}))
        return treino

    def revisar(self):
        """Vereditos que já dá para dar (ex.: candidato que, pelas regras novas, já
        perdeu para o rival). Devolve os avisos."""
        avisos = []
        for cena in list(self.estado):
            if self.arquivo(cena, "candidato").exists():
                veredito = self._veredito(cena)
                if veredito:
                    avisos.append(veredito)
        if avisos:
            self.salvar()
        return avisos

    def texto(self, cena, quem):
        if not quem:
            return ""
        nome = cena.removeprefix("GG_")
        if self.arquivo(cena, "candidato").exists():
            media, rival, lutas, lutas_rival = self._placar(cena)
            vez = "candidato" if quem == "candidato" else "especialista atual"
            return (f"🎯 {nome}: vez do {vez} · candidato {media:.0f} pts/luta ({lutas} lutas) × "
                    f"rival {rival:.0f} ({lutas_rival}) (avaliando)")
        return f"🎯 especialista de {nome}"

    def salvar(self):
        self.pasta.mkdir(parents=True, exist_ok=True)
        temporario = self.arquivo_estado.with_suffix(".tmp")
        temporario.write_text(json.dumps(self.estado, ensure_ascii=False))
        temporario.replace(self.arquivo_estado)
