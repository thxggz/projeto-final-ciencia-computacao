# Projeto Final: Algoritmos e Estruturas de Dados

**Infnet · Projeto de Bloco: Ciência da Computação** · Henrique Goldstein Maluhy Mendes Amaral

Duas questões independentes, cada uma na sua pasta:

| Questão | Pasta | Problema | Solução |
|---|---|---|---|
| 1. Operação Sentinela | [`sentinela/`](sentinela) | dizer se um identificador está num histórico de 2 milhões de suspeitos sem sobrecarregar o banco | **Bloom Filter** próprio na frente de um banco **SQLite** indexado |
| 2. Operação Conecta Brasil | [`conecta/`](conecta) | ligar todos os municípios com fibra óptica pelo menor custo total | **Kruskal** com **Union-Find** próprio (compressão de caminho + união por rank) |

O enunciado completo está em [`ENUNCIADO.md`](ENUNCIADO.md) e os relatórios técnicos em [`relatorio/`](relatorio).

---

## Requisitos

- **Python 3.8 ou mais novo**
- **Nenhuma biblioteca externa**: só a biblioteca padrão do Python (`hashlib`, `sqlite3`, `argparse`, `unittest`...). Não é preciso instalar nada.

Todos os comandos abaixo são executados **de dentro da pasta da questão** (`sentinela/` ou `conecta/`).

---

## Organização

```
projeto-final-ciencia-computacao/
├── README.md
├── ENUNCIADO.md
├── relatorio/                 relatórios técnicos (PDF)
├── sentinela/                 Questão 1
│   ├── config.json            parâmetros (quantidade esperada e taxa de alarmes falsos)
│   ├── src/                   código
│   ├── tests/                 testes automatizados
│   ├── dados/                 criado pelo gerar_dados.py (fora do Git)
│   └── resultados/            relatório de execução e tabela dos experimentos
└── conecta/                   Questão 2
    ├── src/                   código
    ├── tests/                 testes automatizados
    ├── exemplos/              rede do enunciado e uma rede desconectada pequena
    ├── dados/                 criado pelo gerar_redes.py (fora do Git)
    └── resultados/            saída, histórico e tabela dos experimentos
```

Os arquivos de dados grandes não ficam no repositório: os scripts de geração recriam sempre os mesmos dados (semente fixa 42).

---

## Questão 1: Operação Sentinela

```
cd sentinela
```

| Passo | Comando | O que faz |
|---|---|---|
| 1. Gerar os dados | `python src/gerar_dados.py` | cria `dados/historico.txt` (2.000.000 de identificadores) e `dados/consultas.txt` (500.000, metade conhecidos) |
| 2. Rodar | `python src/sentinela.py` | classifica todas as consultas; grava `resultados/resultados.txt` e `resultados/relatorio_execucao.txt` |
| Outra taxa | `python src/sentinela.py --taxa 0.05` | muda a taxa de alarmes falsos sem alterar o código (o padrão fica no `config.json`) |
| Consulta individual | `python src/sentinela.py --consultar USR-8F31A92C` | classifica um ou mais identificadores |
| 3. Experimentos | `python src/experimentos.py` | roda as configurações A (5%), B (1%) e C (0,1%) e grava `resultados/experimentos.md` |
| Testes | `python -m unittest -v` | 18 testes |

Na primeira execução o banco SQLite (`dados/historico.db`) é montado, o que leva cerca de 1 minuto; nas seguintes ele é reaproveitado. Se o `historico.txt` mudar (ou a montagem for interrompida), o banco é montado de novo automaticamente.

**Como funciona:** cada identificador do histórico liga k bits de um vetor de m bits (Bloom Filter) e é guardado no SQLite. Na consulta, se algum dos k bits está desligado, o identificador é `DEFINITIVAMENTE_DESCONHECIDO` e o banco nem é consultado; se todos estão ligados, é `POSSIVELMENTE_CONHECIDO` e o SQLite dá a verificação definitiva (`ENCONTRADO` ou `NÃO_ENCONTRADO`, que é um alarme falso). Nenhum identificador do histórico pode ser classificado como desconhecido, porque ele ligou os próprios bits.

| Arquivo | Papel |
|---|---|
| `src/gerar_dados.py` | gera os dados de teste |
| `src/bloom.py` | Bloom Filter (bits num `bytearray`, hash `blake2b` com duplo hashing) e o dimensionamento de m e k |
| `src/repositorio.py` | verificação definitiva: tabela SQLite com o identificador como chave primária (indexada); anota de qual arquivo foi montada |
| `src/sentinela.py` | programa principal: fase 1 (guardar), fase 2 (classificar), monitoramento e relatório |
| `src/experimentos.py` | as três configurações exigidas |

---

## Questão 2: Operação Conecta Brasil

```
cd conecta
```

| Passo | Comando | O que faz |
|---|---|---|
| Exemplo do enunciado | `python src/conecta.py exemplos/rede_enunciado.txt` | mostra a saída do enunciado (custo 33) e grava `resultados/saida.txt` e `resultados/historico.txt` |
| Rede desconectada | `python src/conecta.py exemplos/rede_desconectada.txt` | identifica o projeto como inviável e lista os grupos isolados |
| Consulta de conectividade | `python src/conecta.py exemplos/rede_enunciado.txt --conectados 1 7` | diz se dois municípios ficaram conectados |
| 1. Gerar as redes | `python src/gerar_redes.py` | cria em `dados/` as redes A (100), B (5.000), C (50.000) e uma rede desconectada (1.000) |
| Rodar uma rede gerada | `python src/conecta.py dados/rede_C.txt` | em redes grandes a tela mostra 20 conexões; `resultados/saida.txt` fica completo |
| 2. Experimentos | `python src/experimentos.py` | mede os cenários e o efeito das otimizações do Union-Find; grava `resultados/experimentos.md` |
| Testes | `python -m unittest -v` | 15 testes |

Formato da rede (`rede.txt`): a primeira linha tem `N M` (municípios e conexões) e as próximas M linhas têm `A B C` (dois municípios e o custo).

**Como funciona:** as conexões são ordenadas da mais barata para a mais cara (empate pelos números dos municípios). Para cada uma, o Union-Find diz se os dois municípios já estão no mesmo grupo: se não estão, a conexão é aceita e os grupos se juntam; se estão, ela formaria um ciclo e é descartada. Laços são ignorados e conexões duplicadas são resolvidas naturalmente (a mais barata vem primeiro). O processo para em N − 1 conexões; se sobrar mais de um grupo, o projeto é inviável.

| Arquivo | Papel |
|---|---|
| `src/union_find.py` | grupos de municípios: `find`, `union`, compressão de caminho e união por rank |
| `src/conecta.py` | programa principal: Kruskal, saída, histórico, inviabilidade e consulta |
| `src/gerar_redes.py` | gera as redes dos cenários e a rede desconectada |
| `src/experimentos.py` | cenários do enunciado e comparação com um Union-Find sem otimizações |

---

## Resultados

As tabelas completas estão em `sentinela/resultados/experimentos.md` e `conecta/resultados/experimentos.md`, e são discutidas nos relatórios em `relatorio/`.

- **Sentinela:** pedindo 5%, 1% e 0,1% de alarmes falsos, foram observados 5,05%, 1,01% e 0,10%, com filtros de 1,5 MB a 3,4 MB (o banco SQLite com os mesmos identificadores ocupa cerca de 83 MB). Os 250.000 identificadores conhecidos foram encontrados em todas as configurações.
- **Conecta Brasil:** o exemplo do enunciado reproduz exatamente a saída esperada (custo 33, economia de 62,50%); a rede de 50.000 municípios é resolvida em menos de 1 segundo; a rede desconectada é identificada como inviável; e as otimizações do Union-Find tornam o pior caso centenas de vezes mais rápido.
