"""
Repositório histórico: a 2ª trava da Operação Sentinela (verificação definitiva).

Guarda os identificadores suspeitos numa tabela SQLite indexada e responde,
com 100% de certeza, se um identificador está no histórico.
"""
import sqlite3


class Repositorio:

    def __init__(self, caminho_banco):
        # abre (ou cria) o arquivo do banco
        self.conexao = sqlite3.connect(caminho_banco)

        # tabela com uma coluna; PRIMARY KEY faz o SQLite criar um índice
        # (como o índice de um livro: acha o ID sem ler a tabela inteira)
        self.conexao.execute(
            "CREATE TABLE IF NOT EXISTS historico (identificador TEXT PRIMARY KEY)"
        )

    def guardar_varios(self, identificadores):
        """Guarda um lote de identificadores de uma vez (muito mais rápido que um por um)."""
        self.conexao.executemany(
            "INSERT OR IGNORE INTO historico (identificador) VALUES (?)",
            [(identificador,) for identificador in identificadores],
        )
        self.conexao.commit()

    def existe(self, identificador):
        """Verificação definitiva: True = ENCONTRADO, False = NÃO_ENCONTRADO."""
        linha = self.conexao.execute(
            "SELECT 1 FROM historico WHERE identificador = ?", (identificador,)
        ).fetchone()
        return linha is not None

    def quantidade(self):
        """Quantos identificadores estão guardados."""
        return self.conexao.execute("SELECT COUNT(*) FROM historico").fetchone()[0]

    def fechar(self):
        self.conexao.close()
