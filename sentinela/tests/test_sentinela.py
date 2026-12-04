"""
Testes do programa principal: as duas travas juntas + o placar.
Rodar a partir da pasta sentinela:   python -m unittest -v
"""
import unittest

from bloom import BloomFilter
from repositorio import Repositorio
from sentinela import Monitor, classificar, formatar_resultado

from .exemplo import PEDIDOS, SUSPEITOS


class TestSentinela(unittest.TestCase):

    def setUp(self):
        # fase 1 com o exemplo pequeno: 24 bits, k = 3
        self.filtro = BloomFilter(m=24, k=3)
        self.banco = Repositorio(":memory:")
        for suspeito in SUSPEITOS:
            self.filtro.inserir(suspeito)
        self.banco.guardar_varios(SUSPEITOS)
        self.monitor = Monitor()

    def tearDown(self):
        self.banco.fechar()

    def test_tres_resultados_possiveis(self):
        self.assertEqual(classificar("USR-07A0CA6E", self.filtro, self.banco, self.monitor),
                         ("POSSIVELMENTE_CONHECIDO", "ENCONTRADO"))
        self.assertEqual(classificar("USR-B2B9437A", self.filtro, self.banco, self.monitor),
                         ("DEFINITIVAMENTE_DESCONHECIDO", "DISPENSADA"))
        self.assertEqual(classificar("USR-CE4A2BBD", self.filtro, self.banco, self.monitor),
                         ("POSSIVELMENTE_CONHECIDO", "NÃO_ENCONTRADO"))

    def test_placar_da_pagina(self):
        for pedido in PEDIDOS:
            classificar(pedido, self.filtro, self.banco, self.monitor)
        self.assertEqual(self.monitor.consultas, 6)
        self.assertEqual(self.monitor.dispensadas, 2)
        self.assertEqual(self.monitor.verificacoes, 4)
        self.assertEqual(self.monitor.encontrados, 3)
        self.assertEqual(self.monitor.alarmes_falsos, 1)
        # 1 alarme falso ÷ 3 desconhecidos (2 dispensados + 1 alarme falso)
        self.assertAlmostEqual(self.monitor.taxa_alarmes_falsos(), 1 / 3)

    def test_nenhum_suspeito_e_dispensado(self):
        # RF06 passando pelo programa principal
        for suspeito in SUSPEITOS:
            classificacao, _ = classificar(suspeito, self.filtro, self.banco, self.monitor)
            self.assertEqual(classificacao, "POSSIVELMENTE_CONHECIDO")

    def test_formato_de_saida_do_enunciado(self):
        self.assertEqual(
            formatar_resultado("USR-00000001", "DEFINITIVAMENTE_DESCONHECIDO", "DISPENSADA"),
            "USR-00000001\nClassificação: DEFINITIVAMENTE_DESCONHECIDO\nVerificação definitiva: DISPENSADA\n",
        )


if __name__ == "__main__":
    unittest.main()
