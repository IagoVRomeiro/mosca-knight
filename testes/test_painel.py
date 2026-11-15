"""Painel: treino depois de gravar, revezamento de cérebros e atalhos."""

import tempfile
import types
import unittest
from unittest import mock
from pathlib import Path

import numpy as np

import mosca.orquestrador as orquestrador
from mosca.orquestrador import Orquestrador

class TesteTorneioETreino(unittest.TestCase):
    def orq(self, campea="mlp", seguidas=0, em_disputa=False, na_frente=False):
        o = types.SimpleNamespace(
            modelos={"campea": types.SimpleNamespace(arquitetura=campea)},
            torneio=types.SimpleNamespace(estado={"seguidas_da_campea": seguidas}, em_disputa=em_disputa),
            OUTRA_ARQUITETURA_A_CADA=Orquestrador.OUTRA_ARQUITETURA_A_CADA,
            treinos=[], avisos=[], encerradas=[], _treino_pendente=False,
        )
        o._desafiante_na_frente = lambda: na_frente
        o._nome = lambda papel: papel
        o.treinar = lambda: o.treinos.append(1)
        o._encerrar_torneio = lambda resultado: o.encerradas.append(resultado)
        o._avisar = lambda texto, s: o.avisos.append(texto)
        return o

    def test_reveza_arquiteturas(self):
        f = Orquestrador._arquitetura_do_treino
        self.assertEqual(f(self.orq("mlp", 0)), "mlp")
        self.assertEqual(f(self.orq("mlp", 1)), "mlp")
        self.assertEqual(f(self.orq("mlp", 2)), "conectoma")  # depois de duas iguais à campeã
        self.assertEqual(f(self.orq("conectoma", 2)), "mlp")

    def test_gravacao_treina_na_hora_mesmo_com_disputa(self):
        o = self.orq(em_disputa=True)
        Orquestrador._pedir_treino(o)
        self.assertEqual(o.encerradas, ["interrompida"])  # a campeã não muda
        self.assertEqual(o.treinos, [1])
        o = self.orq(em_disputa=False)
        Orquestrador._pedir_treino(o)
        self.assertEqual((o.encerradas, o.treinos), ([], [1]))

    def test_desafiante_na_frente_nao_e_interrompida(self):
        o = self.orq(em_disputa=True, na_frente=True)
        Orquestrador._pedir_treino(o)
        self.assertEqual((o.encerradas, o.treinos), ([], []))  # espera o veredito
        self.assertTrue(o._treino_pendente)

    def test_na_frente_so_com_lutas_e_placar(self):
        def placar(lutas_d, diferenca):
            t = types.SimpleNamespace(lutas=lambda papel: [("GG_Vengefly", 10.0)] * lutas_d, diferenca=lambda: diferenca)
            return Orquestrador._desafiante_na_frente(types.SimpleNamespace(
                torneio=t, LIDERANDO_MINIMO_LUTAS=Orquestrador.LIDERANDO_MINIMO_LUTAS))
        self.assertTrue(placar(4, 6.0))
        self.assertFalse(placar(4, -6.0))  # atrás
        self.assertFalse(placar(1, 6.0))  # poucas lutas para saber


class TesteCiclo(unittest.TestCase):
    """Sem as partidas dela no treino, o ciclo de ~10 min só treina se há correções
    suas desde o último treino."""

    def orq(self, correcao_s, corrigidas=()):
        o = types.SimpleNamespace(
            jogo=types.SimpleNamespace(controlando=False), torneio=types.SimpleNamespace(zerar_ciclo=lambda: None),
            GRAVACAO_MINIMA_S=Orquestrador.GRAVACAO_MINIMA_S, MINIMO_GRAVADO_ARENA=Orquestrador.MINIMO_GRAVADO_ARENA,
            _correcao_s=correcao_s, _arenas_corrigidas=__import__("collections").Counter(dict(corrigidas)),
            _fila_especialistas=[], treinos=[],
        )
        o._parar_gravacao_mosca = lambda: None
        o.treinar = lambda: o.treinos.append(1)
        o._especialistas_das_correcoes = lambda: Orquestrador._especialistas_das_correcoes(o)
        return o

    def test_sem_correcoes_nao_treina(self):
        o = self.orq(correcao_s=20.0)
        with mock.patch.object(orquestrador, "IMITAR_A_MOSCA", False):
            Orquestrador._ciclo(o)
        self.assertEqual(o.treinos, [])
        self.assertEqual(o._correcao_s, 20.0)  # ficam somando para o próximo ciclo

    def test_com_correcoes_treina_e_poe_as_arenas_na_fila(self):
        o = self.orq(correcao_s=90.0, corrigidas={"GG_Vengefly": 2000, "GG_Gruz_Mother": 300})
        with mock.patch.object(orquestrador, "IMITAR_A_MOSCA", False):
            Orquestrador._ciclo(o)
        self.assertEqual(o.treinos, [1])
        self.assertEqual(o._correcao_s, 0.0)
        self.assertEqual(o._fila_especialistas, ["GG_Vengefly"])  # 1 min ou mais de correções ali
        self.assertEqual(dict(o._arenas_corrigidas), {"GG_Gruz_Mother": 300})  # pouco ainda: segue somando

    def test_com_as_partidas_dela_treina_sempre(self):
        o = self.orq(correcao_s=0.0)
        with mock.patch.object(orquestrador, "IMITAR_A_MOSCA", True):
            Orquestrador._ciclo(o)
        self.assertEqual(o.treinos, [1])


class TesteDisputaPorLutas(unittest.TestCase):
    """A disputa das versões gerais anda luta a luta, com um Torneio de verdade."""

    def orq(self):
        from mosca.aprendizado import Torneio
        pasta = Path(tempfile.mkdtemp())
        for nome in ("campea", "desafiante"):
            (pasta / f"{nome}.npz").write_bytes(nome.encode())
        o = types.SimpleNamespace(
            torneio=Torneio(pasta / "torneio.json", pasta / "campea.npz", pasta / "desafiante.npz"),
            modelos={"campea": types.SimpleNamespace(treino_id=130), "desafiante": types.SimpleNamespace(treino_id=137)},
            papel="desafiante", partida={}, vezes=[], encerradas=[], _especialista=None, _estado_jogo=None,
            treino=None, CICLO_S=Orquestrador.CICLO_S, NOMES_PAPEIS=Orquestrador.NOMES_PAPEIS,
        )
        o._passar_a_vez = lambda: (o.vezes.append(o.torneio.quem_joga()), setattr(o, "papel", o.torneio.quem_joga()))
        o._encerrar_torneio = lambda resultado: o.encerradas.append(resultado)
        o._nome = lambda papel: Orquestrador._nome(o, papel)
        return o

    def test_cada_luta_passa_a_vez_e_o_veredito_vem_pelos_pontos(self):
        o = self.orq()
        for i in range(2 * o.torneio.MINIMO_LUTAS):
            papel = o.papel
            Orquestrador._luta_no_torneio(o, papel, "GG_Vengefly", (12.0 if papel == "desafiante" else 4.0) + i % 3)
            if o.encerradas:
                break
        self.assertEqual(o.encerradas, ["venceu"])  # tira 3x mais do chefe, sem nenhuma vitória
        self.assertEqual(o.vezes[:3], ["campea", "desafiante", "campea"])

    def test_texto_e_placar_da_disputa(self):
        o = self.orq()
        for papel, pontos in (("desafiante", 10.0), ("campea", 4.0), ("desafiante", 14.0), ("campea", 6.0)):
            o.torneio.contar_luta(papel, "GG_Vengefly", pontos)
        texto = Orquestrador._texto_da_disputa(o)
        self.assertIn("desafiante #137 12 pts/luta (2 lutas)", texto)
        self.assertIn("campeã #130 5 pts/luta (2 lutas)", texto)
        placar = Orquestrador._placar_da_disputa(o, "perdeu")
        self.assertEqual((placar["por_luta"], placar["por_luta_campea"], placar["contra_treino"]), (12.0, 5.0, 130))
        self.assertEqual(placar["melhoria_pct"], 140.0)
        self.assertEqual(placar["lutas"]["desafiante"], [["GG_Vengefly", 10.0], ["GG_Vengefly", 14.0]])

    def test_dentro_da_arena_o_tempo_nao_passa_a_vez(self):
        o = self.orq()
        o._estado_jogo = {"cena": "GG_Vengefly"}
        for _ in range(int(3 * o.torneio.RODADA_S / 0.033)):
            Orquestrador._torneio_quadro(o)
        self.assertEqual(o.vezes, [])
        o._estado_jogo = {"cena": "GG_Workshop"}  # na sala das estátuas (ou explorando), revezam pelo tempo
        for _ in range(int(1.5 * o.torneio.RODADA_S / 0.033)):
            Orquestrador._torneio_quadro(o)
        self.assertEqual(o.vezes, ["campea"])

    def test_cerebro_trocado_no_meio_da_luta_marca_a_luta(self):
        a, b = object(), object()
        o = types.SimpleNamespace(_estado_jogo={"cena": "GG_Vengefly"}, _mosca_joga=True, papel="campea",
                                  cerebro=types.SimpleNamespace(modelo=a), _lutador=None, _luta_mista=False)
        Orquestrador._vigiar_o_lutador(o)
        Orquestrador._vigiar_o_lutador(o)
        self.assertEqual((o._lutador, o._luta_mista), (("GG_Vengefly", a, "campea"), False))
        o.cerebro.modelo = b  # um treino terminou no meio da luta
        Orquestrador._vigiar_o_lutador(o)
        self.assertTrue(o._luta_mista)
        o._lutador, o._luta_mista = None, False  # a luta terminou (_seguir_curriculo): a próxima começa limpa
        Orquestrador._vigiar_o_lutador(o)
        self.assertEqual((o._lutador[1], o._luta_mista), (b, False))


class TesteDesafianteDeFora(unittest.TestCase):
    """Desafiante treinada com o painel já aberto: na vez dela, ele a carrega."""

    def test_vez_da_desafiante_carrega_a_do_disco(self):
        carregados = []
        torneio = types.SimpleNamespace(em_disputa=True, _id_desafiante=lambda: 137)
        o = types.SimpleNamespace(
            modelos={"campea": types.SimpleNamespace(treino_id=130, papel=None), "desafiante": None},
            torneio=torneio, NOMES_PAPEIS=Orquestrador.NOMES_PAPEIS, cerebro=types.SimpleNamespace(modelo=None),
            painel=types.SimpleNamespace(cartao_cerebro=types.SimpleNamespace(atualizar_selecao=lambda: None)),
        )
        def carregar(arquivo):
            carregados.append(arquivo)
            return types.SimpleNamespace(treino_id=137, papel=None)
        with mock.patch.object(orquestrador.Imitacao, "carregar", carregar):
            Orquestrador._usar(o, "desafiante")
            self.assertEqual(o.cerebro.modelo.treino_id, 137)
            self.assertEqual(o.cerebro.modelo.papel, "desafiante")
            Orquestrador._usar(o, "campea")
            Orquestrador._usar(o, "desafiante")  # a mesma: não recarrega
        self.assertEqual(len(carregados), 1)


class TesteSubstituida(unittest.TestCase):
    def test_desafiante_sem_resultado_fica_como_substituida(self):
        marcados = []
        torneio = types.SimpleNamespace(
            PAPEIS=("campea", "desafiante"), por_luta=lambda papel: 12.0 if papel == "desafiante" else 8.0,
            incerteza=lambda: float("inf"), lutas=lambda papel: [("GG_Vengefly", 12.0)])
        o = types.SimpleNamespace(
            modelos={"desafiante": types.SimpleNamespace(treino_id=41), "campea": types.SimpleNamespace(treino_id=40)},
            torneio=torneio, _envios=[],
        )
        o._placar_da_disputa = lambda resultado, **mais: Orquestrador._placar_da_disputa(o, resultado, **mais)
        with mock.patch.object(orquestrador, "marcar_torneio",
                               lambda tid, r: marcados.append((tid, r["resultado"], r["por_luta"], r["contra_treino"]))):
            Orquestrador._registrar_substituida(o)
            self.assertEqual(marcados, [(41, "substituida", 12.0, 40)])
            self.assertIsNone(o.modelos["desafiante"])
            Orquestrador._registrar_substituida(o)  # sem desafiante: nada
        self.assertEqual(len(marcados), 1)


class TesteEscapar(unittest.TestCase):
    """Presa na parede: primeiro tenta escalar; se continuar presa, meia-volta."""

    def orq(self):
        pulsos = []
        o = types.SimpleNamespace(
            _lado_presa="Direita", _escalada_em=float("-inf"), _pulos_escalada=[],
            _sorteio=types.SimpleNamespace(random=lambda: 0.9), _mosca_joga=True,
            cerebro=types.SimpleNamespace(pulsar_zona=lambda nome, d=1.0: pulsos.append((nome, d))),
            ESCALAR_S=Orquestrador.ESCALAR_S, PULOS_ESCALADA_S=Orquestrador.PULOS_ESCALADA_S,
            DE_NOVO_ESCALAR_S=Orquestrador.DE_NOVO_ESCALAR_S,
        )
        return o, pulsos

    def test_primeiro_escala_depois_meia_volta(self):
        o, pulsos = self.orq()
        relogio = [100.0]
        with mock.patch.object(orquestrador.time, "monotonic", lambda: relogio[0]):
            texto = Orquestrador._escapar(o)
            self.assertIn("escalar", texto)
            self.assertEqual(pulsos, [("Direita", Orquestrador.ESCALAR_S)])  # para o lado da parede
            for t in (100.0, 100.8, 101.5):  # os pulos, separados
                relogio[0] = t
                Orquestrador._pular_na_escalada(o)
            self.assertEqual([p for p in pulsos if p[0] == "Pular"], [("Pular", 0.4)] * 3)
            relogio[0] = 104.0  # continuou presa: a tentativa não deu certo
            texto = Orquestrador._escapar(o)
        self.assertIn("meia-volta", texto)
        self.assertEqual(pulsos[-1][0], "Esquerda")

class TesteAtalhos(unittest.TestCase):
    def orq(self, controlar_habilitado=True):
        class Botao:
            def __init__(self, habilitado=True):
                self.marcado, self.habilitado = False, habilitado
            def isVisible(self): return True
            def isEnabled(self): return self.habilitado
            def isChecked(self): return self.marcado
            def toggle(self): self.marcado = not self.marcado
        cartao = types.SimpleNamespace(bt_gravar=Botao(), bt_controlar=Botao(controlar_habilitado))
        o = types.SimpleNamespace(painel=types.SimpleNamespace(cartao_mosca=cartao), avisos=[])
        o._notificar = o.avisos.append
        return o, cartao

    def test_mesmo_atalho_liga_e_desliga(self):
        o, cartao = self.orq()
        Orquestrador.atalho(o, "gravar")
        self.assertTrue(cartao.bt_gravar.isChecked())
        Orquestrador.atalho(o, "gravar")
        self.assertFalse(cartao.bt_gravar.isChecked())
        Orquestrador.atalho(o, "controlar")
        self.assertTrue(cartao.bt_controlar.isChecked())
        self.assertEqual(len(o.avisos), 3)

    def test_controlar_gravando_so_avisa(self):
        o, cartao = self.orq(controlar_habilitado=False)  # gravando: botão desabilitado
        Orquestrador.atalho(o, "controlar")
        self.assertFalse(cartao.bt_controlar.isChecked())
        self.assertIn("Pare a gravação", o.avisos[0])


if __name__ == "__main__":
    unittest.main()


class TesteMemoriaDoTreino(unittest.TestCase):
    """Com pouca memória livre, o treino espera em vez de derrubar o jogo."""

    def orq(self, livre):
        o = types.SimpleNamespace(treino=None, _treinar_de_novo=False, _fila_especialistas=[], avisos=[],
                                  MEMORIA_TREINO_GB=4.5, MEMORIA_ESPECIALISTA_GB=3.0, ESPERA_MEMORIA_S=30)
        o._memoria_livre_gb = lambda: livre
        o._avisar = lambda texto, s: o.avisos.append(texto)
        o._memoria_basta = lambda gb, oque: Orquestrador._memoria_basta(o, gb, oque)
        return o

    def test_pouca_memoria_adia_o_treino_geral(self):
        o = self.orq(livre=2.0)
        Orquestrador.treinar(o)
        self.assertIsNone(o.treino)
        self.assertTrue(o._geral_adiado)
        self.assertIn("adiado", o.avisos[0])

    def test_pouca_memoria_devolve_o_especialista_para_a_fila(self):
        o = self.orq(livre=2.0)
        Orquestrador.treinar_especialista(o, "GG_Gruz_Mother")
        self.assertEqual(o._fila_especialistas, ["GG_Gruz_Mother"])
