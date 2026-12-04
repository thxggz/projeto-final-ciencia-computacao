# Operação Sentinela: experimentos

Histórico: 2.000.000 identificadores · consultas: 500.000

| Medida | Config. A | Config. B | Config. C |
|---|---|---|---|
| Taxa desejada de alarmes falsos | 5,000% | 1,000% | 0,100% |
| Tamanho do filtro (m, bits) | 12.470.449 | 19.170.117 | 28.755.176 |
| Funções de hash por ID (k) | 4 | 7 | 10 |
| Memória do filtro | 1,49 MB | 2,29 MB | 3,43 MB |
| Tempo para processar o histórico | 11,88 s | 28,51 s | 33,53 s |
| Tempo para executar as consultas | 82,60 s | 80,27 s | 112,03 s |
| Consultas dispensadas da verificação | 237.382 | 247.471 | 249.741 |
| Verificações definitivas realizadas | 262.618 | 252.529 | 250.259 |
| Alarmes falsos | 12.618 | 2.529 | 259 |
| Taxa observada de alarmes falsos | 5,047% | 1,012% | 0,104% |

Para comparação, os mesmos identificadores guardados por inteiro ocupam 26,7 MB em texto (historico.txt) e 82,7 MB no banco SQLite.
