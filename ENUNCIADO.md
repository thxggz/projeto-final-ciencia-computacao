# Projeto Final — Algoritmos e Estruturas de Dados (Projeto de Bloco: Ciência da Computação)

Entrega: 07/12/2026 · repositório Git + instruções + scripts de geração de dados + relatório técnico em PDF, zipado como `nome_sobrenome_PB.ZIP` (2 tentativas).

---

## Questão 1 — Operação Sentinela: O Sistema de Vigilância Digital

### 1. Contextualização
A Sentinela Cybersecurity é uma empresa especializada em segurança da informação, responsável por monitorar milhões de requisições realizadas diariamente contra os sistemas de seus clientes, incluindo instituições financeiras, plataformas de comércio eletrônico e serviços governamentais.

Nos últimos meses, a empresa identificou um crescimento expressivo nas tentativas de acesso utilizando credenciais e identificadores associados a incidentes de segurança anteriores.

Para combater esse problema, a Sentinela mantém um repositório centralizado contendo milhões de identificadores previamente associados a atividades suspeitas, como tentativas de invasão, acessos não autorizados e utilização de credenciais comprometidas.

Sempre que uma nova requisição chega à infraestrutura da empresa, o sistema precisa determinar se o identificador associado à requisição já foi registrado nesse repositório.

O procedimento atual realiza uma consulta diretamente à base principal de registros. Embora funcional, essa abordagem começou a apresentar problemas à medida que o volume de dados e requisições aumentou.

Em determinados períodos, a plataforma precisa processar centenas de milhares de consultas em poucos minutos. Entretanto, a maior parte dos identificadores consultados nunca esteve associada a qualquer incidente de segurança.

Isso significa que a infraestrutura realiza um número extremamente elevado de consultas apenas para descobrir que determinado identificador não existe no repositório.

A equipe de engenharia concluiu que seria necessário introduzir uma nova camada de verificação, posicionada antes da base principal, capaz de reduzir significativamente a quantidade de consultas realizadas.

Essa camada deverá funcionar como um mecanismo preliminar de classificação, utilizando uma representação compacta dos identificadores conhecidos.

Entretanto, existe uma restrição fundamental estabelecida pela equipe de segurança:

**O sistema poderá ocasionalmente considerar suspeito um identificador que nunca foi registrado, mas jamais poderá descartar como desconhecido um identificador que efetivamente esteja presente no conjunto de registros históricos.**

A empresa considera aceitável que determinadas requisições sejam encaminhadas desnecessariamente para uma segunda verificação, desde que nenhum identificador previamente registrado deixe de ser analisado.

### 2. O problema
Você foi contratado para desenvolver o componente responsável por essa nova camada de verificação.

A solução deverá receber inicialmente um conjunto contendo milhões de identificadores históricos e construir uma representação compacta capaz de auxiliar na identificação de registros potencialmente conhecidos.

Posteriormente, o componente será submetido a um grande volume de consultas, recebendo identificadores que poderão ou não estar presentes no conjunto original.

Para cada consulta, o sistema deverá produzir uma das seguintes classificações:

- **DEFINITIVAMENTE_DESCONHECIDO:** o identificador não pertence ao conjunto histórico e, portanto, não precisa ser encaminhado para uma consulta adicional.
- **POSSIVELMENTE_CONHECIDO:** o identificador poderá estar presente no conjunto histórico e deverá ser encaminhado para uma verificação definitiva.

A classificação preliminar não precisa confirmar a presença de um identificador. Sua responsabilidade principal será identificar, com segurança, aqueles que podem ser descartados.

A empresa espera que esse mecanismo reduza substancialmente a quantidade de consultas realizadas contra a base principal, sem comprometer a identificação dos registros históricos.

### 3. Requisitos funcionais
- **RF01 — Carregamento dos registros históricos:** o programa deverá receber um arquivo contendo identificadores únicos, representados por cadeias de caracteres, e processá-los para construir sua estrutura de verificação.
- **RF02 — Configuração inicial:** antes do processamento, o sistema deverá permitir a definição da quantidade esperada de registros e de uma taxa máxima desejada de alarmes falsos.
- **RF03 — Representação compacta:** a estrutura utilizada na verificação preliminar deverá consumir significativamente menos memória do que seria necessário para armazenar integralmente todos os identificadores históricos.
- **RF04 — Consulta de identificadores:** o sistema deverá permitir a consulta individual ou em lote, retornando uma das classificações estabelecidas na seção anterior.
- **RF05 — Verificação definitiva:** identificadores classificados como POSSIVELMENTE_CONHECIDO deverão ser encaminhados para uma segunda etapa de consulta, utilizando o repositório histórico como fonte definitiva.
- **RF06 — Garantia de classificação:** considerando que todos os registros tenham sido corretamente processados e que não ocorram remoções, nenhum identificador presente no conjunto histórico poderá receber a classificação DEFINITIVAMENTE_DESCONHECIDO.
- **RF07 — Monitoramento:** o programa deverá registrar informações sobre a quantidade de consultas processadas, verificações definitivas realizadas e ocorrências de alarmes falsos.
- **RF08 — Relatório de execução:** ao final do processamento, o sistema deverá gerar um relatório contendo métricas de desempenho, utilização de memória e qualidade das classificações.

### 4. Restrições técnicas
1. O projeto deverá ser desenvolvido em Python 3.
2. Não será permitido utilizar bibliotecas que implementem diretamente a estrutura responsável pela classificação preliminar.
3. A estrutura principal deverá ser implementada pelo próprio aluno.
4. Não será permitido manter todos os identificadores históricos em um set, dict ou estrutura equivalente em memória para realizar a classificação preliminar.
5. A verificação definitiva poderá utilizar SQLite, mantendo os registros históricos em uma tabela indexada.
6. Bibliotecas auxiliares para leitura de arquivos, operações matemáticas, funções de hash, persistência e medição de desempenho poderão ser utilizadas.
7. A solução deverá permitir alterar seus parâmetros de configuração sem modificar o código-fonte.
8. O programa deverá ser capaz de processar arquivos de entrada de grandes dimensões sem exigir seu carregamento integral em memória.

### 5. Dados de entrada
**Arquivo 1 — historico.txt:** contém 2.000.000 de identificadores únicos associados a incidentes de segurança registrados anteriormente.
```
USR-8F31A92C
USR-1B7D440E
USR-92AC110F
USR-65E8D200
USR-0F49B83A
```
**Arquivo 2 — consultas.txt:** contém 500.000 identificadores que deverão ser submetidos ao mecanismo de verificação. Parte desses identificadores estará presente no arquivo histórico, enquanto os demais serão desconhecidos.
```
USR-92AC110F
USR-00000001
USR-8F31A92C
USR-FFFFFFFF
USR-12345678
```
Os exemplos apresentados são apenas ilustrativos. A avaliação deverá utilizar conjuntos de dados maiores, gerados especificamente para os testes.

### 6. Saída esperada
Para cada identificador consultado, o programa deverá produzir sua classificação preliminar e, quando necessário, o resultado da verificação definitiva.
```
USR-92AC110F
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: ENCONTRADO

USR-00000001
Classificação: DEFINITIVAMENTE_DESCONHECIDO
Verificação definitiva: DISPENSADA

USR-8F31A92C
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: ENCONTRADO

USR-FFFFFFFF
Classificação: POSSIVELMENTE_CONHECIDO
Verificação definitiva: NÃO_ENCONTRADO
```
O último caso exemplifica uma situação em que o componente preliminar encaminha um identificador desconhecido para uma verificação definitiva desnecessária. Esse comportamento é permitido, desde que sua frequência seja controlada. As classificações de identificadores desconhecidos poderão variar de acordo com a configuração e os dados utilizados.

### 7. Avaliação experimental
No mínimo, três taxas desejadas de alarmes falsos:

| Configuração | Taxa desejada de alarmes falsos |
|---|---|
| A | 5% |
| B | 1% |
| C | 0,1% |

Para cada configuração: memória ocupada pela estrutura de verificação preliminar; tempo para processar os registros históricos; tempo para executar as 500.000 consultas; quantidade de consultas dispensadas da verificação definitiva; quantidade de verificações definitivas realizadas; quantidade de alarmes falsos; taxa observada de alarmes falsos.

A taxa observada = (identificadores realmente desconhecidos classificados incorretamente como potencialmente conhecidos) ÷ (total de consultas com identificadores realmente desconhecidos). Resultados em tabela comparativa + análise das diferenças.

### 8. Relatório técnico
a) **Estratégia adotada:** estrutura de dados utilizada e como funcionam inserção e consulta.
b) **Dimensionamento:** como os parâmetros de configuração influenciam a memória e o comportamento das classificações.
c) **Análise de complexidade:** complexidade temporal de inserção e consulta, e complexidade espacial.
d) **Resultados experimentais:** as três configurações exigidas.
e) **Discussão técnica:** vantagens, limitações e situações em que a solução seria adequada para um sistema real de segurança digital.

### 9. Entregáveis
Repositório Git com código-fonte completo, instruções para execução, arquivos ou scripts para geração dos dados de teste e relatório técnico em PDF. Executável a partir das instruções, sem alterações manuais no código-fonte.

**Importante:** não serão consideradas suficientes soluções que apenas reproduzam as saídas esperadas dos exemplos. A implementação deverá funcionar para arquivos e identificadores inéditos.

---

## Questão 2 — Operação Conecta Brasil: A Expansão da Rede Nacional

### 1. Contextualização
A Conecta Brasil é uma empresa de infraestrutura de telecomunicações responsável pela implantação de redes de comunicação em regiões que ainda apresentam dificuldades de acesso à internet de alta velocidade.

Recentemente, a empresa venceu uma licitação para desenvolver uma infraestrutura de comunicação capaz de interligar dezenas de municípios de uma região do interior do país.

O projeto contempla a instalação de uma rede de fibra óptica entre cidades que atualmente dependem de conexões lentas, instáveis ou excessivamente caras.

Para viabilizar a operação, a equipe de engenharia realizou um levantamento das possibilidades de instalação de cabos entre os municípios.

Cada conexão possível apresenta um custo específico, determinado por fatores como distância, características do terreno, necessidade de licenciamento ambiental, disponibilidade de postes e dificuldade de instalação.

Entretanto, a empresa não precisa construir todas as conexões identificadas.

O objetivo é garantir que **qualquer município participante da rede consiga se comunicar com todos os demais, mesmo que a comunicação precise passar por municípios intermediários**.

Como os recursos financeiros são limitados, a diretoria determinou que a infraestrutura deverá ser construída utilizando o menor investimento total possível.

A princípio, o problema parecia simples: selecionar as conexões mais baratas disponíveis.

Entretanto, durante as primeiras simulações, os engenheiros identificaram que determinadas combinações de conexões baratas acabavam formando circuitos redundantes, consumindo recursos sem contribuir para conectar novos municípios.

Em outros casos, a escolha inadequada das conexões resultava na formação de grupos isolados de cidades, impossibilitando a comunicação entre determinadas regiões.

Diante dessas dificuldades, a empresa decidiu desenvolver um software capaz de analisar todas as conexões disponíveis e determinar quais devem ser efetivamente construídas.

O sistema também deverá ser capaz de identificar situações nas quais a conectividade completa não pode ser alcançada, independentemente do orçamento disponível.

### 2. O problema
A empresa fornecerá um conjunto de municípios e uma lista de possíveis conexões de fibra óptica entre eles. Cada conexão será representada por dois municípios e pelo custo necessário para sua implantação. As conexões são bidirecionais.

O sistema deverá selecionar um subconjunto das conexões disponíveis que permita estabelecer comunicação entre todos os municípios, direta ou indiretamente, com o menor custo total possível. Condições:

- Todos os municípios deverão permanecer conectados à infraestrutura.
- Nenhuma conexão poderá ser utilizada parcialmente.
- O custo total deverá ser o menor possível entre todas as soluções viáveis.
- Conexões redundantes que não contribuam para a conectividade não deverão ser construídas.
- O sistema deverá identificar quando não existir uma solução capaz de conectar todos os municípios.

Além disso, o software deverá informar, a cada conexão selecionada, quais grupos de municípios anteriormente separados passaram a fazer parte da mesma infraestrutura (acompanhamento usado por uma ferramenta de visualização e auditoria).

### 3. Requisitos funcionais
- **RF01 — Carregamento dos municípios:** arquivo com a quantidade de municípios; cada município é um inteiro único.
- **RF02 — Carregamento das conexões:** lista de conexões possíveis com origem, destino e custo.
- **RF03 — Seleção das conexões:** determinar quais conexões construir para comunicação entre todos, com menor custo total.
- **RF04 — Prevenção de redundâncias:** não selecionar conexões que criem circuitos fechados desnecessários.
- **RF05 — Controle de agrupamentos:** manter informações sobre quais municípios já se comunicam, considerando as conexões selecionadas até o momento.
- **RF06 — Consolidação de redes:** ao unir dois grupos isolados, atualizar a representação dos grupos — de maneira eficiente, inclusive com milhares de municípios.
- **RF07 — Registro das decisões:** histórico com cada conexão selecionada, seu custo e a quantidade de grupos independentes após sua inclusão.
- **RF08 — Identificação de inviabilidade:** se não for possível interligar todos, informar que o projeto é inviável e identificar os grupos que permaneceriam isolados.
- **RF09 — Relatório financeiro:** custo total, quantidade de conexões selecionadas e economia em relação a construir todas as conexões, quando viável.
- **RF10 — Consultas de conectividade:** consultar se dois municípios estão conectados, considerando apenas as conexões selecionadas.

### 4. Restrições técnicas
1. Python 3.
2. Proibido usar bibliotecas que implementem diretamente o processo de seleção das conexões.
3. O aluno deverá implementar sua própria estrutura para controlar os grupos de municípios conectados.
4. Essa estrutura deverá oferecer operações independentes para identificar o grupo de um município e para consolidar dois grupos distintos.
5. A implementação deverá utilizar estratégias de otimização que evitem estruturas internas excessivamente profundas, mesmo após milhares de operações.
6. Proibido usar bibliotecas prontas de grafos (ex.: NetworkX).
7. Suportar municípios com várias conexões alternativas com custos diferentes.
8. Tratar conexões duplicadas e conexões entre um município e ele próprio.
9. Todos os custos serão inteiros positivos.
10. Eficiente para dezenas de milhares de municípios e centenas de milhares de conexões.

### 5. Dados de entrada — `rede.txt`
Primeira linha: `N M` (N municípios, M conexões). Próximas M linhas: `A B C` (municípios A e B, custo C). Municípios de 1 até N.
```
7 11
1 2 8
1 3 5
2 3 9
2 4 11
3 4 7
3 5 12
4 5 6
4 6 10
5 6 4
5 7 13
6 7 3
```

### 6. Saída esperada
```
=== CONECTA BRASIL ===

Municípios analisados: 7
Conexões disponíveis: 11

Conexões selecionadas:

6 - 7 | Custo: 3
5 - 6 | Custo: 4
1 - 3 | Custo: 5
4 - 5 | Custo: 6
3 - 4 | Custo: 7
1 - 2 | Custo: 8

----------------------------

Total de conexões: 6
Custo total: 33

Custo de todas as conexões: 88
Economia obtida: 55
Economia percentual: 62,50%

Situação: REDE COMPLETAMENTE CONECTADA
```
Segundo arquivo, `historico.txt`:
```
Conexão: 6 - 7
Custo: 3
Grupos independentes restantes: 6

Conexão: 5 - 6
Custo: 4
Grupos independentes restantes: 5

Conexão: 1 - 3
Custo: 5
Grupos independentes restantes: 4

Conexão: 4 - 5
Custo: 6
Grupos independentes restantes: 3

Conexão: 3 - 4
Custo: 7
Grupos independentes restantes: 2

Conexão: 1 - 2
Custo: 8
Grupos independentes restantes: 1
```

### 7. Avaliação experimental
| Cenário | Municípios | Conexões disponíveis |
|---|---|---|
| A — Pequena rede | 100 | 500 |
| B — Rede regional | 5.000 | 25.000 |
| C — Rede nacional | 50.000 | 250.000 |

Dados gerados automaticamente pelo aluno. Para cada cenário: tempo total, memória consumida, conexões selecionadas, custo final e conexões descartadas. Testar também uma rede propositalmente desconectada.

### 8. Relatório técnico
a) Modelagem do problema · b) Estratégia de seleção (por que dá o menor custo) · c) Gerenciamento da conectividade (estrutura dos grupos, identificação e consolidação) · d) Otimizações implementadas e seus efeitos · e) Análise de complexidade (tempo e espaço, em função de municípios e conexões) · f) Resultados experimentais e escalabilidade · g) Limitações (quando o menor custo não é o único critério).

### 9. Entregáveis
Repositório Git com código-fonte, instruções de execução, scripts de geração dos dados e relatório em PDF, mais **pelo menos um conjunto de testes automatizados** para redes pequenas, redes desconectadas e redes com conexões de mesmo custo.

**Importante:** não serão aceitas soluções que apenas reproduzam os resultados dos exemplos. Deve funcionar para dados inéditos.
