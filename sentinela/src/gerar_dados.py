"""
Gera os arquivos de teste da Operação Sentinela.

    historico.txt  -> identificadores únicos (a "lista negra")
    consultas.txt  -> identificadores para consultar: uma parte vem do histórico
                      (conhecidos) e o resto é novo (desconhecidos), embaralhados

Uso (dentro da pasta sentinela):
    python src/gerar_dados.py                                   (2.000.000 e 500.000)
    python src/gerar_dados.py --historico 1000 --consultas 200  (teste pequeno)
"""
import argparse
import os
import random

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # a pasta sentinela/
LIMITE = 16 ** 8   # 8 dígitos hexadecimais -> 4.294.967.296 identificadores possíveis


def formatar(numero):
    """2400885036 -> 'USR-8F1A92AC'"""
    return f"USR-{numero:08X}"


def numero_br(valor):
    """2000000 -> '2.000.000'"""
    return f"{valor:,}".replace(",", ".")


def main():
    parser = argparse.ArgumentParser(description="Gera historico.txt e consultas.txt")
    parser.add_argument("--historico", type=int, default=2_000_000,
                        help="quantidade de identificadores no histórico")
    parser.add_argument("--consultas", type=int, default=500_000,
                        help="quantidade de consultas")
    parser.add_argument("--conhecidos", type=float, default=0.5,
                        help="fração das consultas que estão no histórico (0.5 = metade)")
    parser.add_argument("--semente", type=int, default=42,
                        help="semente do sorteio (mesma semente = mesmos dados)")
    parser.add_argument("--saida", default=os.path.join(RAIZ, "dados"),
                        help="pasta onde os arquivos serão gravados")
    args = parser.parse_args()

    random.seed(args.semente)
    os.makedirs(args.saida, exist_ok=True)

    quantidade_conhecidos = int(args.consultas * args.conhecidos)
    quantidade_desconhecidos = args.consultas - quantidade_conhecidos

    # sorteia números SEM repetir: os primeiros vão para o histórico,
    # os últimos são identificadores novos (garantidamente fora do histórico)
    numeros = random.sample(range(LIMITE), args.historico + quantidade_desconhecidos)
    historico = numeros[:args.historico]
    novos = numeros[args.historico:]

    caminho_historico = os.path.join(args.saida, "historico.txt")
    with open(caminho_historico, "w", encoding="utf-8") as arquivo:
        for numero in historico:
            arquivo.write(formatar(numero) + "\n")

    # consultas: uma parte sorteada do histórico + os novos, tudo embaralhado
    consultas = random.sample(historico, quantidade_conhecidos) + novos
    random.shuffle(consultas)

    caminho_consultas = os.path.join(args.saida, "consultas.txt")
    with open(caminho_consultas, "w", encoding="utf-8") as arquivo:
        for numero in consultas:
            arquivo.write(formatar(numero) + "\n")

    print(f"{caminho_historico}: {numero_br(len(historico))} identificadores")
    print(f"{caminho_consultas}: {numero_br(len(consultas))} consultas "
          f"({numero_br(quantidade_conhecidos)} conhecidas + {numero_br(quantidade_desconhecidos)} desconhecidas)")


if __name__ == "__main__":
    main()
