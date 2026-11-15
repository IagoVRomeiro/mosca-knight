"""Torneio campeã x desafiante: quem vence, quem perde e quando não decidir."""

import json
import tempfile
import unittest
from pathlib import Path

from mosca.aprendizado import Torneio

QUADRO_S = 1 / 30
ARENA = "GG_Vengefly"


class TesteTorneio(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(tempfile.mkdtemp())
        self.campea = self.pasta / "campea.npz"
        self.desafiante = self.pasta / "desafiante.npz"
        self.campea.write_bytes(b"campea")
        self.desafiante.write_bytes(b"desafiante")

    def novo(self):
        return Torneio(self.pasta / "torneio.json", self.campea, self.desafiante)

    def disputar(self, t, pontos, limite=200):
        """Luta até o veredito. `pontos(papel, luta)` dá os pontos de cada luta."""
        feitas = {p: 0 for p in Torneio.PAPEIS}
        for _ in range(limite):
            papel = t.quem_joga()
            t.contar_luta(papel, ARENA, pontos(papel, feitas[papel]))
            feitas[papel] += 1
            resultado = t.veredito()
            if resultado:
                t.encerrar(resultado)
                return resultado, feitas
        return None, feitas

    def test_vence_quando_claramente_melhor(self):
        t = self.novo()
        resultado, feitas = self.disputar(t, lambda papel, i: (12 if papel == "desafiante" else 4) + i % 3)
        self.assertEqual(resultado, "venceu")
        self.assertEqual(self.campea.read_bytes(), b"desafiante")  # virou a campeã
        self.assertFalse(self.desafiante.exists())
        self.assertEqual(feitas, {"campea": Torneio.MINIMO_LUTAS, "desafiante": Torneio.MINIMO_LUTAS})

    def test_perde_quando_pior(self):
        t = self.novo()
        resultado, _ = self.disputar(t, lambda papel, i: (4 if papel == "desafiante" else 12) + i % 3)
        self.assertEqual(resultado, "perdeu")
        self.assertEqual(self.campea.read_bytes(), b"campea")
        self.assertFalse(self.desafiante.exists())

    def test_empate_mantem_a_campea(self):
        t = self.novo()
        resultado, feitas = self.disputar(t, lambda papel, i: 0.0)  # 0 contra 0, como no Vengefly
        self.assertEqual(resultado, "perdeu")  # sem diferença, a campeã fica
        self.assertEqual(feitas["desafiante"], Torneio.MAXIMO_LUTAS)
        self.assertEqual(self.campea.read_bytes(), b"campea")

    def test_morrer_devagar_nao_vence(self):
        """A régua antiga (por minuto) dava a vitória a quem demorava mais para
        perder. Por luta, quem tira menos do chefe perde, dure o que durar."""
        t = self.novo()
        for _ in range(200):
            papel = t.quem_joga()
            # a desafiante fica parada: lutas longas, 4% do chefe; a campeã luta: curtas, 12%
            for _ in range(int((32 if papel == "desafiante" else 23) / QUADRO_S)):
                t.contar(papel, QUADRO_S, na_arena=True)
            t.contar_luta(papel, ARENA, 4.0 if papel == "desafiante" else 12.0)
            if t.veredito():
                break
        self.assertEqual(t.veredito(), "perdeu")

    def test_nao_perde_por_azar(self):
        # começo ruim (duas lutas sem tirar nada) e depois bem melhor: com o mínimo
        # de lutas a média ainda é menor, mas a variação é grande demais para descartar
        def pontos(papel, i):
            if papel == "campea":
                return 40.0 + i % 2
            return 0.0 if i < 5 else 90.0
        t = self.novo()
        for _ in range(2 * Torneio.MINIMO_LUTAS):
            papel = t.quem_joga()
            t.contar_luta(papel, ARENA, pontos(papel, len(t.lutas(papel))))
        self.assertLess(t.diferenca(), 0)
        self.assertIsNone(t.veredito())

    def test_fora_das_arenas_revezam_pelo_tempo_e_nada_e_medido(self):
        t = self.novo()
        trocas = sum(t.contar(t.quem_joga(), QUADRO_S) for _ in range(int(3.5 * Torneio.RODADA_S / QUADRO_S)))
        self.assertEqual(trocas, 3)
        self.assertEqual(t.lutas("campea") + t.lutas("desafiante"), [])
        self.assertIsNone(t.veredito())  # sem lutas, a disputa espera

    def test_dentro_da_arena_a_luta_e_de_quem_comecou(self):
        t = self.novo()
        papel = t.quem_joga()
        for _ in range(int(2 * Torneio.RODADA_S / QUADRO_S)):  # uma luta de 2 min
            self.assertFalse(t.contar(papel, QUADRO_S, na_arena=True))
        self.assertEqual(t.quem_joga(), papel)
        t.contar_luta(papel, ARENA, 30.0)
        self.assertNotEqual(t.quem_joga(), papel)  # a próxima luta é da outra

    def test_sem_campea_a_primeira_desafiante_assume(self):
        self.campea.unlink()
        t = self.novo()
        self.assertIsNotNone(t.nova_desafiante())
        self.assertEqual(self.campea.read_bytes(), b"desafiante")
        self.assertFalse(t.em_disputa)

    def test_placar_sobrevive_a_reabrir(self):
        t = self.novo()
        for i in range(5):
            t.contar_luta(t.quem_joga(), ARENA, 10.0 * i)
        reaberto = self.novo()
        self.assertEqual(reaberto.estado["lutas"], t.estado["lutas"])
        self.assertEqual(reaberto.quem_joga(), t.quem_joga())

    def test_desafiante_nova_feita_fora_do_painel_zera_o_placar(self):
        (self.pasta / "desafiante.json").write_text(json.dumps({"treino_id": 8}))
        t = self.novo()
        t.contar_luta(t.quem_joga(), ARENA, 10.0)
        self.assertEqual(len(self.novo().lutas("desafiante")), 1)  # mesma: mantém
        (self.pasta / "desafiante.json").write_text(json.dumps({"treino_id": 9}))
        reaberto = self.novo()
        self.assertEqual(reaberto.lutas("desafiante"), [])
        self.assertEqual(reaberto.estado["desafiante_id"], 9)

    def test_placar_da_regua_antiga_recomeca(self):
        """torneio.json de antes de 15/11 (recompensa por minuto): a disputa em
        andamento recomeça pela régua nova."""
        (self.pasta / "torneio.json").write_text(json.dumps({
            "placar": {"campea": {"segundos": 300.0, "recompensa": -50.0},
                       "desafiante": {"segundos": 300.0, "recompensa": -20.0}},
            "vez": "campea", "rodada": {"segundos": 10.0, "recompensa": 0.0, "eventos": 1},
            "rodadas": {"campea": [-10.0], "desafiante": [-4.0]}, "mosca_desde_treino": 123.0,
            "desafiante_id": None, "seguidas_da_campea": 1}))
        t = self.novo()
        self.assertEqual(t.lutas("desafiante"), [])
        self.assertNotIn("placar", t.estado)
        self.assertEqual(t.estado["mosca_desde_treino"], 123.0)  # o resto fica
        self.assertEqual(t.estado["seguidas_da_campea"], 1)
        self.assertIsNone(t.veredito())


if __name__ == "__main__":
    unittest.main()
