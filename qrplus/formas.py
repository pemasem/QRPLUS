"""QRPLUS por formas: dos códigos QR en blanco y negro dentro de uno.

Cada módulo se parte en dos zonas: un cuadrado en el centro y un marco
alrededor. La capa A ocupa el centro y la capa B el marco:

    vacío      solo A     solo B     A y B
    ┌─────┐    ┌─────┐    █████    █████
    │     │    │ ███ │    █   █    █████
    └─────┘    └─────┘    █████    █████

Un lector de QR normal mira el centro de cada módulo, así que lee la capa A
como un QR corriente. Los patrones de posición son iguales en las dos capas y
salen enteros en negro. Para la capa B hace falta este lector: localiza el
código con la capa A y mide el marco de cada módulo.
"""

from __future__ import annotations

import cv2
import numpy as np
import zxingcpp

from .core import Resultado, _leer, _matrices


def _zonas(escala: int, centro: float) -> tuple[np.ndarray, np.ndarray]:
    """Máscaras booleanas (escala x escala) del centro y del marco de un módulo."""
    lado = max(1, round(escala * centro))
    ini = (escala - lado) // 2
    dentro = np.zeros((escala, escala), dtype=bool)
    dentro[ini : ini + lado, ini : ini + lado] = True
    return dentro, ~dentro


def codificar_formas(
    textos: list[str],
    escala: int = 12,
    margen: int = 4,
    centro: float = 0.5,
    error: str = "m",
) -> np.ndarray:
    """Imagen en escala de grises (uint8): capa A en el centro, capa B en el marco."""
    if len(textos) != 2:
        raise ValueError("el modo de formas lleva exactamente dos textos")
    a, b = _matrices(textos, error)
    a = np.pad(a, margen)
    b = np.pad(b, margen)
    dentro, marco = _zonas(escala, centro)
    tinta = np.kron(a, dentro) | np.kron(b, marco)
    return np.where(tinta, 0, 255).astype(np.uint8)


def _gris(imagen: np.ndarray) -> np.ndarray:
    if imagen.ndim == 2:
        return imagen
    return cv2.cvtColor(np.ascontiguousarray(imagen[..., :3]), cv2.COLOR_RGB2GRAY)


def _render(matriz: np.ndarray, escala: int = 8, margen: int = 4) -> np.ndarray:
    plano = np.where(np.pad(matriz, margen), 0, 255).astype(np.uint8)
    return np.kron(plano, np.ones((escala, escala), dtype=np.uint8))


def leer_normal(imagen: np.ndarray):
    """Lo que ve un lector de QR normal que mira el centro de cada módulo (ZXing)."""
    resultados = zxingcpp.read_barcodes(_gris(imagen), formats=zxingcpp.BarcodeFormat.QRCode)
    return resultados[0] if resultados else None


def medir_zonas(
    imagen: np.ndarray, centro: float = 0.5
) -> tuple[np.ndarray, np.ndarray] | None:
    """Tinta media (0 papel, 1 negro) del centro y del marco de cada módulo.

    Localiza el código leyendo la capa del centro con un lector normal (ZXing),
    calcula la homografía de la rejilla de módulos y mide cada zona un poco
    hacia dentro para no depender del borde exacto. Devuelve dos arrays
    (n, n, canales), o None si no localiza el código.
    """
    lectura = leer_normal(imagen)
    if lectura is None or "Version" not in lectura.extra:
        return None
    n = 17 + 4 * int(lectura.extra["Version"])
    pos = lectura.position
    esquinas = np.float32(
        [[q.x, q.y] for q in (pos.top_left, pos.top_right, pos.bottom_right, pos.bottom_left)]
    )
    paso = 16
    destino = np.float32([[0, 0], [n, 0], [n, n], [0, n]]) * paso
    h = cv2.getPerspectiveTransform(esquinas, destino)
    fuente = imagen if imagen.ndim == 3 else imagen[..., None]
    fuente = np.ascontiguousarray(fuente[..., :3])
    plano = cv2.warpPerspective(
        fuente, h, (n * paso, n * paso), flags=cv2.INTER_AREA, borderValue=(255, 255, 255)
    )
    if plano.ndim == 2:
        plano = plano[..., None]
    tinta = 1.0 - plano.astype(np.float32) / 255.0
    bloques = tinta.reshape(n, paso, n, paso, -1).transpose(0, 2, 4, 1, 3)

    dentro, marco = _zonas(paso, centro)
    dentro_seguro = cv2.erode(dentro.astype(np.uint8), np.ones((3, 3))).astype(bool)
    marco_seguro = marco.copy()
    marco_seguro[[0, -1], :] = False
    marco_seguro[:, [0, -1]] = False
    marco_seguro &= ~cv2.dilate(dentro.astype(np.uint8), np.ones((3, 3))).astype(bool)
    return bloques[..., dentro_seguro].mean(axis=-1), bloques[..., marco_seguro].mean(axis=-1)


def binarizar(valores: np.ndarray) -> np.ndarray:
    """Tinta -> lleno/vacío con un umbral calibrado con la propia imagen (Otsu)."""
    v = np.clip(valores * 255, 0, 255).astype(np.uint8)
    _, b = cv2.threshold(v, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return b.astype(bool)


def separar_formas(
    imagen: np.ndarray, centro: float = 0.5
) -> tuple[np.ndarray, np.ndarray] | None:
    """Matrices booleanas (A, B) leídas de la imagen, o None si no se localiza."""
    zonas = medir_zonas(_gris(imagen), centro)
    if zonas is None:
        return None
    return binarizar(zonas[0][..., 0]), binarizar(zonas[1][..., 0])


def decodificar_formas(imagen: np.ndarray, centro: float = 0.5) -> Resultado:
    """Lee las dos capas. La A con un lector normal; la B midiendo los marcos."""
    gris = _gris(imagen)
    normal = leer_normal(gris)
    texto_a = normal.text if normal is not None else None
    capas = separar_formas(gris, centro)
    if capas is None:
        return Resultado(2, [texto_a, None])
    return Resultado(2, [texto_a, _leer(_render(capas[1]))])
