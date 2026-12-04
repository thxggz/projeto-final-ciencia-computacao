"""
O exemplo pequeno usado nos testes (o mesmo da página visual das lâmpadas):
10 suspeitos e 6 pedidos. Num painel de 24 bits com k = 3:
    USR-07A0CA6E, USR-BC8960A9, USR-392456DE -> suspeitos de verdade (ENCONTRADO)
    USR-B2B9437A, USR-571AA876               -> descartados com certeza (DISPENSADA)
    USR-CE4A2BBD                             -> alarme falso (NÃO_ENCONTRADO)
"""

SUSPEITOS = [
    "USR-A3B1799D", "USR-46685257", "USR-392456DE", "USR-BC8960A9", "USR-6C031199",
    "USR-07A0CA6E", "USR-37F8A88B", "USR-8B8148F6", "USR-386ECBE0", "USR-96DA1DAC",
]

PEDIDOS = [
    "USR-07A0CA6E", "USR-BC8960A9", "USR-B2B9437A",
    "USR-CE4A2BBD", "USR-571AA876", "USR-392456DE",
]
