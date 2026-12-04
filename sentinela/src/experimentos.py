"""
Experimentos da Operação Sentinela (seção 7 do enunciado).

Roda o programa três vezes, trocando só a taxa desejada de alarmes falsos
(A = 5%, B = 1%, C = 0,1%), e salva a tabela comparativa em
resultados/experimentos.md.

Uso (dentro da pasta sentinela):   python src/experimentos.py
"""
import os

from sentinela import RAIZ, carregar_config, decimal, executar, numero, porcento

CONFIGURACOES = [("A", 0.05), ("B", 0.01), ("C", 0.001)]


def main():
    caminho_config = os.path.join(RAIZ, "config.json")

    # roda as três configurações
    resultados = []
    for nome, taxa in CONFIGURACOES:
        print(f"Rodando a configuração {nome} ({porcento(taxa)})...")
        config = carregar_config(caminho_config, taxa)
        resultados.append(executar(config))

    # uma linha da tabela por medida, uma coluna por configuração
    medidas = [
        ("Taxa desejada de alarmes falsos",      [porcento(r["taxa_desejada"]) for r in resultados]),
        ("Tamanho do filtro (m, bits)",          [numero(r["m"]) for r in resultados]),
        ("Funções de hash por ID (k)",           [str(r["k"]) for r in resultados]),
        ("Memória do filtro",                    [decimal(r["memoria_bytes"] / 1024 / 1024) + " MB" for r in resultados]),
        ("Tempo para processar o histórico",     [decimal(r["tempo_historico"]) + " s" for r in resultados]),
        ("Tempo para executar as consultas",     [decimal(r["tempo_consultas"]) + " s" for r in resultados]),
        ("Consultas dispensadas da verificação", [numero(r["dispensadas"]) for r in resultados]),
        ("Verificações definitivas realizadas",  [numero(r["verificacoes"]) for r in resultados]),
        ("Alarmes falsos",                       [numero(r["alarmes_falsos"]) for r in resultados]),
        ("Taxa observada de alarmes falsos",     [porcento(r["taxa_observada"]) for r in resultados]),
    ]
    linhas = ["| Medida | Config. A | Config. B | Config. C |", "|---|---|---|---|"]
    for titulo, valores in medidas:
        linhas.append(f"| {titulo} | " + " | ".join(valores) + " |")

    # para comparar: os mesmos identificadores guardados por inteiro
    tamanho_texto = os.path.getsize(config["historico"]) / 1024 / 1024
    tamanho_banco = os.path.getsize(config["banco"]) / 1024 / 1024

    cabecalho = [
        "# Operação Sentinela: experimentos",
        "",
        f"Histórico: {numero(config['quantidade_esperada'])} identificadores · "
        f"consultas: {numero(resultados[0]['consultas'])}",
        "",
    ]
    rodape = [
        "",
        f"Para comparação, os mesmos identificadores guardados por inteiro ocupam "
        f"{decimal(tamanho_texto, 1)} MB em texto (historico.txt) e "
        f"{decimal(tamanho_banco, 1)} MB no banco SQLite.",
        "",
    ]
    texto = "\n".join(cabecalho + linhas + rodape)
    with open(os.path.join(config["saida"], "experimentos.md"), "w", encoding="utf-8") as arquivo:
        arquivo.write(texto)

    print()
    print(texto)


if __name__ == "__main__":
    main()
