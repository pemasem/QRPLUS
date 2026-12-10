"""QRPLUS combinado: formas y colores a la vez, cuatro códigos QR en uno.

Cada módulo tiene un centro y un marco, como en el modo de formas:

- El centro lleva la capa A en blanco y negro. Un lector de QR normal mira el
  centro de cada módulo, así que cualquier móvil la lee.
- El marco lleva las capas B, C y D en color, con las tintas cian, magenta y
  amarilla, como en el modo de colores.

Se podría poner color también en el centro (6 capas), pero entonces ningún
lector normal leería nada y se perdería la capa compatible.
"""

from __future__ import annotations

import numpy as np

from .core import Resultado, _leer, _matrices
from .formas import _render, _zonas, binarizar, leer_normal, medir_zonas


def codificar_combinado(
    textos: list[str],
    escala: int = 12,
    margen: int = 4,
    centro: float = 0.5,
    error: str = "m",
) -> np.ndarray:
    """Imagen RGB (uint8): capa A en el centro (B/N), capas B, C, D en el marco (CMY)."""
    if len(textos) != 4:
        raise ValueError("el modo combinado lleva exactamente cuatro textos")
    a, *marco_capas = (np.pad(m, margen) for m in _matrices(textos, error))
    dentro, marco = _zonas(escala, centro)
    unos = np.ones((escala, escala), dtype=bool)
    imagen = np.full((a.shape[0] * escala, a.shape[1] * escala, 3), 255, dtype=np.uint8)
    zona_centro = np.kron(np.ones_like(a), dentro)
    for c, capa in enumerate(marco_capas):
        tinta_marco = np.kron(capa, unos) & ~zona_centro
        tinta_centro = np.kron(a, dentro)
        imagen[..., c] = np.where(tinta_marco | tinta_centro, 0, 255)
    return imagen


def decodificar_combinado(imagen: np.ndarray, centro: float = 0.5) -> Resultado:
    """Lee las cuatro capas: A con un lector normal, B, C y D midiendo el color del marco."""
    imagen = np.ascontiguousarray(imagen[..., :3])
    normal = leer_normal(imagen)
    texto_a = normal.text if normal is not None else None
    zonas = medir_zonas(imagen, centro)
    if zonas is None:
        return Resultado(4, [texto_a, None, None, None])
    marco = zonas[1]
    textos = [texto_a] + [_leer(_render(binarizar(marco[..., c]))) for c in range(3)]
    return Resultado(4, textos)
