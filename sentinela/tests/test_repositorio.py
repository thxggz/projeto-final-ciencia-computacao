"""
Testes do repositório (o banco SQLite, a 2ª trava).
Rodar a partir da pasta sentinela:   python -m unittest -v
"""
import unittest

from repositorio import Repositorio

from .exemplo import SUSPEITOS


class TestRepositorio(unittest.TestCase):

    def setUp(self):
        self.banco = Repositorio(":memory:")    # banco temporário, só na memória
        self.banco.guardar_varios(SUSPEITOS)

    def tearDown(self):
        self.banco.fechar()

    def test_encontra_quem_foi_guardado(self):
        self.assertTrue(self.banco.existe("USR-07A0CA6E"))

    def test_nao_encontra_quem_nunca_foi_guardado(self):
        self.assertFalse(self.banco.existe("USR-CE4A2BBD"))

    def test_guardar_repetido_nao_duplica(self):
        self.banco.guardar_varios(SUSPEITOS)
        self.assertEqual(self.banco.quantidade(), 10)

    def test_tabela_tem_indice(self):
        # restrição 5 do enunciado: "tabela indexada"
        indices = self.banco.conexao.execute("PRAGMA index_list('historico')").fetchall()
        self.assertGreater(len(indices), 0)


if __name__ == "__main__":
    unittest.main()
