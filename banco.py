"""Banco de pruebas: capas leídas según el ruido de una foto simulada.

    python banco.py

Simula desenfoque, perspectiva leve, luz irregular, ruido y JPEG. No sustituye
a una foto real: para eso, imprime un QRPLUS y usa `python -m qrplus decodificar`.
"""

import sys

sys.path.insert(0, "tests")

from test_qrplus import TEXTOS, _foto_simulada  # noqa: E402

from qrplus import codificar, decodificar  # noqa: E402

RUIDOS = [0, 3, 6, 10, 15]
PRUEBAS = 5

print("capas | " + " | ".join(f"ruido {r:>2}" for r in RUIDOS))
print("------|" + "|".join("----------" for _ in RUIDOS))
for n in range(1, 9):
    imagen = codificar(TEXTOS[:n])
    fila = []
    for ruido in RUIDOS:
        ok = sum(
            decodificar(_foto_simulada(imagen, ruido, seed=s), n).leidas == n
            for s in range(PRUEBAS)
        )
        fila.append(f"{ok}/{PRUEBAS}".rjust(8))
    print(f"{n:>5} | " + " | ".join(fila))
