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
LIMITE = 16 ** 8   # 8 dígitos hexadecimais -> 4.294.967.296 IDs possíveis


def formatar(numero):
    # 2400885036 -> "USR-8F1A92AC"
    return f"USR-{numero:08X}"


def main():
    parser = argparse.ArgumentParser(description="Gera historico.txt e consultas.txt")
    parser.add_argument("--historico", type=int, default=2_000_000, help="quantidade de IDs no histórico")
    parser.add_argument("--consultas", type=int, default=500_000, help="quantidade de consultas")
    parser.add_argument("--conhecidos", type=float, default=0.5,
                        help="fração das consultas que estão no histórico (0.5 = metade)")
    parser.add_argument("--seed", type=int, default=42, help="semente do sorteio (mesma semente = mesmos dados)")
    parser.add_argument("--saida", default=os.path.join(RAIZ, "dados"),
                        help="pasta onde os arquivos serão gravados")
    args = parser.parse_args()

    random.seed(args.seed)
    os.makedirs(args.saida, exist_ok=True)

    qtd_conhecidos = int(args.consultas * args.conhecidos)
    qtd_desconhecidos = args.consultas - qtd_conhecidos

    # sorteia números SEM repetir: os primeiros vão para o histórico,
    # os últimos são IDs novos (garantidamente fora do histórico)
    numeros = random.sample(range(LIMITE), args.historico + qtd_desconhecidos)
    historico = numeros[:args.historico]
    novos = numeros[args.historico:]

    caminho_hist = os.path.join(args.saida, "historico.txt")
    with open(caminho_hist, "w", encoding="utf-8") as f:
        for numero in historico:
            f.write(formatar(numero) + "\n")

    # consultas: uma parte sorteada do histórico + os novos, tudo embaralhado
    consultas = random.sample(historico, qtd_conhecidos) + novos
    random.shuffle(consultas)

    caminho_cons = os.path.join(args.saida, "consultas.txt")
    with open(caminho_cons, "w", encoding="utf-8") as f:
        for numero in consultas:
            f.write(formatar(numero) + "\n")

    print(f"{caminho_hist}: {len(historico):,} identificadores".replace(",", "."))
    print(f"{caminho_cons}: {len(consultas):,} consultas "
          f"({qtd_conhecidos:,} conhecidas + {qtd_desconhecidos:,} desconhecidas)".replace(",", "."))


if __name__ == "__main__":
    main()
