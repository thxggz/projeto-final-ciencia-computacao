"""
Bloom Filter: a 1ª trava da Operação Sentinela.

Um painel de m bits, todos em 0 no começo. Cada identificador inserido
liga k bits, escolhidos por uma função de hash.

Na consulta:
    algum dos k bits está em 0  ->  DEFINITIVAMENTE_DESCONHECIDO
                                    (com certeza nunca foi inserido)
    todos os k bits estão em 1  ->  POSSIVELMENTE_CONHECIDO
                                    (talvez tenha sido; pode ser alarme falso)
"""
import hashlib
import math


def dimensionar(n, taxa):
    """
    Calcula o tamanho do painel a partir do que o usuário informa (RF02):
        n    = quantidade esperada de identificadores
        taxa = taxa máxima desejada de alarmes falsos (ex.: 0.01 = 1%)

    Retorna (m, k):
        m = quantidade de bits do painel:   m = -n * ln(taxa) / (ln 2)^2
        k = quantos bits cada ID liga:      k = (m / n) * ln 2
    """
    m = math.ceil(-n * math.log(taxa) / (math.log(2) ** 2))
    k = max(1, round(m / n * math.log(2)))
    return m, k


class BloomFilter:

    def __init__(self, m, k):
        self.m = m                              # quantidade de bits do painel
        self.k = k                              # quantos bits cada identificador liga
        self.bits = bytearray((m + 7) // 8)     # 8 bits por byte, todos começam em 0

    # ------------------------------------------------------------------
    # Operações usadas pelo resto do projeto
    # ------------------------------------------------------------------

    def inserir(self, identificador):
        """Liga os k bits do identificador."""
        for posicao in self._posicoes(identificador):
            self._ligar_bit(posicao)

    def consultar(self, identificador):
        """
        True  -> POSSIVELMENTE_CONHECIDO      (todos os k bits ligados)
        False -> DEFINITIVAMENTE_DESCONHECIDO (algum bit desligado)
        """
        for posicao in self._posicoes(identificador):
            if not self._bit_ligado(posicao):
                return False        # basta um bit desligado para ter certeza
        return True

    def memoria_bytes(self):
        """Memória ocupada pelo painel de bits, em bytes."""
        return len(self.bits)

    # ------------------------------------------------------------------
    # Detalhes internos
    # ------------------------------------------------------------------

    def _posicoes(self, identificador):
        """As k posições (bits) do identificador, sempre as mesmas para o mesmo ID."""
        # função de hash: transforma o ID numa "impressão digital" de 16 bytes
        digital = hashlib.blake2b(identificador.encode("utf-8"), digest_size=16).digest()

        # divide a impressão digital em dois números (h1 e h2)
        h1 = int.from_bytes(digital[:8], "big")
        h2 = int.from_bytes(digital[8:], "big") | 1     # "| 1" garante que h2 nunca é zero

        # duplo hashing: posição i = (h1 + i*h2) mod m, para i = 0 .. k-1
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def _ligar_bit(self, i):
        """Liga o bit i: byte i // 8, posição i % 8 dentro do byte."""
        self.bits[i // 8] |= 1 << (i % 8)

    def _bit_ligado(self, i):
        """Diz se o bit i está ligado."""
        return (self.bits[i // 8] & (1 << (i % 8))) != 0
