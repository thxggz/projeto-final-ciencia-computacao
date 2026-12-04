"""
Testes do Bloom Filter (a 1ª trava).
Rodar a partir da pasta sentinela:   python -m unittest -v
"""
import unittest

from bloom import BloomFilter, dimensionar

from .exemplo import SUSPEITOS


class TestBloomFilter(unittest.TestCase):

    def test_painel_vazio_nao_reconhece_ninguem(self):
        filtro = BloomFilter(m=24, k=3)
        self.assertFalse(filtro.consultar("USR-8F31A92C"))

    def test_mesmo_id_sempre_gera_as_mesmas_posicoes(self):
        filtro = BloomFilter(m=1000, k=5)
        posicoes = filtro._posicoes("USR-8F31A92C")
        self.assertEqual(posicoes, filtro._posicoes("USR-8F31A92C"))
        self.assertEqual(len(posicoes), 5)

    def test_todo_inserido_e_possivelmente_conhecido(self):
        # RF06: quem foi inserido NUNCA pode dar DEFINITIVAMENTE_DESCONHECIDO
        filtro = BloomFilter(m=1000, k=5)
        ids = [f"USR-{numero:08X}" for numero in range(300)]
        for identificador in ids:
            filtro.inserir(identificador)
        for identificador in ids:
            self.assertTrue(filtro.consultar(identificador))

    def test_exemplo_da_pagina(self):
        filtro = BloomFilter(m=24, k=3)
        for suspeito in SUSPEITOS:
            filtro.inserir(suspeito)
        self.assertTrue(filtro.consultar("USR-07A0CA6E"))   # suspeito de verdade
        self.assertFalse(filtro.consultar("USR-B2B9437A"))  # descartado com certeza
        self.assertTrue(filtro.consultar("USR-CE4A2BBD"))   # o alarme falso da página

    def test_memoria_8_bits_por_byte(self):
        self.assertEqual(BloomFilter(m=16, k=3).memoria_bytes(), 2)
        self.assertEqual(BloomFilter(m=17, k=3).memoria_bytes(), 3)


class TestDimensionamento(unittest.TestCase):

    def test_exemplo_do_professor(self):
        # aula 24/08: 1 milhão de registros com 1% de erro -> ~9,6 milhões de bits
        m, k = dimensionar(1_000_000, 0.01)
        self.assertEqual(m, 9_585_059)
        self.assertEqual(k, 7)

    def test_menos_erro_pede_mais_memoria(self):
        m5, _ = dimensionar(2_000_000, 0.05)
        m1, _ = dimensionar(2_000_000, 0.01)
        m01, _ = dimensionar(2_000_000, 0.001)
        self.assertLess(m5, m1)
        self.assertLess(m1, m01)

    def test_taxa_observada_fica_perto_da_desejada(self):
        # insere 10 mil IDs e consulta 20 mil que NUNCA foram inseridos
        m, k = dimensionar(10_000, 0.01)
        filtro = BloomFilter(m, k)
        for numero in range(10_000):
            filtro.inserir(f"USR-{numero:08X}")
        alarmes_falsos = 0
        for numero in range(1_000_000, 1_020_000):
            if filtro.consultar(f"USR-{numero:08X}"):
                alarmes_falsos += 1
        self.assertLess(alarmes_falsos / 20_000, 0.02)   # pedimos 1%; aceitamos até 2%


if __name__ == "__main__":
    unittest.main()
