"""Banco de pruebas: códigos leídos según el ruido de una foto simulada.

    python banco.py

Simula desenfoque, perspectiva leve, luz irregular, ruido y JPEG. No sustituye
a una foto real: para eso, imprime un QRPLUS y usa `python -m qrplus decodificar`.
"""

import sys

import numpy as np

sys.path.insert(0, "tests")

from test_qrplus import TEXTOS, _foto_simulada  # noqa: E402

from qrplus import (  # noqa: E402
    codificar,
    codificar_combinado,
    codificar_formas,
    decodificar,
    decodificar_combinado,
    decodificar_formas,
)

RUIDOS = [0, 3, 6, 10, 15]
PRUEBAS = 5


def fila(nombre, imagen, leer, n):
    celdas = []
    for ruido in RUIDOS:
        ok = sum(
            leer(_foto_simulada(imagen, ruido, seed=s)).leidas == n for s in range(PRUEBAS)
        )
        celdas.append(f"{ok}/{PRUEBAS}".rjust(8))
    print(f"{nombre:<18} | " + " | ".join(celdas))


print(f"{'modo':<18} | " + " | ".join(f"ruido {r:>2}" for r in RUIDOS))
print("-" * 19 + "|" + "|".join("----------" for _ in RUIDOS))
for n in range(1, 9):
    fila(f"colores, {n} capas", codificar(TEXTOS[:n]), lambda i, n=n: decodificar(i, n), n)
formas = np.stack([codificar_formas(TEXTOS[:2])] * 3, axis=-1)
fila("formas, 2 capas", formas, decodificar_formas, 2)
fila("combinado, 4 capas", codificar_combinado(TEXTOS[:4]), decodificar_combinado, 4)
