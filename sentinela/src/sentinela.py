"""
Operação Sentinela: o programa principal (o "maestro").

Liga as duas travas na ordem do fluxo:

    FASE 1  lê o historico.txt e guarda cada suspeito
            no BANCO (SQLite, em disco) e no BLOOM FILTER (bits, na memória)

    FASE 2  lê o consultas.txt e classifica cada pedido:
            filtro diz "não"    -> DEFINITIVAMENTE_DESCONHECIDO (dispensa o banco)
            filtro diz "talvez" -> POSSIVELMENTE_CONHECIDO -> o banco confere

    FIM     grava o resultado de cada pedido e o relatório de execução

Uso (dentro da pasta sentinela):
    python src/sentinela.py                            consulta em lote (todo o consultas.txt)
    python src/sentinela.py --taxa 0.05                outra taxa, sem mexer no código
    python src/sentinela.py --consultar USR-8F31A92C   consulta individual
"""
import argparse
import json
import os
import time

from bloom import BloomFilter, dimensionar
from repositorio import Repositorio

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # a pasta sentinela/


# ----------------------------------------------------------------------
# Monitoramento (RF07): o placar das consultas
# ----------------------------------------------------------------------

class Monitor:

    def __init__(self):
        self.consultas = 0          # pedidos processados
        self.dispensadas = 0        # filtro disse "não": nem foram ao banco
        self.verificacoes = 0       # filtro disse "talvez": foram ao banco
        self.encontrados = 0        # banco confirmou: suspeito de verdade
        self.alarmes_falsos = 0     # banco negou: os bits eram de outros IDs

    def taxa_alarmes_falsos(self):
        """Alarmes falsos ÷ pedidos realmente desconhecidos (definição do enunciado)."""
        desconhecidos = self.dispensadas + self.alarmes_falsos
        if desconhecidos == 0:
            return 0.0
        return self.alarmes_falsos / desconhecidos


# ----------------------------------------------------------------------
# Configuração (RF02 e restrição 7: mudar parâmetros sem mexer no código)
# ----------------------------------------------------------------------

def carregar_config(caminho_config, taxa=None):
    with open(caminho_config, encoding="utf-8") as arquivo:
        config = json.load(arquivo)
    if taxa is not None:
        config["taxa_alarmes_falsos"] = taxa
    # os caminhos do config.json são relativos à pasta sentinela/
    for chave in ("historico", "consultas", "banco", "saida"):
        config[chave] = os.path.join(RAIZ, config[chave])
    return config


# ----------------------------------------------------------------------
# As duas fases do fluxo
# ----------------------------------------------------------------------

def ler_ids(caminho):
    """Lê um identificador por linha, sem carregar o arquivo inteiro na memória."""
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            identificador = linha.strip()
            if identificador:
                yield identificador


def descrever_arquivo(caminho):
    """Caminho, tamanho e data de modificação: se o histórico mudar, a descrição muda."""
    info = os.stat(caminho)
    return f"{os.path.abspath(caminho)} | {info.st_size} bytes | {info.st_mtime_ns}"


def preparar(config):
    """
    FASE 1: guarda os suspeitos nas duas travas.
    Devolve o filtro, o banco e o tempo que o filtro levou para processar o histórico.
    """
    # banco: não depende da taxa, então é reaproveitado entre execuções;
    # só é (re)montado se ainda não existe, se o histórico mudou ou se a montagem foi interrompida
    banco = Repositorio(config["banco"])
    origem = descrever_arquivo(config["historico"])
    if banco.origem() != origem:
        banco.montar(ler_ids(config["historico"]), origem)

    # filtro: calcula o tamanho do painel e acende os bits de cada suspeito
    inicio = time.perf_counter()
    m, k = dimensionar(config["quantidade_esperada"], config["taxa_alarmes_falsos"])
    filtro = BloomFilter(m, k)
    for identificador in ler_ids(config["historico"]):
        filtro.inserir(identificador)
    tempo_historico = time.perf_counter() - inicio

    return filtro, banco, tempo_historico


def classificar(identificador, filtro, banco, monitor):
    """FASE 2: classifica UM pedido. Devolve (classificação, verificação definitiva)."""
    monitor.consultas += 1

    if not filtro.consultar(identificador):
        monitor.dispensadas += 1
        return "DEFINITIVAMENTE_DESCONHECIDO", "DISPENSADA"

    monitor.verificacoes += 1
    if banco.existe(identificador):
        monitor.encontrados += 1
        return "POSSIVELMENTE_CONHECIDO", "ENCONTRADO"

    monitor.alarmes_falsos += 1
    return "POSSIVELMENTE_CONHECIDO", "NÃO_ENCONTRADO"


def formatar_resultado(identificador, classificacao, verificacao):
    """O formato de saída do enunciado (seção 6)."""
    return (f"{identificador}\n"
            f"Classificação: {classificacao}\n"
            f"Verificação definitiva: {verificacao}\n")


def executar(config):
    """Roda as duas fases para o consultas.txt inteiro e devolve as métricas."""
    os.makedirs(config["saida"], exist_ok=True)
    filtro, banco, tempo_historico = preparar(config)

    monitor = Monitor()
    inicio = time.perf_counter()
    with open(os.path.join(config["saida"], "resultados.txt"), "w", encoding="utf-8") as saida:
        for identificador in ler_ids(config["consultas"]):
            classificacao, verificacao = classificar(identificador, filtro, banco, monitor)
            saida.write(formatar_resultado(identificador, classificacao, verificacao) + "\n")
    tempo_consultas = time.perf_counter() - inicio
    banco.fechar()

    return {
        "taxa_desejada": config["taxa_alarmes_falsos"],
        "m": filtro.m,
        "k": filtro.k,
        "memoria_bytes": filtro.memoria_bytes(),
        "tempo_historico": tempo_historico,
        "tempo_consultas": tempo_consultas,
        "consultas": monitor.consultas,
        "dispensadas": monitor.dispensadas,
        "verificacoes": monitor.verificacoes,
        "encontrados": monitor.encontrados,
        "alarmes_falsos": monitor.alarmes_falsos,
        "taxa_observada": monitor.taxa_alarmes_falsos(),
    }


# ----------------------------------------------------------------------
# Relatório de execução (RF08), com números no formato brasileiro
# ----------------------------------------------------------------------

def numero(valor):
    """2000000 -> '2.000.000'"""
    return f"{valor:,}".replace(",", ".")


def decimal(valor, casas=2):
    """5.4567 -> '5,46'"""
    return f"{valor:.{casas}f}".replace(".", ",")


def porcento(taxa):
    """0.01012 -> '1,012%'"""
    return decimal(taxa * 100, 3) + "%"


def montar_relatorio(config, r):
    return "\n".join([
        "=== OPERAÇÃO SENTINELA: RELATÓRIO DE EXECUÇÃO ===",
        "",
        "Configuração",
        f"  Registros esperados (n):            {numero(config['quantidade_esperada'])}",
        f"  Taxa desejada de alarmes falsos:    {porcento(r['taxa_desejada'])}",
        f"  Tamanho do filtro (m):              {numero(r['m'])} bits",
        f"  Funções de hash por ID (k):         {r['k']}",
        "",
        "Desempenho",
        f"  Memória do filtro:                  {decimal(r['memoria_bytes'] / 1024 / 1024)} MB",
        f"  Tempo para processar o histórico:   {decimal(r['tempo_historico'])} s",
        f"  Tempo para executar as consultas:   {decimal(r['tempo_consultas'])} s",
        "",
        "Qualidade das classificações",
        f"  Consultas processadas:              {numero(r['consultas'])}",
        f"  Dispensadas da verificação:         {numero(r['dispensadas'])}",
        f"  Verificações definitivas:           {numero(r['verificacoes'])}",
        f"    ENCONTRADO:                       {numero(r['encontrados'])}",
        f"    NÃO_ENCONTRADO (alarme falso):    {numero(r['alarmes_falsos'])}",
        f"  Taxa observada de alarmes falsos:   {porcento(r['taxa_observada'])}",
    ])


# ----------------------------------------------------------------------
# Início do programa
# ----------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Operação Sentinela")
    parser.add_argument("--config", default=os.path.join(RAIZ, "config.json"))
    parser.add_argument("--taxa", type=float, help="taxa desejada de alarmes falsos (ex.: 0.01)")
    parser.add_argument("--consultar", nargs="+", metavar="ID", help="consulta individual de um ou mais IDs")
    args = parser.parse_args()

    config = carregar_config(args.config, args.taxa)

    # consulta individual (RF04)
    if args.consultar:
        filtro, banco, _ = preparar(config)
        monitor = Monitor()
        for identificador in args.consultar:
            classificacao, verificacao = classificar(identificador, filtro, banco, monitor)
            print(formatar_resultado(identificador, classificacao, verificacao))
        banco.fechar()
        return

    # consulta em lote (RF04) + relatório de execução (RF08)
    resultados = executar(config)
    relatorio = montar_relatorio(config, resultados)
    print(relatorio)
    with open(os.path.join(config["saida"], "relatorio_execucao.txt"), "w", encoding="utf-8") as arquivo:
        arquivo.write(relatorio + "\n")


if __name__ == "__main__":
    main()
