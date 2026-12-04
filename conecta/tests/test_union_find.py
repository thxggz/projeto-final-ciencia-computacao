"""
Testes do Union-Find (os grupos de municípios).
Rodar a partir da pasta conecta:   python -m unittest -v
"""
import unittest

from union_find import UnionFind


def profundidade(uf, x):
    """Quantas setas x precisa subir até o chefe (sem alterar a estrutura)."""
    passos = 0
    while uf.pai[x] != x:
        x = uf.pai[x]
        passos += 1
    return passos


class TestUnionFind(unittest.TestCase):

    def test_comeca_com_um_grupo_por_municipio(self):
        uf = UnionFind(5)
        self.assertEqual(uf.grupos, 5)
        self.assertFalse(uf.conectados(1, 2))

    def test_union_junta_grupos(self):
        uf = UnionFind(5)
        self.assertTrue(uf.union(1, 2))
        self.assertTrue(uf.union(2, 3))
        self.assertTrue(uf.conectados(1, 3))
        self.assertEqual(uf.grupos, 3)          # {1,2,3} {4} {5}

    def test_union_no_mesmo_grupo_formaria_ciclo(self):
        uf = UnionFind(3)
        uf.union(1, 2)
        uf.union(2, 3)
        self.assertFalse(uf.union(1, 3))        # 1 e 3 já estão ligados
        self.assertEqual(uf.grupos, 1)

    def test_compressao_de_caminho(self):
        # monta à mão uma fila comprida: 5 -> 4 -> 3 -> 2 -> 1
        uf = UnionFind(5)
        uf.pai = [0, 1, 1, 2, 3, 4]
        self.assertEqual(uf.find(5), 1)
        # depois do find, todos do caminho apontam direto para o chefe
        self.assertEqual(uf.pai, [0, 1, 1, 1, 1, 1])

    def test_arvores_ficam_baixas_mesmo_com_muitas_unioes(self):
        # restrição 5: nada de estruturas profundas, mesmo com milhares de operações
        n = 50_000
        uf = UnionFind(n)
        for municipio in range(1, n):
            uf.union(municipio, municipio + 1)
        maior = max(profundidade(uf, x) for x in range(1, n + 1))
        self.assertLessEqual(maior, 16)         # log2(50.000) ≈ 15,6


if __name__ == "__main__":
    unittest.main()
