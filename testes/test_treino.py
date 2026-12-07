"""Treino: pesos pela recompensa, fases de ataque, olho e as redes que aprendem."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

import treinar
from mosca.aprendizado import Imitacao
from mosca.conectoma import ARQUIVO_CONECTOMA
from mosca.config import ACOES
from mosca.jogo import JogoDemo
from mosca.olho import (
    ATRASO_OLHO, VERSAO_OLHO, entrada, espelhar, espelhar_memoria, lembrar, memorias_da_sessao, reduzir,
    retrato, tamanho_entrada,
)


def sessao(retratos, teclas, recompensa, nome="s", da_mosca=False):
    return {"nome": nome, "retratos": retratos.astype(np.float16), "teclas": teclas,
            "recompensa": recompensa.astype(np.float32), "da_mosca": da_mosca}


class TestePesos(unittest.TestCase):
    def test_retorno_desconta_o_futuro(self):
        r = np.zeros(400, np.float32)
        r[300] = -1.0
        g = treinar.retornos(r)
        self.assertAlmostEqual(float(g[300]), -1.0)
        self.assertAlmostEqual(float(g[200]), -(treinar.DESCONTO ** 100), places=5)  # ~3 s antes: metade
        self.assertAlmostEqual(float(g[301]), 0.0)

    def test_vantagem_num_trecho_dificil(self):
        """Num trecho difícil tudo leva a dano, mas a melhor ação ali ainda ganha
        mais peso que a pior; num trecho fácil, idem."""
        rng = np.random.default_rng(0)
        n = 3600
        dificil = (np.arange(n) // 600) % 2 == 1  # alterna trechos de 20 s
        boa = rng.random(n) < 0.5
        retratos = rng.normal(0, 0.05, (n, 2016)).astype(np.float32)
        retratos[:, :100] += dificil[:, None] * 1.0  # o trecho difícil "parece" diferente
        recompensa = np.zeros(n, np.float32)
        recompensa[dificil] -= 0.05  # apanha o tempo todo
        recompensa[boa] += 0.3  # a ação boa ajuda (como um acerto), em qualquer trecho
        teclas = np.zeros((n, len(ACOES)), np.float32)
        dados = treinar.Dados([sessao(retratos, teclas, recompensa)])
        dados.normalizar()
        treinar.pesar_pela_vantagem(dados)
        idx = np.sort(dados.treino)
        w, d, b = dados.pesos[idx], dificil[idx], boa[idx]
        self.assertGreater(w[d & b].mean(), w[d & ~b].mean())  # difícil: boa > ruim
        self.assertGreater(w[d & b].mean(), 0.8)  # e não é jogada fora só por ser difícil
        self.assertGreater(w[~d & b].mean(), w[~d & ~b].mean())
        self.assertAlmostEqual(float(w.mean()), 1.0, places=4)

    def test_julgados_pela_tela_pesam_menos(self):
        n = 600
        zeros = np.zeros((n, 2016), np.float32)
        s = sessao(zeros, np.zeros((n, len(ACOES)), np.float32), np.zeros(n))
        s["peso"] = np.where(np.arange(n) < n // 2, 1.0, treinar.PESO_TELA).astype(np.float32)
        dados = treinar.Dados([s])
        self.assertAlmostEqual(float(dados.fator[0]), 1.0)
        self.assertAlmostEqual(float(dados.fator[-1]), treinar.PESO_TELA)

    def test_partidas_da_mosca_pesam_menos(self):
        n = 600
        zeros = np.zeros((n, 2016), np.float32)
        dados = treinar.Dados([
            sessao(zeros, np.zeros((n, len(ACOES)), np.float32), np.zeros(n)),
            sessao(zeros, np.zeros((n, len(ACOES)), np.float32), np.zeros(n), "mosca_x", True),
        ])
        dados.normalizar()
        treinar.pesar_pela_vantagem(dados)
        idx = np.sort(dados.treino)
        self.assertAlmostEqual(float(dados.pesos[idx][dados.sessao[idx] == 1].mean()), treinar.PESO_MOSCA, places=4)

    def test_partidas_da_mosca_so_o_que_deu_certo(self):
        """Das partidas dela, os quadros piores que o esperado não ensinam nada;
        os seus, mesmo piores, ainda ensinam (com peso menor)."""
        rng = np.random.default_rng(0)
        n = 1800
        retratos = rng.normal(0, 0.05, (n, 2016)).astype(np.float32)
        recompensa = np.where(rng.random(n) < 0.05, -2.0, 0.0).astype(np.float32)
        teclas = np.zeros((n, len(ACOES)), np.float32)
        dados = treinar.Dados([sessao(retratos, teclas, recompensa),
                               sessao(retratos, teclas, recompensa, "mosca_x", True)])
        dados.normalizar()
        vantagem = treinar.pesar_pela_vantagem(dados)
        idx = np.sort(dados.treino)
        dela, ruim = dados.sessao[idx] == 1, vantagem < 0
        self.assertTrue((dados.pesos[idx][dela & ruim] == 0).all())
        self.assertTrue((dados.pesos[idx][~dela & ruim] > 0).all())

    def test_as_partidas_dela_ficam_fora_do_treino(self):
        from unittest import mock
        pastas = {"2026-10-21_010453": "a", "mosca_2026-10-28_121051": "b", "2026-10-28_120436_correcao": "c"}
        with mock.patch.object(treinar, "IMITAR_A_MOSCA", False):
            self.assertEqual(list(treinar.sessoes_usadas(pastas)), ["2026-10-21_010453", "2026-10-28_120436_correcao"])
            # e uma versão treinada com elas não serve de ponto de partida: o que ela faz
            # nas telas em que só a mosca cai passaria inteiro para a nova
            self.assertTrue(treinar.herda_da_mosca(162_000))
            self.assertTrue(treinar.herda_da_mosca(None))  # de antes de o modelo guardar isso
            self.assertFalse(treinar.herda_da_mosca(0))
        with mock.patch.object(treinar, "IMITAR_A_MOSCA", True):
            self.assertEqual(treinar.sessoes_usadas(pastas), pastas)
            self.assertFalse(treinar.herda_da_mosca(162_000))

    def test_partidas_dela_seguem_indo_para_o_registro(self):
        from unittest import mock
        pastas = {"2026-10-21_010453": "a", "mosca_x": "b", "mosca_vazia": "c"}
        def resumir(nome, pasta):
            if nome == "mosca_vazia":
                raise ValueError("need at least one array to concatenate")
            return {"id": nome}
        with mock.patch.object(treinar, "resumir_sessao", resumir):
            linhas = treinar.partidas_da_mosca_para_registrar(pastas, {"2026-10-21_010453": "a"})
        self.assertEqual(linhas, [{"id": "mosca_x"}])  # a vazia fica para o próximo treino

    def test_valida_so_com_voce(self):
        n = 12000  # 20% para validar, 1 em cada 2: 1.200 quadros seus
        zeros, teclas = np.zeros((n, 2016), np.float32), np.zeros((n, len(ACOES)), np.float32)
        dados = treinar.Dados([sessao(zeros, teclas, np.zeros(n)),
                               sessao(zeros, teclas, np.zeros(n), "mosca_x", True)])
        total = len(dados.treino) + len(dados.valid)
        treinar.validar_com_voce(dados)
        self.assertFalse(dados.da_mosca[dados.valid].any())
        self.assertEqual(len(dados.treino) + len(dados.valid), total)  # nada se perde

    def test_valida_com_tudo_se_tem_pouco_seu(self):
        zeros = np.zeros((600, 2016), np.float32)
        dados = treinar.Dados([sessao(zeros, np.zeros((600, len(ACOES)), np.float32), np.zeros(600)),
                               sessao(np.zeros((9000, 2016), np.float32),
                                      np.zeros((9000, len(ACOES)), np.float32), np.zeros(9000), "mosca_x", True)])
        antes = dados.valid.copy()
        treinar.validar_com_voce(dados)
        np.testing.assert_array_equal(dados.valid, antes)

    def test_estimador_ve_a_vida(self):
        """Com 1 de vida a morte vem logo (retorno ruim); o olho sozinho não vê a
        vida, o estado do jogo sim: o esperado acompanha e a vantagem não pune a
        ação só por ela estar com pouca vida."""
        rng = np.random.default_rng(1)
        n = 7200
        vida = np.where((np.arange(n) // 300) % 2 == 0, 5.0, 1.0).astype(np.float32)
        recompensa = np.where((vida == 1) & (rng.random(n) < 0.05), -2.0, 0.0).astype(np.float32)
        s = sessao(rng.normal(0, 0.05, (n, 2016)), np.zeros((n, len(ACOES)), np.float32), recompensa)
        s["estado"] = np.zeros((n, len(treinar.ESTADO_JOGO)), np.float32)
        s["estado"][:, treinar.ESTADO_JOGO.index("com_plugin")] = 1
        s["estado"][:, treinar.ESTADO_JOGO.index("vida")] = vida
        dados = treinar.Dados([s])
        dados.normalizar()
        idx = np.sort(dados.treino)
        esperado = treinar.valor_esperado(dados, idx)
        self.assertLess(esperado[vida[idx] == 1].mean(), esperado[vida[idx] == 5].mean() - 0.5)

    def test_toque_curto_no_k_e_magia(self):
        y = np.zeros((60, len(ACOES)), np.float32)
        f, m = ACOES.index("Foco"), ACOES.index("Magia")
        y[5:8, f] = 1  # 0,1 s: magia
        y[20:70, f] = 1  # 1,3 s: foco
        treinar.separar_magia(y)
        np.testing.assert_array_equal(y[5:8, m], 1)
        np.testing.assert_array_equal(y[5:8, f], 0)
        np.testing.assert_array_equal(y[20:60, f], 1)
        np.testing.assert_array_equal(y[20:60, m], 0)

    def test_chefe_do_salao_e_a_ultima_morte_da_arena(self):
        cenas = ["GG_Atrium"] * 3 + ["GG_Vengefly"] * 6 + ["GG_Atrium"] * 2 + ["GG_Hornet_1"] * 3
        mortes = np.array([1, 0, 0] + [1, 0, 1, 0, 1, 0] + [0, 0] + [0, 1, 0], np.int8)
        r = treinar.chefes_do_salao(np.zeros(len(cenas), np.float32), cenas, mortes)
        chefe = treinar.LeitorHUD.RECOMPENSA["chefe_derrotado"]
        self.assertEqual(list(np.flatnonzero(r)), [7, 12])  # o rei (depois das vingamoscas) e a Hornet
        self.assertAlmostEqual(float(r.sum()), 2 * chefe)

    def test_fases_de_ataque(self):
        y = np.zeros((40, len(ACOES)), np.float32)
        j = ACOES.index("Atacar")
        y[10, j] = 1  # um toque
        fases = treinar.fases_de_toque(y)
        self.assertEqual(int(fases[:, j].sum()), 9)  # 0,3 s a 30 quadros/s
        self.assertEqual(fases[10, j], 1)
        self.assertEqual(fases[9, j], 0)
        np.testing.assert_array_equal(fases[:, ACOES.index("Esquerda")], 0)  # andar não muda


class Parte(dict):
    """Imita um .npz aberto: `files` e acesso por chave."""

    @property
    def files(self):
        return list(self)


class TesteDanoEMorte(unittest.TestCase):
    def test_gravacao_antiga_deduz_pelo_valor(self):
        # parada, dano, morte com o último dano, acerto, dano junto com acerto, presa marcada
        r = np.array([-0.2, -1.0, -4.0, 0.3, -0.7, -0.6], np.float32)
        parte = Parte(presas=np.array([0, 0, 0, 0, 0, 1], bool), valor_presa=np.float32(-0.6))
        treinar.ajustar_dano_e_morte(r, parte)
        d, m = treinar.RECOMPENSA_DANO, treinar.RECOMPENSA_MORTE
        np.testing.assert_allclose(r, [-0.2, d, d + m, 0.3, d + 0.3, -0.6], atol=1e-5)

    def test_piscada_da_vida_e_desfeita(self):
        # 1 máscara tremendo: lida 1 -> 2 -> 1 em 3 quadros (cura + dano falsos);
        # depois um dano de verdade (1 -> 0 ... fica)
        vidas = np.array([1, 1, 2, 2, 1, 1, 1, 1] + [1] * 40 + [0] * 5, np.int8)
        r = np.zeros(len(vidas), np.float32)
        r[2], r[4], r[48] = 0.3, -1.0, -1.0
        parte = Parte(vidas=vidas)
        desfeitos = treinar.tirar_piscadas_da_vida(r, parte)
        self.assertEqual(desfeitos, [2, 4])
        self.assertAlmostEqual(float(r[2]), 0.0, places=5)
        self.assertAlmostEqual(float(r[4]), 0.0, places=5)
        self.assertAlmostEqual(float(r[48]), -1.0, places=5)  # o dano de verdade fica

    def test_gravacao_nova_usa_as_marcas(self):
        r = np.array([-1.0, -0.2], np.float32)  # gravada com dano valendo -1
        parte = Parte(danos=np.array([1, 0], bool), mortes=np.array([0, 0], bool),
                      valor_dano=np.float32(-1.0), valor_morte=np.float32(-3.0))
        treinar.ajustar_dano_e_morte(r, parte)
        np.testing.assert_allclose(r, [treinar.RECOMPENSA_DANO, -0.2], atol=1e-5)


class TesteMain(unittest.TestCase):
    def test_nada_usado_depois_de_apagado(self):
        """O main apaga as sessões para liberar memória; usar depois quebrava o
        fim do treino (e deixava a desafiante sem número)."""
        import ast
        import inspect

        main = ast.parse(inspect.getsource(treinar.main))
        apagadas = {alvo.id: n.lineno for n in ast.walk(main) if isinstance(n, ast.Delete)
                    for alvo in n.targets}
        usos = [n.id for n in ast.walk(main)
                if isinstance(n, ast.Name) and n.lineno > apagadas.get(n.id, 10**9)]
        self.assertEqual(usos, [])


class TesteTreinoInteiro(unittest.TestCase):
    """O treinar.py do começo ao fim, numa pasta de mentira: uma gravação sua e uma
    partida dela."""

    def treinar(self, raiz, registrados):
        import contextlib
        import io
        from unittest import mock
        import registro
        saida = raiz / "modelo_desafiante.npz"
        trocas = dict(
            PASTA_GRAVACOES=raiz / "gravacoes", PASTA_GRAVACOES_MOSCA=raiz / "gravacoes_mosca",
            PASTA_CACHE=raiz / "cache_olho", PASTA_ESPECIALISTAS=raiz / "especialistas",
            ARQUIVO_MODELO=raiz / "modelo_mosca.npz", ARQUIVO_DESAFIANTE=saida, ARQUIVO_SAIDA=saida,
            ARQUIVO_INFO_MODELO=saida.with_suffix(".json"), EPOCAS=2, IMITAR_A_MOSCA=False,
            registrar_treino=lambda sessoes, treino, modelo, pastas: registrados.append((sessoes, treino)) or ("ok", 7),
        )
        texto = io.StringIO()
        with contextlib.ExitStack() as pilha:
            for nome, valor in trocas.items():
                pilha.enter_context(mock.patch.object(treinar, nome, valor))
            pilha.enter_context(mock.patch.object(registro.Supabase, "do_env", classmethod(lambda cls: None)))
            pilha.enter_context(mock.patch.object(treinar.os, "nice", lambda n: None))
            pilha.enter_context(mock.patch.object(treinar.sys, "argv", ["treinar.py", "--arquitetura", "mlp"]))
            pilha.enter_context(contextlib.redirect_stdout(texto))
            try:
                treinar.main()
            except SystemExit:
                pass
        return saida, texto.getvalue()

    def test_so_as_suas_gravacoes_ensinam_e_as_dela_seguem_registradas(self):
        import tempfile
        from pathlib import Path
        from mosca.aprendizado import Gravador
        raiz = Path(tempfile.mkdtemp())
        rng = np.random.default_rng(0)
        for base, sufixo in ((raiz / "gravacoes", ""), (raiz / "gravacoes_mosca", "_2")):
            g = Gravador(base, sufixo)
            for i in range(400):
                teclas = np.zeros(len(ACOES), bool)
                teclas[0] = i % 40 < 20
                g.adicionar(rng.integers(0, 255, (90, 160, 3), dtype=np.uint8), teclas)
            g.parar()
        registrados = []
        saida, texto = self.treinar(raiz, registrados)
        self.assertTrue(saida.exists(), texto)
        sessoes, treino = registrados[0]
        nomes = [s["id"] for s in sessoes]
        self.assertEqual(len(treino["sessoes"]), 1)  # no treino, só a sua
        self.assertFalse(treino["sessoes"][0].startswith("mosca_"))
        self.assertEqual(treino["quadros"], 400)
        self.assertEqual(treino["config"]["quadros_mosca"], 0)
        self.assertEqual(sum(n.startswith("mosca_") for n in nomes), 1)  # a dela continua indo para o Supabase
        with np.load(saida) as modelo:
            self.assertEqual(int(modelo["quadros_mosca"]), 0)
        Imitacao.carregar(saida)  # o painel abre o modelo novo
        self.assertTrue(any((raiz / "gravacoes_mosca").iterdir()))  # e a partida dela não foi apagada
        # a versão nova, sem as partidas dela, já serve de ponto de partida do próximo treino
        _, texto = self.treinar(raiz, registrados)
        self.assertIn("candidata #7", texto)
        # uma de antes (sem a marca) não serve: carregaria o que fazia nas telas dela
        with np.load(saida) as modelo:
            antiga = {k: modelo[k] for k in modelo.files if k != "quadros_mosca"}
        np.savez(saida, **antiga)
        _, texto = self.treinar(raiz, registrados)
        self.assertIn("fica de fora: foi treinada com as partidas dela", texto)
        self.assertNotIn("candidata #7", texto)


class TestePartirDaMelhor(unittest.TestCase):
    """A versão nova parte dos pesos da melhor: no começo responde igual a ela,
    mesmo com outra normalização e com entradas a mais (olho mais novo)."""

    def checar(self, arquitetura, criar):
        rng = np.random.default_rng(1)
        n_base, n_novo = 3024, 3316  # olho 2 -> olho 3 (as entradas da memória vêm depois)
        base_rede = criar(n_base)
        base = {**base_rede.para_salvar(), "media": rng.normal(0, 1, n_base).astype(np.float32),
                "desvio": rng.uniform(0.5, 2, n_base).astype(np.float32)}
        dados = type("D", (), {"media": rng.normal(0, 1, n_novo).astype(np.float32),
                               "desvio": rng.uniform(0.5, 2, n_novo).astype(np.float32)})()
        nova = criar(n_novo)
        self.assertTrue(treinar.partir_de(nova, base, arquitetura, dados))
        x = rng.normal(0, 1, (8, n_novo)).astype(np.float32)  # entradas cruas
        antes = base_rede.prever((x[:, :n_base] - base["media"]) / base["desvio"])
        depois = nova.prever((x - dados.media) / dados.desvio)
        np.testing.assert_allclose(depois, antes, rtol=1e-3, atol=1e-4)

    def test_rede_inventada(self):
        rng = np.random.default_rng(2)
        self.checar("mlp", lambda n: treinar.RedeMLP.iniciar(n, len(ACOES), rng))

    @unittest.skipUnless(ARQUIVO_CONECTOMA.exists(), "rode preparar_conectoma.py antes")
    def test_conectoma(self):
        rng = np.random.default_rng(3)
        conectoma = treinar.carregar_conectoma()
        self.checar("conectoma", lambda n: treinar.RedeConectoma.iniciar(n, len(ACOES), conectoma, rng))

    def test_acao_que_saiu_e_casada_pelo_nome(self):
        """A versão de partida tinha uma ação a mais (o Mapa): as outras saídas
        continuam as mesmas, cada uma na sua ação."""
        rng = np.random.default_rng(5)
        acoes_base = list(ACOES[:3]) + ["Mapa"] + list(ACOES[3:])
        base_rede = treinar.RedeMLP.iniciar(50, len(acoes_base), rng)
        base = {**base_rede.para_salvar(), "acoes": np.array(acoes_base),
                "media": np.zeros(50, np.float32), "desvio": np.ones(50, np.float32)}
        dados = type("D", (), {"media": np.zeros(50, np.float32), "desvio": np.ones(50, np.float32)})()
        nova = treinar.RedeMLP.iniciar(50, len(ACOES), rng)
        self.assertTrue(treinar.partir_de(nova, base, "mlp", dados))
        x = rng.normal(0, 1, (6, 50)).astype(np.float32)
        antes, depois = base_rede.prever(x), nova.prever(x)
        for i, acao in enumerate(ACOES):
            np.testing.assert_allclose(depois[:, i], antes[:, acoes_base.index(acao)], rtol=1e-4, atol=1e-5)

    def test_escolhe_a_candidata_com_melhor_validacao(self):
        dados = dados_do_jogo_demo()
        antes = treinar.EPOCAS
        treinar.EPOCAS = 4
        try:
            boa, _, _ = treinar.treinar(dados, "mlp")
        finally:
            treinar.EPOCAS = antes
        ruim = treinar.RedeMLP.iniciar(boa.p["w1"].shape[0], len(ACOES), np.random.default_rng(9))
        extras = {"media": dados.media, "desvio": dados.desvio, "acoes": np.array(ACOES)}
        candidatos = [({**ruim.para_salvar(), **extras}, 1), ({**boa.para_salvar(), **extras}, 2)]
        _, escolhida = treinar.escolher_partida(dados, "mlp", candidatos)
        self.assertEqual(escolhida, 2)

    def test_formato_diferente_comeca_do_zero(self):
        rng = np.random.default_rng(4)
        base = {**treinar.RedeMLP.iniciar(100, len(ACOES) + 1, rng).para_salvar(),
                "media": np.zeros(100, np.float32), "desvio": np.ones(100, np.float32)}
        dados = type("D", (), {"media": np.zeros(200, np.float32), "desvio": np.ones(200, np.float32)})()
        self.assertFalse(treinar.partir_de(treinar.RedeMLP.iniciar(200, len(ACOES), rng), base, "mlp", dados))


class TesteOlho(unittest.TestCase):
    def test_tamanhos(self):
        jogo = JogoDemo()
        a, b = reduzir(jogo.quadro()), reduzir(jogo.quadro())
        r = retrato(b, a)
        self.assertEqual(entrada(1, r, r).shape[0], tamanho_entrada(1))
        self.assertEqual(entrada(2, r, r).shape[0], tamanho_entrada(2))
        self.assertEqual(entrada(3, r, r, lembrar(None, r)).shape[0], tamanho_entrada(3))
        self.assertEqual(entrada(2, np.stack([r, r]), np.stack([r, r])).shape, (2, tamanho_entrada(2)))

    def test_memoria_igual_no_painel_e_no_treino(self):
        """O treino calcula a memória da sessão inteira de uma vez; o painel,
        quadro a quadro. Têm que dar o mesmo, senão a mosca joga com outra entrada."""
        rng = np.random.default_rng(0)
        retratos = rng.random((200, 2016)).astype(np.float32)
        lote = memorias_da_sessao(retratos)
        memoria = None
        for i, r in enumerate(retratos):
            memoria = lembrar(memoria, r)
            np.testing.assert_allclose(memoria, lote[i], rtol=1e-4, atol=1e-5)

    def test_memoria_esquece_devagar(self):
        claro, escuro = np.ones(2016, np.float32), np.zeros(2016, np.float32)
        lote = memorias_da_sessao(np.stack([claro] * 30 + [escuro] * 30))  # 1 s claro, 1 s escuro
        rapida, lenta = lote[-1, 0], lote[-1, 145]  # brilho de um bloco nas duas memórias
        self.assertAlmostEqual(float(rapida), np.exp(-1), delta=0.05)  # tau 1 s: lembra ~37%
        self.assertGreater(lenta, rapida)  # tau 4 s: lembra mais
        x = entrada(VERSAO_OLHO, escuro, escuro, lote[-1])
        self.assertGreater(x[-1], 0.5)  # "a cena mudou" em relação ao que lembra

    def test_espelho_e_a_tela_espelhada(self):
        """Espelhar o que o olho extraiu dá o mesmo que extrair da tela espelhada."""
        rng = np.random.default_rng(0)
        telas = rng.integers(0, 255, (4, 90, 160), dtype=np.uint8)
        retratos = np.stack([retrato(t, a) for t, a in zip(telas[1:], telas[:-1])])
        de_espelho = np.stack([retrato(t[:, ::-1], a[:, ::-1]) for t, a in zip(telas[1:], telas[:-1])])
        np.testing.assert_allclose(espelhar(retratos), de_espelho, atol=1e-6)
        np.testing.assert_allclose(espelhar_memoria(memorias_da_sessao(retratos)),
                                   memorias_da_sessao(de_espelho), atol=1e-5)
        np.testing.assert_array_equal(espelhar(espelhar(retratos)), retratos)  # duas vezes: volta

    def test_passado_nao_atravessa_sessoes(self):
        y = np.zeros((10, len(ACOES)), np.float32)
        dados = treinar.Dados([sessao(np.zeros((10, 2016)), y, np.zeros(10), "a"),
                               sessao(np.ones((10, 2016)), y, np.zeros(10), "b")])
        self.assertEqual(dados.passado[10], 10)  # 1º quadro da sessão b olha para ele mesmo
        self.assertEqual(dados.passado[19], 19 - ATRASO_OLHO)


def dados_do_jogo_demo():
    """No jogo demo, o "jogador" anda para a direita quando o boneco está à esquerda."""
    jogo = JogoDemo()
    retratos, teclas, anterior = [], [], None
    for i in range(900):
        tela = reduzir(jogo.quadro())
        retratos.append(retrato(tela, anterior))
        anterior = tela
        y = np.zeros(len(ACOES), np.float32)
        y[ACOES.index("Direita")] = jogo.x < 240
        y[ACOES.index("Esquerda")] = jogo.x >= 240
        teclas.append(y)
        acoes = {a: 0.0 for a in ACOES}
        acoes["Direita" if (i // 70) % 2 == 0 else "Esquerda"] = 1.0
        jogo.passo(acoes)
    dados = treinar.Dados([sessao(np.stack(retratos), np.stack(teclas), np.zeros(900), "demo")])
    dados.normalizar()
    return dados


class TesteAprende(unittest.TestCase):
    def aprende(self, arquitetura, epocas, extras=None):
        dados = dados_do_jogo_demo()
        antes = treinar.EPOCAS, treinar.EPOCAS_CONECTOMA
        treinar.EPOCAS = treinar.EPOCAS_CONECTOMA = epocas
        try:
            rede, _, aprendeu = treinar.treinar(dados, arquitetura)
            self.assertTrue(aprendeu)  # do zero, sempre
        finally:
            treinar.EPOCAS, treinar.EPOCAS_CONECTOMA = antes
        prev = treinar.prever(rede, dados, dados.valid) > 0.5
        real = dados.teclas[dados.valid] > 0.5
        acerto = (prev[:, ACOES.index("Direita")] == real[:, ACOES.index("Direita")]).mean()
        self.assertGreater(acerto, 0.9)

        # e o modelo salvo é lido pelo painel do mesmo jeito
        idx_valid = dados.valid
        modelo = Imitacao({
            **rede.para_salvar(), **(extras or {}), "media": dados.media, "desvio": dados.desvio,
            "acoes": np.array(ACOES), "n_quadros": 900, "versao_olho": VERSAO_OLHO, "arquitetura": arquitetura,
        })
        idx = dados.valid[:5]
        np.testing.assert_allclose(
            modelo.prever(entrada(VERSAO_OLHO, dados.retratos[idx], dados.retratos[dados.passado[idx]],
                                  dados.memoria[idx].astype(np.float32))),
            rede.prever(dados.entrada(idx)), rtol=1e-4, atol=1e-5,
        )
        return modelo

    def test_rede_inventada_aprende_uma_regra_simples(self):
        self.aprende("mlp", 10)

    @unittest.skipUnless(ARQUIVO_CONECTOMA.exists(), "rode preparar_conectoma.py antes")
    def test_cerebro_do_conectoma_aprende_uma_regra_simples(self):
        conectoma = np.load(ARQUIVO_CONECTOMA)
        grupos = {f"grupos_{k}": conectoma[f"grupos_{k}"] for k in ("visual", "central", "descendente")}
        modelo = self.aprende("conectoma", 10, grupos)
        ativ = modelo.atividades(np.zeros(modelo.w1.shape[0], np.float32))
        self.assertEqual(len(ativ["descendente"]), len(grupos["grupos_descendente"]))


def gravar_estado(pasta, vida, alma, dano_chefe, cenas_quadro):
    """Uma parte de gravação só com as colunas do plugin que estado_da_sessao lê
    (cena "" = quadro sem o plugin)."""
    nomes = sorted({c for c in cenas_quadro if c})
    n = len(cenas_quadro)
    np.savez(pasta / "parte_000.npz", teclas=np.zeros((n, len(ACOES)), bool),
             jogo_vida=np.array(vida, np.float32), jogo_vida_azul=np.zeros(n, np.float32),
             jogo_alma=np.array(alma, np.float32), jogo_dano_chefe=np.array(dano_chefe, np.float32),
             jogo_cena=np.array([nomes.index(c) if c else -1 for c in cenas_quadro], np.int16),
             jogo_cenas=np.array(nomes, dtype=str))


class TesteEstadoDoJogo(unittest.TestCase):
    def coluna(self, estado, nome):
        return estado[:, treinar.ESTADO_JOGO.index(nome)]

    def test_estado_da_sessao(self):
        nan = np.nan
        # 2 quadros sem plugin, 3 na oficina, 5 na arena, 2 na oficina, 3 de novo na arena
        cenas = [""] * 2 + ["GG_Workshop"] * 3 + ["GG_Gruz_Mother"] * 5 + ["GG_Workshop"] * 2 + ["GG_Gruz_Mother"] * 3
        vida = [nan, nan, 5, 5, 5, 5, 4, 3, 2, 1, 0, 5, 5, 5, 5]
        alma = [nan, nan, 0, 0, 0, 33, 66, 99, 20, 20, 0, 0, 0, 0, 0]
        dano = [nan, nan, 400, 400, 400, 400, 600, 800, 900, 1500, 1500, 1500, 1500, 1700, 1900]
        with tempfile.TemporaryDirectory() as d:
            gravar_estado(Path(d), vida, alma, dano, cenas)
            e = treinar.estado_da_sessao(Path(d), 17)  # 2 quadros a mais: a gravação cresceu
        self.assertEqual(e.shape, (17, len(treinar.ESTADO_JOGO)))
        np.testing.assert_array_equal(self.coluna(e, "com_plugin"), [0, 0] + [1] * 13 + [0, 0])
        np.testing.assert_array_equal(self.coluna(e, "vida")[:12], [0, 0, 5, 5, 5, 5, 4, 3, 2, 1, 0, 5])
        np.testing.assert_array_equal(self.coluna(e, "vida_baixa")[:12], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0])
        np.testing.assert_array_equal(self.coluna(e, "alma_para_curar")[5:9], [1, 1, 1, 0])
        np.testing.assert_array_equal(self.coluna(e, "na_arena")[:12], [0] * 5 + [1] * 5 + [0, 0])
        # desde a entrada na arena, até o chefe inteiro (1000); na volta recomeça do zero
        np.testing.assert_allclose(self.coluna(e, "chefe_tirado")[:15],
                                   [0] * 5 + [0, 0.2, 0.4, 0.5, 1.0] + [0, 0] + [0, 0.2, 0.4], atol=1e-6)
        self.assertFalse(e[15:].any())

    def test_estimador_sabe_da_vida(self):
        """Com pouca vida o que vem depois é pior, e a tela não mostra isso: com o
        estado do jogo, o estimador erra menos o retorno esperado."""
        n = 7200
        baixa = (np.arange(n) // 600) % 3 == 0  # trechos de 20 s com 1 máscara
        recompensa = np.where(baixa, -0.1, 0.0).astype(np.float32)
        # a tela é sempre igual: só o estado do jogo pode explicar o retorno
        s = sessao(np.zeros((n, 2016), np.float32), np.zeros((n, len(ACOES)), np.float32), recompensa)
        s["estado"] = np.zeros((n, len(treinar.ESTADO_JOGO)), np.float32)
        s["estado"][:, treinar.ESTADO_JOGO.index("com_plugin")] = 1
        s["estado"][:, treinar.ESTADO_JOGO.index("vida_baixa")] = baixa
        dados = treinar.Dados([s])
        dados.normalizar()
        idx = np.sort(dados.treino)
        erro = {com: np.var(dados.retorno[idx] - treinar.valor_esperado(dados, idx, com_estado=com))
                for com in (False, True)}
        self.assertLess(erro[True], 0.5 * erro[False])
        treinar.pesar_pela_vantagem(dados)  # e o treino escolhe o que erra menos
        self.assertEqual(dados.estimador["usado"], "com_estado")

    def test_sem_nada_a_explicar_fica_o_de_antes(self):
        n = 1800
        dados = treinar.Dados([sessao(np.zeros((n, 2016), np.float32), np.zeros((n, len(ACOES)), np.float32),
                                      np.zeros(n))])
        dados.normalizar()
        treinar.pesar_pela_vantagem(dados)
        self.assertEqual(dados.estimador["usado"], "so_tela")

    def test_sessao_sem_estado_fica_zerada(self):
        n = 400
        dados = treinar.Dados([sessao(np.zeros((n, 2016), np.float32), np.zeros((n, len(ACOES)), np.float32),
                                      np.zeros(n))])
        self.assertEqual(dados.estado.shape, (n, len(treinar.ESTADO_JOGO)))
        self.assertFalse(dados.estado.any())


class TesteEspecialista(unittest.TestCase):
    def test_validacao_so_com_as_suas(self):
        zeros = lambda n: (np.zeros((n, 2016), np.float32), np.zeros((n, len(ACOES)), np.float32), np.zeros(n))
        dados = treinar.Dados([sessao(*zeros(3000), "mosca_x", True), sessao(*zeros(1500), "voce")])
        self.assertTrue(treinar.validar_com_voce(dados, treinar.MINIMO_VALIDACAO_SUA))
        self.assertTrue(len(dados.valid) and not dados.da_mosca[dados.valid].any())
        poucos = treinar.Dados([sessao(*zeros(3000), "mosca_x", True), sessao(*zeros(300), "voce")])
        antes = poucos.valid.copy()
        self.assertFalse(treinar.validar_com_voce(poucos, treinar.MINIMO_VALIDACAO_SUA))  # 30 quadros seus: fica tudo
        np.testing.assert_array_equal(poucos.valid, antes)

    def test_especialista_nao_precisa_imitar_melhor(self):
        """Partindo de uma versão que já imita bem e com um passo minúsculo, não dá
        para melhorar MELHORA_MINIMA: a geral desiste, o especialista segue com a
        época treinada (as lutas decidem)."""
        dados = dados_do_jogo_demo()
        antes = treinar.EPOCAS, treinar.TAXA_AJUSTE
        treinar.EPOCAS = 4
        try:
            boa, _, _ = treinar.treinar(dados, "mlp")
            base = {**boa.para_salvar(), "media": dados.media, "desvio": dados.desvio, "acoes": np.array(ACOES)}
            base = {k: v.copy() for k, v in base.items()}
            treinar.EPOCAS, treinar.TAXA_AJUSTE = 1, 1e-7
            _, _, aprendeu_geral = treinar.treinar(dados, "mlp", base)
            rede, _, aprendeu_esp = treinar.treinar(dados, "mlp", base, exigir_melhora=False)
        finally:
            treinar.EPOCAS, treinar.TAXA_AJUSTE = antes
        self.assertFalse(aprendeu_geral)
        self.assertTrue(aprendeu_esp)
        self.assertFalse(np.array_equal(rede.p["w2"], base["w2"]))  # a época treinada, não a base


if __name__ == "__main__":
    unittest.main()
