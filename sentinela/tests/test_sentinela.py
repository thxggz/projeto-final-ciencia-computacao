"""
Testes do programa principal: as duas travas juntas + o placar.
Rodar a partir da pasta sentinela:   python -m unittest -v
"""
import os
import tempfile
import unittest

from bloom import BloomFilter
from repositorio import Repositorio
from sentinela import Monitor, classificar, formatar_resultado, preparar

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


class TestHistoricoNovo(unittest.TestCase):

    def test_trocar_o_historico_remonta_o_banco(self):
        # dados inéditos: com outro historico.txt, o banco antigo não pode ser reaproveitado
        with tempfile.TemporaryDirectory() as pasta:
            config = {
                "historico": os.path.join(pasta, "historico.txt"),
                "banco": os.path.join(pasta, "historico.db"),
                "quantidade_esperada": 100,
                "taxa_alarmes_falsos": 0.01,
            }

            with open(config["historico"], "w", encoding="utf-8") as arquivo:
                arquivo.write("\n".join(SUSPEITOS) + "\n")
            _, banco, _ = preparar(config)
            banco.fechar()

            novos = ["USR-00000001", "USR-00000002", "USR-00000003"]
            with open(config["historico"], "w", encoding="utf-8") as arquivo:
                arquivo.write("\n".join(novos) + "\n")
            filtro, banco, _ = preparar(config)
            resultado = classificar("USR-00000002", filtro, banco, Monitor())
            antigo = banco.existe(SUSPEITOS[0])
            banco.fechar()

            self.assertEqual(resultado, ("POSSIVELMENTE_CONHECIDO", "ENCONTRADO"))
            self.assertFalse(antigo)


if __name__ == "__main__":
    unittest.main()
