"""
Experimentos da Operação Conecta Brasil (seção 7 do enunciado).

1) Roda o programa nas redes A, B, C e na rede desconectada e mede:
   tempo total, memória, conexões selecionadas, custo final e conexões descartadas.
2) Mostra o efeito das otimizações do Union-Find (relatório, item d):
   compara com uma versão sem otimizações no pior caso (a "fila comprida").

Uso (dentro da pasta conecta):
    python src/gerar_redes.py      (uma vez, para criar as redes)
    python src/experimentos.py
"""
import os
import time
import tracemalloc

from conecta import RAIZ, grupos_isolados, kruskal, ler_rede, montar_historico, montar_saida
from union_find import UnionFind

REDES = [
    ("A: pequena rede", "rede_A.txt"),
    ("B: rede regional", "rede_B.txt"),
    ("C: rede nacional", "rede_C.txt"),
    ("Rede desconectada", "rede_desconectada.txt"),
]


def numero(valor):
    """250000 -> '250.000'"""
    return f"{valor:,}".replace(",", ".")


def decimal(valor, casas=3):
    """0.12345 -> '0,123'"""
    return f"{valor:.{casas}f}".replace(".", ",")


# ----------------------------------------------------------------------
# 1) Os cenários do enunciado
# ----------------------------------------------------------------------

def processar(caminho):
    """Tudo o que o programa principal faz com uma rede."""
    n, conexoes = ler_rede(caminho)
    selecionadas, uf = kruskal(n, conexoes)
    grupos = grupos_isolados(n, uf)
    montar_saida(n, conexoes, selecionadas, grupos)
    montar_historico(n, selecionadas)
    return n, conexoes, selecionadas, grupos


def medir(caminho):
    # 1ª execução: tempo
    inicio = time.perf_counter()
    n, conexoes, selecionadas, grupos = processar(caminho)
    tempo = time.perf_counter() - inicio

    # 2ª execução: memória (o tracemalloc deixa o programa mais lento, por isso fica separado)
    tracemalloc.start()
    processar(caminho)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "municipios": n,
        "conexoes": len(conexoes),
        "tempo": tempo,
        "memoria_mb": pico / 1024 / 1024,
        "selecionadas": len(selecionadas),
        "custo": sum(c for _, _, c in selecionadas),
        "descartadas": len(conexoes) - len(selecionadas),
        "situacao": "conectada" if len(grupos) == 1 else f"INVIÁVEL ({len(grupos)} grupos)",
    }


# ----------------------------------------------------------------------
# 2) O efeito das otimizações do Union-Find
# ----------------------------------------------------------------------

class UnionFindSemOtimizacao:
    """Versão ingênua, só para comparar: sem compressão de caminho e sem rank."""

    def __init__(self, n):
        self.pai = list(range(n + 1))

    def find(self, x):
        while self.pai[x] != x:
            x = self.pai[x]
        return x

    def union(self, a, b):
        chefe_a, chefe_b = self.find(a), self.find(b)
        if chefe_a == chefe_b:
            return False
        self.pai[chefe_a] = chefe_b         # sempre pendura o grupo de a embaixo do de b
        return True


def pior_caso(classe, n):
    """Junta 1-2, 2-3, 3-4... (forma uma fila comprida) e depois procura o chefe de todos."""
    uf = classe(n)
    inicio = time.perf_counter()
    for municipio in range(1, n):
        uf.union(municipio, municipio + 1)
    for municipio in range(1, n + 1):
        uf.find(municipio)
    return time.perf_counter() - inicio


# ----------------------------------------------------------------------

def main():
    pasta = os.path.join(RAIZ, "dados")
    linhas = [
        "| Cenário | Municípios | Conexões | Tempo total | Memória (pico) | Selecionadas | Custo final | Descartadas | Situação |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for nome, arquivo in REDES:
        print(f"Rodando {nome}...")
        r = medir(os.path.join(pasta, arquivo))
        linhas.append(
            f"| {nome} | {numero(r['municipios'])} | {numero(r['conexoes'])} | "
            f"{decimal(r['tempo'])} s | {decimal(r['memoria_mb'], 1)} MB | {numero(r['selecionadas'])} | "
            f"{numero(r['custo'])} | {numero(r['descartadas'])} | {r['situacao']} |"
        )

    n = 10_000
    print(f"Rodando o pior caso do Union-Find com {numero(n)} municípios...")
    tempo_simples = pior_caso(UnionFindSemOtimizacao, n)
    tempo_otimizado = pior_caso(UnionFind, n)

    texto = "\n".join(
        ["# Operação Conecta Brasil: experimentos", "", "## Cenários do enunciado", ""]
        + linhas
        + [
            "",
            f"## Efeito das otimizações do Union-Find (pior caso, {numero(n)} municípios)",
            "",
            "| Versão | Tempo |",
            "|---|---|",
            f"| Sem otimizações | {decimal(tempo_simples)} s |",
            f"| Com compressão de caminho + união por rank | {decimal(tempo_otimizado)} s |",
            "",
            f"A versão otimizada foi cerca de {tempo_simples / tempo_otimizado:.0f} vezes mais rápida.",
            "",
        ]
    )

    pasta_resultados = os.path.join(RAIZ, "resultados")
    os.makedirs(pasta_resultados, exist_ok=True)
    with open(os.path.join(pasta_resultados, "experimentos.md"), "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)

    print()
    print(texto)


if __name__ == "__main__":
    main()
