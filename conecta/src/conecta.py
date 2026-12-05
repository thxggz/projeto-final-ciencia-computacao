"""
Operação Conecta Brasil: o programa principal.

Escolhe as conexões de fibra que ligam todos os municípios com o menor custo
total, usando o algoritmo de Kruskal com a estrutura Union-Find:

    1. ordena as conexões da mais barata para a mais cara
    2. para cada conexão:
         laço (município ligado a ele mesmo)      -> ignora
         municípios em grupos diferentes          -> ACEITA e junta os grupos
         municípios já no mesmo grupo             -> descarta (formaria um ciclo)
    3. para quando sobra um grupo só (N - 1 conexões)

Se no fim sobrar mais de um grupo, o projeto é inviável e os grupos isolados são listados.

Uso (dentro da pasta conecta):
    python src/conecta.py exemplos/rede_enunciado.txt
    python src/conecta.py exemplos/rede_enunciado.txt --conectados 1 7
"""
import argparse
import os

from union_find import UnionFind

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # a pasta conecta/
LIMITE_NA_TELA = 20      # redes grandes: a tela mostra só as primeiras conexões


def ler_rede(caminho):
    """Lê o arquivo da rede. Devolve N e a lista de conexões (a, b, custo)."""
    with open(caminho, encoding="utf-8") as arquivo:
        n, m = map(int, arquivo.readline().split())
        conexoes = []
        for _ in range(m):
            a, b, custo = map(int, arquivo.readline().split())
            if not (1 <= a <= n and 1 <= b <= n):
                raise ValueError(f"conexão {a} - {b}: municípios vão de 1 até {n}")
            conexoes.append((a, b, custo))
    return n, conexoes


def kruskal(n, conexoes):
    """
    Devolve (selecionadas, uf):
        selecionadas = as conexões escolhidas, na ordem em que foram escolhidas
        uf           = o Union-Find final (diz quem ficou no grupo de quem)
    """
    uf = UnionFind(n)
    selecionadas = []

    # da mais barata para a mais cara; no empate, pelos números dos municípios
    ordenadas = sorted(conexoes, key=lambda c: (c[2], min(c[0], c[1]), max(c[0], c[1])))

    for a, b, custo in ordenadas:
        if a == b:
            continue                            # laço: nunca ajuda a conectar
        if uf.union(a, b):                      # grupos diferentes -> aceita
            selecionadas.append((a, b, custo))
            if uf.grupos == 1:
                break                           # todos conectados: N - 1 conexões
        # se o union devolveu False, já estavam no mesmo grupo: descarta

    return selecionadas, uf


def grupos_isolados(n, uf):
    """Lista os municípios de cada grupo (o representante é a chave)."""
    grupos = {}
    for municipio in range(1, n + 1):
        grupos.setdefault(uf.find(municipio), []).append(municipio)
    return list(grupos.values())


def montar_saida(n, conexoes, selecionadas, grupos, limite=None):
    """
    O relatório no formato do enunciado (seção 6).
    limite: quantas conexões listar (None = todas). Usado só para não encher a tela em redes grandes.
    """
    custo_total = sum(custo for _, _, custo in selecionadas)
    linhas = [
        "=== CONECTA BRASIL ===",
        "",
        f"Municípios analisados: {n}",
        f"Conexões disponíveis: {len(conexoes)}",
        "",
        "Conexões selecionadas:",
        "",
    ]
    mostradas = selecionadas if limite is None else selecionadas[:limite]
    for a, b, custo in mostradas:
        linhas.append(f"{a} - {b} | Custo: {custo}")
    if len(mostradas) < len(selecionadas):
        linhas.append(f"... e mais {len(selecionadas) - len(mostradas)} conexões (lista completa em saida.txt)")
    linhas += [
        "",
        "----------------------------",
        "",
        f"Total de conexões: {len(selecionadas)}",
        f"Custo total: {custo_total}",
        "",
    ]

    if len(grupos) == 1:
        # RF09: relatório financeiro, só quando a rede completa é viável
        custo_todas = sum(custo for _, _, custo in conexoes)
        economia = custo_todas - custo_total
        taxa = economia / custo_todas * 100 if custo_todas > 0 else 0.0   # rede sem conexões: nada a economizar
        percentual = f"{taxa:.2f}".replace(".", ",")
        linhas += [
            f"Custo de todas as conexões: {custo_todas}",
            f"Economia obtida: {economia}",
            f"Economia percentual: {percentual}%",
            "",
            "Situação: REDE COMPLETAMENTE CONECTADA",
        ]
    else:
        # RF08: projeto inviável, lista os grupos que ficaram isolados
        linhas += [
            "Situação: PROJETO INVIÁVEL",
            f"Grupos de municípios isolados: {len(grupos)}",
        ]
        for numero, grupo in enumerate(grupos, start=1):
            linhas.append(f"Grupo {numero}: " + ", ".join(str(m) for m in grupo))

    return "\n".join(linhas)


def montar_historico(n, selecionadas):
    """RF07: cada conexão escolhida e quantos grupos sobraram depois dela."""
    blocos = []
    for i, (a, b, custo) in enumerate(selecionadas, start=1):
        grupos_restantes = n - i        # cada conexão aceita junta 2 grupos em 1
        blocos.append(f"Conexão: {a} - {b}\nCusto: {custo}\nGrupos independentes restantes: {grupos_restantes}\n")
    return "\n".join(blocos)


def main():
    parser = argparse.ArgumentParser(description="Operação Conecta Brasil")
    parser.add_argument("rede", help="arquivo da rede (1ª linha: N M; depois: A B C)")
    parser.add_argument("--saida", default=os.path.join(RAIZ, "resultados"),
                        help="pasta onde saida.txt e historico.txt são gravados")
    parser.add_argument("--conectados", nargs=2, type=int, metavar=("A", "B"),
                        help="consulta se os municípios A e B ficaram conectados")
    args = parser.parse_args()

    n, conexoes = ler_rede(args.rede)
    selecionadas, uf = kruskal(n, conexoes)
    grupos = grupos_isolados(n, uf)

    # na tela: resumido se a rede for grande · no arquivo: completo
    print(montar_saida(n, conexoes, selecionadas, grupos, limite=LIMITE_NA_TELA))

    os.makedirs(args.saida, exist_ok=True)
    with open(os.path.join(args.saida, "saida.txt"), "w", encoding="utf-8") as arquivo:
        arquivo.write(montar_saida(n, conexoes, selecionadas, grupos) + "\n")
    with open(os.path.join(args.saida, "historico.txt"), "w", encoding="utf-8") as arquivo:
        arquivo.write(montar_historico(n, selecionadas))

    # RF10: consulta de conectividade (só com as conexões selecionadas)
    if args.conectados:
        a, b = args.conectados
        resposta = "SIM" if uf.conectados(a, b) else "NÃO"
        print(f"\nOs municípios {a} e {b} estão conectados? {resposta}")


if __name__ == "__main__":
    main()
