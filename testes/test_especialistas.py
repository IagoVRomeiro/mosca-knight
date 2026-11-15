"""Especialistas por chefe: quando treinar, quem joga e o veredito do candidato."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mosca.especialistas import Especialistas

ARENA = "GG_Gruz_Mother"


class TesteEspecialistas(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp()) / "especialistas"
        self.carregados = []
        self.e = Especialistas(self.pasta, carregar=lambda arq: self.carregados.append(arq) or f"modelo:{arq.name}")

    def criar(self, quem, treino_id):
        arquivo = self.e.arquivo(ARENA, quem)
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        np.savez(arquivo, x=np.zeros(1))
        arquivo.with_suffix(".json").write_text(json.dumps({"treino_id": treino_id}))

    def lutar(self, quem, resultados):
        avisos = []
        for venceu in resultados:
            avisos += self.e.registrar_luta(ARENA, quem, venceu)
        return avisos

    def test_sem_especialista_joga_a_geral(self):
        self.assertEqual(self.e.modelo(ARENA), (None, None))
        self.assertIsNone(self.e.quem_joga(ARENA))

    def test_treina_depois_de_10_lutas(self):
        self.lutar("geral", [False] * 9)
        self.assertIsNone(self.e.precisa_treinar())
        self.lutar("geral", [True])
        self.assertEqual(self.e.precisa_treinar(), ARENA)
        self.criar("candidato", 80)  # treinou: há candidato, não treina de novo
        self.e.treinou(ARENA)
        self.assertIsNone(self.e.precisa_treinar())

    def avaliar(self, pontos_candidato, pontos_rival, rival="geral"):
        """Candidato e rival revezam as lutas até o veredito; devolve (avisos, lutas do candidato)."""
        avisos, feitas = [], 0
        for i in range(200):
            quem = self.e.quem_joga(ARENA) or "geral"
            if not self.e.arquivo(ARENA, "candidato").exists():
                break
            self.assertEqual(quem, "candidato" if i % 2 == 0 else rival)  # revezam
            pontos = pontos_candidato(i // 2) if quem == "candidato" else pontos_rival(i // 2)
            feitas += quem == "candidato"
            avisos += self.e.registrar_luta(ARENA, quem, pontos >= 150, pontos)
        return avisos, feitas

    def test_candidato_reveza_com_a_geral_e_assume_se_tirar_mais_do_chefe(self):
        """Nenhuma vitória de nenhum lado: decide o quanto cada um tira do chefe."""
        self.lutar("geral", [False] * 10)
        self.criar("candidato", 80)
        self.e.treinou(ARENA)
        modelo, quem = self.e.modelo(ARENA)
        self.assertEqual((modelo, quem), ("modelo:GG_Gruz_Mother.candidato.npz", "candidato"))
        avisos, feitas = self.avaliar(lambda i: 30 + i % 4, lambda i: 10 + i % 3)
        self.assertIn("assumiu", avisos[-1])
        self.assertEqual(feitas, Especialistas.LUTAS_AVALIACAO)
        self.assertTrue(self.e.arquivo(ARENA, "atual").exists())
        self.assertFalse(self.e.arquivo(ARENA, "candidato").exists())
        self.assertEqual(self.e.modelo(ARENA)[1], "atual")
        self.assertEqual(len(self.e.estado[ARENA]["pontos"]["atual"]), feitas)  # o placar dele segue com ele

    def test_empate_nao_promove(self):
        """0 contra 0 (como 6 dos especialistas que assumiram até 15/11): o candidato sai."""
        self.criar("candidato", 134)
        self.e.treinou(ARENA)
        avisos, feitas = self.avaliar(lambda i: 0.0, lambda i: 0.0)
        self.assertIn("descartado", avisos[-1])
        self.assertEqual(feitas, Especialistas.LUTAS_MAXIMO)
        self.assertFalse(self.e.arquivo(ARENA, "atual").exists())
        self.assertIsNone(self.e.quem_joga(ARENA))  # volta a versão geral

    def test_candidato_pior_sai_com_o_minimo_de_lutas(self):
        self.criar("atual", 80)
        self.criar("candidato", 104)
        self.e.treinou(ARENA)
        avisos, feitas = self.avaliar(lambda i: 5 + i % 2, lambda i: 150 if i % 3 else 60, rival="atual")
        self.assertIn("descartado", avisos[-1])
        self.assertEqual(feitas, Especialistas.LUTAS_AVALIACAO)
        self.assertEqual(self.e.quem_joga(ARENA), "atual")

    def test_revisar_descarta_candidato_que_ja_perdeu(self):
        self.criar("atual", 80)
        self.criar("candidato", 104)
        self.e.treinou(ARENA)
        pontos = self.e.estado[ARENA]["pontos"]
        pontos["candidato"], pontos["rival"] = [0.0] * 10, [150.0, 70.0] * 5
        avisos = self.e.revisar()
        self.assertIn("descartado", avisos[0])

    def test_estado_de_antes_dos_pontos_vale_pela_vitoria(self):
        """estado.json de antes de 15/11 só guarda vitória ou derrota de cada luta."""
        self.e.estado[ARENA] = {"lutas": {"atual": [], "candidato": [0, 1, 1], "geral": [0, 0], "rival": [0, 1]},
                                "desde_treino": 5, "vez": "rival"}
        self.criar("candidato", 118)
        self.assertEqual(self.e.registrar_luta(ARENA, "geral", False, 40.0), [])  # segue avaliando
        self.assertEqual(self.e.estado[ARENA]["pontos"]["candidato"], [0.0, 150.0, 150.0])
        self.assertEqual(self.e.estado[ARENA]["pontos"]["rival"], [0.0, 150.0, 40.0])

    def test_guardar_o_cerebro_que_dominou(self):
        origem = Path(tempfile.mkdtemp()) / "modelo_mosca.npz"
        np.savez(origem, x=np.ones(1))
        origem.with_suffix(".json").write_text(json.dumps({"treino_id": 68}))
        self.assertEqual(self.e.guardar_dominado(ARENA, origem), 68)
        self.assertTrue((self.pasta / "dominados" / f"{ARENA}.npz").exists())
        self.assertTrue(self.e.arquivo(ARENA, "atual").exists())  # sem especialista: ele vira o da arena
        self.criar("atual", 80)  # com especialista: só a cópia em dominados/
        self.assertEqual(self.e.guardar_dominado(ARENA, self.e.arquivo(ARENA, "atual")), 80)
        guardado = json.loads((self.pasta / "dominados" / f"{ARENA}.json").read_text())
        self.assertEqual((guardado["treino_id"], guardado["dominado"]), (80, True))

    def test_estado_fica_salvo(self):
        self.lutar("geral", [True, False])
        de_novo = Especialistas(self.pasta)
        self.assertEqual(de_novo.estado[ARENA]["lutas"]["geral"], [1, 0])
        self.assertEqual(de_novo.estado[ARENA]["pontos"]["geral"], [150.0, 0.0])


if __name__ == "__main__":
    unittest.main()


class TesteLutasNoPainel(unittest.TestCase):
    """O painel manda cada luta terminada para o currículo (só as de estátua) e
    para o especialista da sala (estátua ou panteão)."""

    def orq(self, lutas, ultima_arena=None, ajudou=False, **mais):
        import types
        from mosca.orquestrador import Orquestrador
        registros = {"curriculo": [], "especialistas": [], "torneio": []}
        o = types.SimpleNamespace(
            juiz=types.SimpleNamespace(pegar_lutas=lambda: lutas, panteoes=[]),
            _estado_jogo={"estatuas": []}, _juiz_ativo=True, _mosca_joga=True, _ultima_arena=ultima_arena,
            curriculo=types.SimpleNamespace(registrar=lambda e, v, o, sala="": registros["curriculo"].append((e, v)) or [],
                                            proxima=lambda: "", panteoes_novos_prontos=lambda p: [], dominou=None),
            NIVEL_DAS_LUTAS=0, _ajudou_na_luta=ajudou,
            especialistas=types.SimpleNamespace(
                registrar_luta=lambda a, q, v, p: registros["especialistas"].append((a, q, v, p)) or [],
                precisa_treinar=lambda: None),
            jogo=types.SimpleNamespace(estatua_alvo=""), treino=None, _fila_especialistas=[],
            _notificar=lambda t: None, _info_treino=None, _info_ate=0.0,
            _luta_no_torneio=lambda papel, a, p: registros["torneio"].append((papel, a, p)), **mais,
        )
        Orquestrador._seguir_curriculo(o)
        return registros

    def test_panteao_vai_so_para_o_especialista_da_sala(self):
        r = self.orq([("", "GG_Vengefly", True, 100.0)], ultima_arena=("GG_Vengefly", "atual"))
        self.assertEqual(r["curriculo"], [])
        self.assertEqual(r["especialistas"], [("GG_Vengefly", "atual", True, 150.0)])
        self.assertEqual(r["torneio"], [])  # luta do especialista: a disputa das gerais não anda

    def test_estatua_vai_para_os_dois(self):
        r = self.orq([("GG_Statue_Gruz", "GG_Gruz_Mother", False, 66.0)],
                     ultima_arena=("GG_Gruz_Mother", "candidato"))
        self.assertEqual(r["curriculo"], [("GG_Statue_Gruz", False)])
        self.assertEqual(r["especialistas"], [("GG_Gruz_Mother", "candidato", False, 66.0)])

    def test_luta_com_a_sua_ajuda_nao_conta(self):
        r = self.orq([("GG_Statue_Gruz", "GG_Gruz_Mother", True, 100.0)], ultima_arena=("GG_Gruz_Mother", "atual"),
                     ajudou=True)
        self.assertEqual(r, {"curriculo": [], "especialistas": [], "torneio": []})

    def test_sem_saber_quem_jogou_conta_como_a_geral(self):
        r = self.orq([("", "GG_Hornet_1", False, None)], ultima_arena=("GG_Vengefly", "atual"))
        self.assertEqual(r["especialistas"], [("GG_Hornet_1", "geral", False, 0.0)])
        self.assertEqual(r["torneio"], [])  # sem saber quem lutou, a disputa não conta a luta

    def test_luta_da_geral_vai_para_a_disputa_de_quem_a_comecou(self):
        r = self.orq([("GG_Statue_Vengefly", "GG_Vengefly", False, 12.0)], ultima_arena=("GG_Vengefly", "geral"),
                     _lutador=("GG_Vengefly", object(), "desafiante"))
        self.assertEqual(r["especialistas"], [("GG_Vengefly", "geral", False, 12.0)])
        self.assertEqual(r["torneio"], [("desafiante", "GG_Vengefly", 12.0)])

    def test_luta_com_troca_de_cerebro_no_meio_nao_mede_ninguem(self):
        r = self.orq([("GG_Statue_Vengefly", "GG_Vengefly", False, 12.0)], ultima_arena=("GG_Vengefly", "geral"),
                     _lutador=("GG_Vengefly", object(), "desafiante"), _luta_mista=True)
        self.assertEqual(r["curriculo"], [("GG_Statue_Vengefly", False)])  # para o currículo, a luta aconteceu
        self.assertEqual((r["especialistas"], r["torneio"]), ([], []))


class TesteSoAArena(unittest.TestCase):
    """treinar.so_a_arena: gravação que cresceu durante o treino não derruba o treino."""

    def test_gravacao_que_cresceu_e_relida_ou_fica_de_fora(self):
        import types
        from unittest import mock
        import treinar
        dados = types.SimpleNamespace(sessao=np.array([0, 0, 0, 1, 1]), retratos=np.zeros((5, 1)),
                                      treino=np.arange(5), valid=np.array([], int))
        cenas = {"a": np.array(["X", "Y", "X"]), "b": np.array(["X"])}  # "b" cresceu: 1 sala, 2 quadros
        with mock.patch.object(treinar, "cenas_da_sessao", return_value=np.array(["X"])):
            treinar.so_a_arena(dados, ["a", "b"], cenas, "X", {"a": None, "b": None})
        self.assertEqual(list(dados.treino), [0, 2])  # "b" ficou de fora; o treino seguiu
        dados.treino = np.arange(5)
        with mock.patch.object(treinar, "cenas_da_sessao", return_value=np.array(["X", "X"])):
            treinar.so_a_arena(dados, ["a", "b"], cenas, "X", {"a": None, "b": None})
        self.assertEqual(list(dados.treino), [0, 2, 3, 4])  # relida: "b" entra
