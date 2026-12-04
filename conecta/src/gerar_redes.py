"""
Gera as redes de teste da Operação Conecta Brasil (formato do enunciado: "N M" e depois "A B C").

Cria na pasta dados/:
    rede_A.txt                100 municípios,     500 conexões   (pequena rede)
    rede_B.txt              5.000 municípios,  25.000 conexões   (rede regional)
    rede_C.txt             50.000 municípios, 250.000 conexões   (rede nacional)
    rede_desconectada.txt   1.000 municípios,   5.000 conexões   (duas metades sem ligação)

Uso (dentro da pasta conecta):   python src/gerar_redes.py
"""
import os
import random

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # a pasta conecta/
CENARIOS = [
    ("rede_A.txt", 100, 500),
    ("rede_B.txt", 5_000, 25_000),
    ("rede_C.txt", 50_000, 250_000),
]
CUSTO_MAXIMO = 1_000


def gerar_conexoes(municipios, quantidade):
    """Cria 'quantidade' conexões entre os municípios da lista, com todos garantidamente ligados."""
    ordem = municipios[:]
    random.shuffle(ordem)
    pares = []

    # 1) a "espinha": cada município se liga a um que veio antes dele -> todos conectados
    for i in range(1, len(ordem)):
        pares.append((ordem[i], ordem[random.randrange(i)]))

    # 2) conexões extras aleatórias (podem repetir pares ou criar laços: o programa trata os dois)
    while len(pares) < quantidade:
        pares.append((random.choice(municipios), random.choice(municipios)))

    # custo inteiro positivo para cada conexão
    return [(a, b, random.randint(1, CUSTO_MAXIMO)) for a, b in pares]


def gravar(caminho, n, conexoes):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"{n} {len(conexoes)}\n")
        for a, b, custo in conexoes:
            arquivo.write(f"{a} {b} {custo}\n")
    print(f"{caminho}: {n} municípios, {len(conexoes)} conexões")


def main():
    random.seed(42)                     # mesma semente = mesmas redes (reprodutível)
    pasta = os.path.join(RAIZ, "dados")
    os.makedirs(pasta, exist_ok=True)

    # cenários A, B e C: redes ligadas
    for nome, n, m in CENARIOS:
        municipios = list(range(1, n + 1))
        gravar(os.path.join(pasta, nome), n, gerar_conexoes(municipios, m))

    # rede desconectada: duas metades, e nenhuma conexão entre elas
    n = 1_000
    metade_1 = list(range(1, 501))
    metade_2 = list(range(501, 1_001))
    conexoes = gerar_conexoes(metade_1, 2_500) + gerar_conexoes(metade_2, 2_500)
    random.shuffle(conexoes)
    gravar(os.path.join(pasta, "rede_desconectada.txt"), n, conexoes)


if __name__ == "__main__":
    main()
