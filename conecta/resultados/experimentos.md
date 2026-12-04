# Operação Conecta Brasil: experimentos

## Cenários do enunciado

| Cenário | Municípios | Conexões | Tempo total | Memória (pico) | Selecionadas | Custo final | Descartadas | Situação |
|---|---|---|---|---|---|---|---|---|
| A: pequena rede | 100 | 500 | 0,001 s | 0,1 MB | 99 | 12.752 | 401 | conectada |
| B: rede regional | 5.000 | 25.000 | 0,035 s | 5,8 MB | 4.999 | 600.011 | 20.001 | conectada |
| C: rede nacional | 50.000 | 250.000 | 0,573 s | 58,7 MB | 49.999 | 6.028.367 | 200.001 | conectada |
| Rede desconectada | 1.000 | 5.000 | 0,039 s | 1,0 MB | 998 | 120.046 | 4.002 | INVIÁVEL (2 grupos) |

## Efeito das otimizações do Union-Find (pior caso, 10.000 municípios)

| Versão | Tempo |
|---|---|
| Sem otimizações | 6,798 s |
| Com compressão de caminho + união por rank | 0,012 s |

A versão otimizada foi cerca de 560 vezes mais rápida.
