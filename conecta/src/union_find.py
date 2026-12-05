"""
Union-Find (conjuntos disjuntos): os grupos de municípios da Operação Conecta Brasil.

Cada município aponta para um "pai". Quem aponta para si mesmo é o chefe
(representante) do grupo. Duas operações:

    find(x)      -> devolve o chefe do grupo de x
    union(a, b)  -> junta os grupos de a e b (False se já eram o mesmo grupo: ciclo)

Otimizações que mantêm as árvores baixas, mesmo com milhares de operações:
    compressão de caminho  -> depois do find, todos do caminho apontam direto para o chefe
    união por rank         -> a árvore mais baixa fica embaixo da mais alta
"""


class UnionFind:

    def __init__(self, n):
        # municípios vão de 1 até n; a posição 0 não é usada
        self.pai = list(range(n + 1))   # no começo, cada município é chefe de si mesmo
        self.rank = [0] * (n + 1)       # altura aproximada da árvore de cada chefe
        self.grupos = n                 # no começo, cada município é um grupo isolado

    def find(self, x):
        """Devolve o chefe (representante) do grupo do município x."""
        # 1) sobe as setas até achar quem aponta para si mesmo
        chefe = x
        while self.pai[chefe] != chefe:
            chefe = self.pai[chefe]

        # 2) compressão de caminho: todo mundo que estava no caminho
        #    passa a apontar direto para o chefe
        while self.pai[x] != chefe:
            proximo = self.pai[x]
            self.pai[x] = chefe
            x = proximo

        return chefe

    def union(self, a, b):
        """
        Junta os grupos de a e b.
        Devolve True se juntou, ou False se já estavam no mesmo grupo
        (nesse caso a conexão formaria um ciclo).
        """
        chefe_a = self.find(a)
        chefe_b = self.find(b)

        if chefe_a == chefe_b:
            return False

        # união por rank: a árvore mais baixa fica embaixo da mais alta
        if self.rank[chefe_a] < self.rank[chefe_b]:
            chefe_a, chefe_b = chefe_b, chefe_a

        self.pai[chefe_b] = chefe_a

        # se as duas tinham a mesma altura, a árvore resultante cresce 1
        if self.rank[chefe_a] == self.rank[chefe_b]:
            self.rank[chefe_a] += 1

        self.grupos -= 1
        return True

    def conectados(self, a, b):
        """Diz se os municípios a e b estão no mesmo grupo."""
        return self.find(a) == self.find(b)
