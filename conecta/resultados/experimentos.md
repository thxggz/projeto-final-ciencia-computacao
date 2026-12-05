# Operação Conecta Brasil: experimentos

## Cenários do enunciado

| Cenário | Municípios | Conexões | Tempo total | Memória (pico) | Selecionadas | Custo final | Descartadas | Situação |
|---|---|---|---|---|---|---|---|---|
| A: pequena rede | 100 | 500 | 0,016 s | 0,1 MB | 99 | 12.752 | 401 | conectada |
| B: rede regional | 5.000 | 25.000 | 0,098 s | 5,8 MB | 4.999 | 600.011 | 20.001 | conectada |
| C: rede nacional | 50.000 | 250.000 | 0,480 s | 58,7 MB | 49.999 | 6.028.367 | 200.001 | conectada |
| Rede desconectada | 1.000 | 5.000 | 0,026 s | 1,0 MB | 998 | 120.046 | 4.002 | INVIÁVEL (2 grupos) |

## Efeito das otimizações do Union-Find (pior caso, 10.000 municípios)

| Versão | Tempo |
|---|---|
| Sem otimizações | 1,164 s |
| Com compressão de caminho + união por rank | 0,004 s |

A versão otimizada foi cerca de 326 vezes mais rápida.
