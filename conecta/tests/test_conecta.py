"""
Testes do programa principal (Kruskal + saída).
Rodar a partir da pasta conecta:   python -m unittest -v
"""
import itertools
import os
import random
import unittest

from conecta import grupos_isolados, kruskal, ler_rede, montar_historico, montar_saida
from union_find import UnionFind

EXEMPLOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exemplos")


def custo(conexoes):
    return sum(c for _, _, c in conexoes)


class TestRedePequena(unittest.TestCase):
    """O exemplo do enunciado: a saída tem que ser exatamente a do enunciado."""

    def setUp(self):
        self.n, self.conexoes = ler_rede(os.path.join(EXEMPLOS, "rede_enunciado.txt"))
        self.selecionadas, self.uf = kruskal(self.n, self.conexoes)

    def test_conexoes_escolhidas(self):
        self.assertEqual(self.selecionadas,
                         [(6, 7, 3), (5, 6, 4), (1, 3, 5), (4, 5, 6), (3, 4, 7), (1, 2, 8)])
        self.assertEqual(custo(self.selecionadas), 33)

    def test_saida_igual_ao_enunciado(self):
        saida = montar_saida(self.n, self.conexoes, self.selecionadas,
                             grupos_isolados(self.n, self.uf))
        self.assertIn("Custo total: 33", saida)
        self.assertIn("Custo de todas as conexões: 88", saida)
        self.assertIn("Economia obtida: 55", saida)
        self.assertIn("Economia percentual: 62,50%", saida)
        self.assertIn("Situação: REDE COMPLETAMENTE CONECTADA", saida)

    def test_historico_conta_os_grupos(self):
        historico = montar_historico(self.n, self.selecionadas)
        self.assertIn("Conexão: 6 - 7\nCusto: 3\nGrupos independentes restantes: 6", historico)
        self.assertIn("Conexão: 1 - 2\nCusto: 8\nGrupos independentes restantes: 1", historico)

    def test_consulta_de_conectividade(self):
        # RF10: com as conexões escolhidas, todos ficaram ligados
        self.assertTrue(self.uf.conectados(1, 7))


class TestRedeDesconectada(unittest.TestCase):

    def test_projeto_inviavel_com_dois_grupos(self):
        n, conexoes = ler_rede(os.path.join(EXEMPLOS, "rede_desconectada.txt"))
        selecionadas, uf = kruskal(n, conexoes)
        grupos = grupos_isolados(n, uf)
        self.assertEqual(len(selecionadas), 4)                    # 6 municípios - 2 grupos
        self.assertEqual(sorted(grupos), [[1, 2, 3], [4, 5, 6]])
        self.assertFalse(uf.conectados(1, 4))
        saida = montar_saida(n, conexoes, selecionadas, grupos)
        self.assertIn("Situação: PROJETO INVIÁVEL", saida)
        self.assertNotIn("Economia", saida)                       # RF09: só quando é viável


class TestCustosIguais(unittest.TestCase):

    def test_quadrado_com_todos_os_cabos_iguais(self):
        # 1-2-3-4-1, todos custam 10: qualquer 3 cabos servem, o custo mínimo é 30
        conexoes = [(1, 2, 10), (2, 3, 10), (3, 4, 10), (4, 1, 10)]
        selecionadas, uf = kruskal(4, conexoes)
        self.assertEqual(len(selecionadas), 3)
        self.assertEqual(custo(selecionadas), 30)
        self.assertEqual(uf.grupos, 1)

    def test_ordem_do_arquivo_nao_muda_o_resultado(self):
        # no empate, o desempate é pelos números dos municípios, então a ordem de entrada não importa
        conexoes = [(1, 2, 5), (2, 3, 5), (1, 3, 5), (3, 4, 2), (4, 5, 5), (2, 5, 5)]
        esperado, _ = kruskal(5, conexoes)
        embaralhadas = conexoes[:]
        random.Random(1).shuffle(embaralhadas)
        resultado, _ = kruskal(5, embaralhadas)
        self.assertEqual(resultado, esperado)


class TestLacoEDuplicada(unittest.TestCase):

    def test_laco_e_ignorado_e_duplicada_mais_cara_e_descartada(self):
        conexoes = [(1, 1, 1), (1, 2, 9), (1, 2, 4), (2, 3, 3)]
        selecionadas, _ = kruskal(3, conexoes)
        self.assertEqual(selecionadas, [(2, 3, 3), (1, 2, 4)])

    def test_um_municipio_sem_conexoes(self):
        # caso extremo: já está "conectado" sozinho e não há nada a economizar
        selecionadas, uf = kruskal(1, [])
        saida = montar_saida(1, [], selecionadas, grupos_isolados(1, uf))
        self.assertIn("Economia percentual: 0,00%", saida)
        self.assertIn("Situação: REDE COMPLETAMENTE CONECTADA", saida)


class TestCustoMinimo(unittest.TestCase):
    """Prova o 'menor custo': compara o Kruskal com TODAS as combinações possíveis."""

    def test_kruskal_contra_forca_bruta(self):
        sorteio = random.Random(42)
        comparadas = 0
        for _ in range(20):
            n = 6
            conexoes = [(sorteio.randint(1, n), sorteio.randint(1, n), sorteio.randint(1, 20))
                        for _ in range(10)]
            selecionadas, uf = kruskal(n, conexoes)
            if uf.grupos != 1:
                continue                                          # rede sorteada sem solução

            # força bruta: toda combinação de n-1 cabos que liga todo mundo
            menor = None
            for combinacao in itertools.combinations(conexoes, n - 1):
                teste = UnionFind(n)
                for a, b, _ in combinacao:
                    teste.union(a, b)
                if teste.grupos == 1:
                    if menor is None or custo(combinacao) < menor:
                        menor = custo(combinacao)

            self.assertEqual(custo(selecionadas), menor)
            comparadas += 1

        self.assertGreaterEqual(comparadas, 10)    # garante que o teste comparou de verdade


if __name__ == "__main__":
    unittest.main()
