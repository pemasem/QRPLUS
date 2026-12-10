"""Genera las imágenes de la página (docs/img) con la propia librería.

    python docs/generar_imagenes.py
"""

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "tests"))

from qrplus import codificar, planos  # noqa: E402
from test_qrplus import _foto_simulada  # noqa: E402

IMG = RAIZ / "docs" / "img"
IMG.mkdir(parents=True, exist_ok=True)

TRES = ["https://github.com/pemasem/QRPLUS", "Capa 2 · Layer 2", "Capa 3 · Layer 3"]


def guardar(nombre, imagen):
    Image.fromarray(imagen).save(IMG / nombre, optimize=True)


guardar("qr_1.png", codificar(TRES[:1], escala=8))
tres = codificar(TRES, escala=8)
guardar("qr_3.png", tres)
for i, plano in enumerate(planos(tres, 3), 1):
    guardar(f"qr_3_capa_{i}.png", plano)

ocho = codificar([f"QRPLUS {i}" for i in range(1, 9)], escala=8)
guardar("qr_8.png", ocho)

foto = _foto_simulada(codificar(TRES, escala=10), ruido=8, seed=3)
guardar("foto_3.png", foto)
for i, plano in enumerate(planos(foto, 3), 1):
    guardar(f"foto_3_capa_{i}.png", plano)
print(sorted(p.name for p in IMG.iterdir()))
