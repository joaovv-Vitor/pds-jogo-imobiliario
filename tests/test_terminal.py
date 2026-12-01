import importlib
import pkgutil
import unittest

import jogo_pds
from jogo_pds.application.commands.acoes import Comprar, InformarDados, RecusarCompra
from jogo_pds.domain.configuracao import Configuracao
from jogo_pds.domain.dados import Dados
from jogo_pds.domain.estados.partida import Finalizada
from jogo_pds.main import criar_jogo_demo
from jogo_pds.presentation.cli.terminal import Terminal


class TestIntegracao(unittest.TestCase):
    def test_imports_dos_pacotes_sem_abrir_terminal(self):
        for modulo in pkgutil.walk_packages(jogo_pds.__path__, jogo_pds.__name__ + "."):
            if modulo.name != "jogo_pds.__main__":
                with self.subTest(modulo=modulo.name):
                    importlib.import_module(modulo.name)

    def test_comandos_coordenam_partida_e_historico(self):
        controlador, historico = criar_jogo_demo(Configuracao(taxa_fixa=15))
        controlador.executar(InformarDados(Dados(1, 1)))
        controlador.executar(Comprar())
        controlador.executar(InformarDados(Dados(1, 1)))
        self.assertEqual(tuple(j.saldo for j in controlador.jogo.jogadores), (215, 285))
        self.assertTrue(any("[pagamento]" in linha for linha in historico.linhas))
        controlador.executar(InformarDados(Dados(1, 1)))
        controlador.executar(RecusarCompra())
        self.assertTrue(any("[compra_recusada]" in linha for linha in historico.linhas))

    def test_terminal_recupera_entradas_invalidas_e_exibe_portfolios(self):
        controlador, historico = criar_jogo_demo()
        entradas = iter([
            "", "dados x 2", "dados 0 6", "dados 1", "comprar",
            "ajuda", "dados 1 1", "dados 2 2", "comprar", "sair",
        ])
        saidas = []
        Terminal(controlador, historico, lambda _: next(entradas), saidas.append).executar()
        texto = "\n".join(saidas)
        self.assertIn("Entrada inválida", texto)
        self.assertIn("Ação rejeitada", texto)
        self.assertIn("Jogador da vez: Jogador 2", texto)
        self.assertIn("empresas: Companhia de Água", texto)
        self.assertIn("saldo 200", texto)
        self.assertIn("sem declarar vencedor", texto)
        self.assertEqual(texto.count("[compra]"), 1)

    def test_terminal_finaliza_apos_eliminacao(self):
        config = Configuracao(saldo_inicial=100, preco_empresa=20, taxa_fixa=101)
        controlador, historico = criar_jogo_demo(config)
        entradas = iter(["dados 1 1", "comprar", "dados 1 1"])
        saidas = []
        Terminal(controlador, historico, lambda _: next(entradas), saidas.append).executar()
        self.assertIsInstance(controlador.jogo.estado, Finalizada)
        self.assertIn("Vencedor: Jogador 1", "\n".join(saidas))

    def test_tabuleiro_padrao_exibe_casas_especiais_ate_a_vitoria(self):
        controlador, historico = criar_jogo_demo()
        entradas = iter([
            "dados 6 5", "dados 5 1", "comprar", "dados 6 4", "comprar",
            "dados 5 3", "comprar", "dados 3 3", "dados 4 2", "comprar",
            "dados 1 4", "dados 2 2",
        ])
        saidas = []
        Terminal(controlador, historico, lambda _: next(entradas), saidas.append).executar()
        texto = "\n".join(saidas)
        for trecho in (
            "[penalidade] Jogador 1 pagou penalidade de 70",
            "Oferta: Rua do Sol, 80 créditos",
            "[bonus] Jogador 1 recebeu 5",
            "[premio] Jogador 1 recebeu prêmio de 20 créditos",
            "[deslocamento] Jogador 2 foi deslocado por Atalho Metropolitano para a posição 7",
            "[pagamento] Jogador 1 pagou 30 a Jogador 2 por Companhia de Energia",
            "[eliminacao] Jogador 2 não conseguiu pagar penalidade de 70 em Taxa Municipal",
            "Vencedor: Jogador 1",
        ):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, texto)
        jogo = controlador.jogo
        self.assertIsInstance(jogo.estado, Finalizada)
        self.assertEqual(tuple(j.saldo for j in jogo.jogadores), (150, 55))
        self.assertTrue(jogo.jogadores[1].eliminado)

    def test_terminal_trata_fim_da_entrada_e_interrupcao(self):
        for interrupcao in (EOFError, KeyboardInterrupt):
            with self.subTest(interrupcao=interrupcao):
                controlador, historico = criar_jogo_demo()
                saidas = []

                def entrada(_):
                    raise interrupcao

                Terminal(controlador, historico, entrada, saidas.append).executar()
                self.assertIn("sem declarar vencedor", saidas[-1])
                self.assertIsNone(controlador.jogo.vencedor)


if __name__ == "__main__":
    unittest.main()
