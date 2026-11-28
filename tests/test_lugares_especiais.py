import unittest

from jogo_pds.application.historico import HistoricoTextual
from jogo_pds.domain.configuracao import Configuracao
from jogo_pds.domain.dados import Dados
from jogo_pds.domain.erros import ErroDeRegra
from jogo_pds.domain.estados.partida import AguardandoCompra, AguardandoDados, Finalizada
from jogo_pds.domain.eventos.observacao import Publicador
from jogo_pds.domain.jogador import Jogador
from jogo_pds.domain.jogo import Jogo
from jogo_pds.domain.logradouros import (
    Empresa, Imovel, Penalidade, PontoPartida, Premio, Teletransporte,
)
from jogo_pds.domain.tabuleiro import Tabuleiro
from jogo_pds.domain.taxas.estrategias import TaxaVariavel


class TestValidacaoLugaresEspeciais(unittest.TestCase):
    def test_rejeita_valores_invalidos_nas_casas_especiais_e_configuracao(self):
        for invalido in (-1, True, 1.5):
            for construir in (
                lambda: Premio("Prêmio", invalido),
                lambda: Penalidade("Penalidade", invalido),
                lambda: Teletransporte("Atalho", invalido),
                lambda: Configuracao(valor_premio=invalido),
                lambda: Configuracao(valor_penalidade=invalido),
            ):
                with self.subTest(valor=invalido, construir=construir), self.assertRaises(ErroDeRegra):
                    construir()

    def test_tabuleiro_rejeita_teletransporte_fora_em_loop_ou_encadeado(self):
        rua = Imovel("Rua", 10, 1)
        for casas in (
            [PontoPartida(), Teletransporte("Fora", 5)],
            [PontoPartida(), Teletransporte("Loop", 1)],
            [PontoPartida(), Teletransporte("A", 2), Teletransporte("B", 1)],
            [PontoPartida(), rua, Teletransporte("ParaOutro", 3), Teletransporte("Destino", 1)],
        ):
            with self.subTest(casas=casas), self.assertRaises(ErroDeRegra):
                Tabuleiro(casas)


class TestLugaresEspeciais(unittest.TestCase):
    def setUp(self):
        self.ana = Jogador("Ana", 100)
        self.beto = Jogador("Beto", 100)
        self.imovel_destino = Imovel("Rua Destino", 40, 20)
        self.empresa_variavel = Empresa("Energia", 40, TaxaVariavel(5))
        self.tabuleiro = Tabuleiro([
            PontoPartida(),
            self.imovel_destino,
            Premio("Restituição Fiscal", 50),
            Penalidade("Imposto Predial", 45),
            Teletransporte("Atalho Metropolitano", 1),
            Teletransporte("Desvio Industrial", 6),
            self.empresa_variavel,
            Imovel("Alameda Final", 40, 20),
        ])
        self.publicador = Publicador()
        self.historico = HistoricoTextual()
        self.publicador.inscrever(self.historico)
        self.jogo = Jogo([self.ana, self.beto], self.tabuleiro, self.publicador, 25)

    def test_premio_credita_saldo_registra_historico_e_passa_turno(self):
        self.jogo.informar_dados(Dados(1, 1))
        self.assertEqual(self.ana.posicao, 2)
        self.assertEqual(self.ana.saldo, 150)
        self.assertIs(self.jogo.jogador_atual, self.beto)
        self.assertIsInstance(self.jogo.estado, AguardandoDados)
        self.assertTrue(any("[premio]" in linha for linha in self.historico.linhas))

    def test_penalidade_pagavel_e_com_saldo_exato_nao_elimina(self):
        self.ana.debitar(55)  # fica com 45 exatos
        self.jogo.informar_dados(Dados(1, 2))
        self.assertEqual(self.ana.posicao, 3)
        self.assertEqual(self.ana.saldo, 0)
        self.assertFalse(self.ana.eliminado)
        self.assertIsNone(self.jogo.vencedor)
        self.assertIs(self.jogo.jogador_atual, self.beto)
        self.assertTrue(any("[penalidade]" in linha for linha in self.historico.linhas))

    def test_penalidade_impagavel_elimina_sem_saldo_negativo_e_finaliza(self):
        self.ana.debitar(56)  # fica com 44, insuficiente para pagar 45
        self.jogo.informar_dados(Dados(1, 2))
        self.assertEqual(self.ana.saldo, 44)
        self.assertTrue(self.ana.eliminado)
        self.assertIs(self.jogo.vencedor, self.beto)
        self.assertIsInstance(self.jogo.estado, Finalizada)
        self.assertTrue(any("[eliminacao]" in linha for linha in self.historico.linhas))

    def test_teletransporte_nao_paga_bonus_e_abre_oferta_no_destino(self):
        self.jogo.informar_dados(Dados(2, 2))  # vai para 4 e teletransporta para 1
        self.assertEqual(self.ana.posicao, 1)
        self.assertEqual(self.ana.saldo, 100)  # sem bônus da Partida
        self.assertIsInstance(self.jogo.estado, AguardandoCompra)
        self.assertIs(self.jogo.jogador_atual, self.ana)
        self.assertTrue(any("[deslocamento]" in linha for linha in self.historico.linhas))

    def test_teletransporte_para_empresa_variavel_usa_dados_da_jogada(self):
        self.empresa_variavel.comprar(self.beto)
        self.jogo.informar_dados(Dados(2, 3))  # soma 5 -> casa 5 -> teletransporta para 6
        self.assertEqual(self.ana.posicao, 6)
        self.assertEqual((self.ana.saldo, self.beto.saldo), (75, 85))
        self.assertIs(self.jogo.jogador_atual, self.beto)


if __name__ == "__main__":
    unittest.main()