"""A régua das disputas: pontos por luta de chefe, e quando ela decide."""

import unittest

import numpy as np

from mosca import regua

A, B = "GG_Gruz_Mother", "GG_Vengefly"


def lutas(arena, pontos):
    return [(arena, p) for p in pontos]


class TesteRegua(unittest.TestCase):
    def test_pontos_da_luta(self):
        self.assertEqual(regua.pontos_da_luta(False, 42.0), 42.0)
        self.assertEqual(regua.pontos_da_luta(True, 97.0), 100 + regua.PONTOS_VITORIA)  # venceu: o chefe inteiro
        self.assertEqual(regua.pontos_da_luta(False, 230.0), 100.0)  # vários chefes: um inteiro, e perdeu
        self.assertEqual(regua.pontos_da_luta(False), 0.0)  # plugin sem o dano no chefe: só a vitória
        self.assertEqual(regua.pontos_da_luta(True), 100 + regua.PONTOS_VITORIA)

    def test_quem_tira_mais_do_chefe_vence_mesmo_sem_vitoria(self):
        """O caso do Vengefly: nenhuma vitória de nenhum lado, mas um tira 12% do
        chefe por luta e o outro 4%."""
        novas, rivais = lutas(B, [10, 14, 12, 11, 13, 12, 10, 14]), lutas(B, [4, 5, 3, 4, 6, 4, 3, 3])
        self.assertEqual(regua.veredito(novas, rivais, 8, 20, 40), "venceu")
        self.assertEqual(regua.veredito(rivais, novas, 8, 20, 40), "perdeu")

    def test_empate_nao_promove(self):
        zeros = lutas(B, [0] * 8)
        self.assertIsNone(regua.veredito(zeros, zeros, 8, 20, 40))  # 0 contra 0: segue até o máximo
        self.assertEqual(regua.veredito(lutas(B, [0] * 20), lutas(B, [0] * 20), 8, 20, 40), "perdeu")
        iguais = lutas(A, [60, 70, 150, 40, 65, 80, 150, 55])
        self.assertIsNone(regua.veredito(iguais, iguais, 8, 20, 40))

    def test_nao_vence_por_sorte(self):
        """Lutas muito variáveis: a média um pouco melhor não basta."""
        sorte = np.random.default_rng(1)
        novas = lutas(A, np.clip(sorte.normal(62, 40, 8), 0, 150))
        rivais = lutas(A, np.clip(sorte.normal(55, 40, 8), 0, 150))
        self.assertNotEqual(regua.veredito(novas, rivais, 8, 20, 40), "venceu")

    def test_poucas_lutas_nao_decidem(self):
        self.assertIsNone(regua.veredito(lutas(B, [50] * 7), lutas(B, [0] * 7), 8, 20, 40))

    def test_na_frente_sem_certeza_ganha_mais_lutas(self):
        novas = lutas(A, [150, 0, 150, 0, 150, 20, 150, 0, 150, 10] * 2)  # média 78, muito variável
        rivais = lutas(A, [150, 0, 0, 30, 150, 0, 0, 150, 0, 150] * 2)  # média 63
        self.assertIsNone(regua.veredito(novas, rivais, 8, 20, 40))
        self.assertEqual(regua.veredito(novas * 2, rivais * 2, 8, 20, 40), "perdeu")  # no limite, a de antes fica

    def test_so_compara_na_mesma_arena(self):
        """Uma no chefe fácil e a outra no difícil não medem nada."""
        self.assertEqual(regua.comparar(lutas(A, [90] * 8), lutas(B, [5] * 8))[2], 0)
        self.assertIsNone(regua.veredito(lutas(A, [90] * 8), lutas(B, [5] * 8), 8, 20, 40))
        # nas duas arenas ela é 10 pontos melhor: a diferença é 10, não a das médias gerais
        novas = lutas(A, [70, 72, 68, 70]) + lutas(B, [15, 13, 17, 15, 14, 16])
        rivais = lutas(A, [60, 62, 58, 60, 61, 59]) + lutas(B, [5, 3, 7, 5])
        diferenca, _, n = regua.comparar(novas, rivais)
        self.assertAlmostEqual(diferenca, 10.0, places=6)
        self.assertEqual(n, 8)


if __name__ == "__main__":
    unittest.main()
