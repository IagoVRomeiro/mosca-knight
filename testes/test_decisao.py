"""Decisão sorteada: nas lutas, as teclas saem sorteadas pela vontade do cérebro."""

import unittest

import numpy as np

from mosca.cerebro import DecisaoSorteada
from mosca.config import ACOES


def vontades(**valores):
    acoes = {a: 0.0 for a in ACOES}
    acoes.update({a.replace("_", " "): v for a, v in valores.items()})
    return acoes


class SempreZero:
    """rng que sorteia sempre 0: toda tecla com alguma vontade sai apertada."""

    def random(self):
        return 0.0


class TesteDecisaoSorteada(unittest.TestCase):
    def test_temperatura_zero_e_o_limiar_de_sempre(self):
        d = DecisaoSorteada(np.random.default_rng(0))
        d.TEMPERATURA = 0
        acoes = vontades(Direita=0.7, Pular=0.2)
        self.assertEqual(d.decidir(acoes), acoes)

    def test_duvida_varia_certeza_quase_nunca(self):
        d = DecisaoSorteada(np.random.default_rng(0))
        apertadas = {a: 0 for a in ("Direita", "Pular", "Atacar")}
        n = 6000
        for _ in range(n):
            saida = d.decidir(vontades(Direita=0.95, Pular=0.05, Atacar=0.6))
            for a in apertadas:
                apertadas[a] += saida[a]
        self.assertGreater(apertadas["Direita"] / n, 0.98)
        self.assertLess(apertadas["Pular"] / n, 0.02)
        # 60% de vontade com temperatura 0,5: sigmoide(logito(0,6) / 0,5) ~ 69%
        self.assertAlmostEqual(apertadas["Atacar"] / n, 0.69, delta=0.06)

    def test_cada_sorteio_vale_pela_janela(self):
        d = DecisaoSorteada(np.random.default_rng(1))
        janela = d._quadros_por_sorteio
        self.assertGreater(janela, 1)
        saidas = [d.decidir(vontades(Atacar=0.5))["Atacar"] for _ in range(janela * 50)]
        for k in range(0, len(saidas), janela):
            self.assertEqual(len(set(saidas[k : k + janela])), 1)
        self.assertEqual(set(saidas), {0.0, 1.0})  # e varia de uma janela para outra

    def test_par_oposto_fica_o_mais_forte(self):
        d = DecisaoSorteada(SempreZero())
        saida = d.decidir(vontades(Esquerda=0.3, Direita=0.4, Foco=0.2, Magia=0.1))
        self.assertEqual((saida["Esquerda"], saida["Direita"]), (0.0, 1.0))
        self.assertEqual((saida["Foco"], saida["Magia"]), (1.0, 0.0))

    def test_reiniciar_sorteia_de_novo(self):
        d = DecisaoSorteada(np.random.default_rng(2))
        d.decidir(vontades(Atacar=0.5))
        antes = dict(d._sorteados)
        d.decidir(vontades(Atacar=0.5))
        self.assertEqual(d._sorteados, antes)  # ainda na mesma janela
        d.reiniciar()
        d.decidir(vontades(Atacar=0.5))
        self.assertNotEqual(d._sorteados, antes)


if __name__ == "__main__":
    unittest.main()
