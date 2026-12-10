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

# --- Formas y combinado -------------------------------------------------------
from qrplus.combinado import codificar_combinado  # noqa: E402
from qrplus.core import _matrices  # noqa: E402
from qrplus.formas import (  # noqa: E402
    _render,
    _zonas,
    binarizar,
    codificar_formas,
    medir_zonas,
)

ESC, MAR = 12, 4
FORMAS = ["https://github.com/pemasem/QRPLUS", "Capa B · Layer B"]
COMB = ["https://github.com/pemasem/QRPLUS", "Capa B · Layer B", "Capa C · Layer C", "Capa D · Layer D"]


def zonas_de(textos):
    mats = [np.pad(m, MAR) for m in _matrices(textos, "m")]
    dentro, marco = _zonas(ESC, 0.5)
    return mats, (lambda m: np.kron(m, dentro)), (lambda m: np.kron(m, marco))


# Formas: imagen, solo centros (lo que ve un móvil), solo marcos.
guardar("formas.png", codificar_formas(FORMAS, escala=ESC))
mats, cen, mar = zonas_de(FORMAS)
guardar("formas_centros.png", np.where(cen(mats[0]), 0, 255).astype(np.uint8))
guardar("formas_marcos.png", np.where(mar(mats[1]), 0, 255).astype(np.uint8))
foto = _foto_simulada(np.stack([codificar_formas(FORMAS, escala=ESC)] * 3, -1), ruido=8, seed=3)
guardar("formas_foto.png", foto)
z = medir_zonas(cv2.cvtColor(foto, cv2.COLOR_RGB2GRAY))
guardar("formas_foto_a.png", _render(binarizar(z[0][..., 0])))
guardar("formas_foto_b.png", _render(binarizar(z[1][..., 0])))

# Combinado: imagen, centros en negro, cada tinta del marco en su color.
comb = codificar_combinado(COMB, escala=ESC)
guardar("combinado.png", comb)
mats, cen, mar = zonas_de(COMB)
guardar("combinado_centros.png", np.where(cen(mats[0]), 0, 255).astype(np.uint8))
TINTAS = [(0, 255, 255), (255, 0, 255), (255, 255, 0)]
for i, tinta in enumerate(TINTAS):
    capa = mar(mats[i + 1])
    rgb = np.full(capa.shape + (3,), 255, dtype=np.uint8)
    rgb[capa] = tinta
    guardar(f"combinado_marco_{'bcd'[i]}.png", rgb)
foto = _foto_simulada(comb, ruido=8, seed=3)
guardar("combinado_foto.png", foto)
z = medir_zonas(foto)
guardar("combinado_foto_a.png", _render(binarizar(z[0].mean(axis=-1))))
for c in range(3):
    guardar(f"combinado_foto_{'bcd'[c]}.png", _render(binarizar(z[1][..., c])))
print(sorted(p.name for p in IMG.iterdir()))
