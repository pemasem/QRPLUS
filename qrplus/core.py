"""QRPLUS: varios códigos QR superpuestos en una sola imagen en color.

Cada capa es un QR normal (1 bit por módulo). Las capas se reparten entre los
tres canales de color en orden circular: capa 0 -> canal R, 1 -> G, 2 -> B,
3 -> R otra vez, etc. Un canal con k capas usa 2**k niveles de tinta.

El modelo es sustractivo, como la tinta: más bits activos = más tinta = más
oscuro. Sin ninguna capa activa el módulo es blanco y con todas es negro, así
que los patrones de posición (que son iguales en todas las capas) salen en
negro y cualquier lector los encuentra.

Dentro de cada canal los niveles van en código Gray: dos niveles vecinos solo
se diferencian en un bit, así que confundir un tono con el de al lado estropea
una sola capa y no varias.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
import segno

MAX_CAPAS = 8
CANALES = 3


def reparto(n: int) -> list[list[int]]:
    """Capas que lleva cada canal (R, G, B), en orden de bit más significativo."""
    if not 1 <= n <= MAX_CAPAS:
        raise ValueError(f"el número de capas va de 1 a {MAX_CAPAS}, no {n}")
    canales: list[list[int]] = [[] for _ in range(CANALES)]
    for capa in range(n):
        canales[capa % CANALES].append(capa)
    return canales


def _gray(valor: np.ndarray) -> np.ndarray:
    return valor ^ (valor >> 1)


def _gray_inverso(gray: np.ndarray) -> np.ndarray:
    valor = gray.copy()
    desplazado = gray >> 1
    while desplazado.any():
        valor ^= desplazado
        desplazado >>= 1
    return valor


def _matrices(textos: list[str], error: str) -> list[np.ndarray]:
    """Matriz booleana (True = módulo oscuro) de cada texto, todas de la misma versión."""
    version = max(
        int(segno.make_qr(t, error=error, boost_error=False).version) for t in textos
    )
    return [
        np.array(
            segno.make_qr(t, error=error, version=version, boost_error=False).matrix,
            dtype=bool,
        )
        for t in textos
    ]


def codificar(
    textos: list[str], escala: int = 10, margen: int = 4, error: str = "m"
) -> np.ndarray:
    """Devuelve una imagen RGB (uint8, alto x ancho x 3) con un QR por texto."""
    if not textos:
        raise ValueError("hace falta al menos un texto")
    matrices = _matrices(textos, error)
    lado = matrices[0].shape[0]
    imagen = np.full((lado, lado, CANALES), 255, dtype=np.uint8)

    for c, capas in enumerate(reparto(len(textos))):
        if not capas:
            continue
        bits = len(capas)
        gray = np.zeros((lado, lado), dtype=np.int32)
        for capa in capas:
            gray = (gray << 1) | matrices[capa].astype(np.int32)
        nivel = _gray_inverso(gray)
        maximo = (1 << bits) - 1
        imagen[..., c] = np.round(255 - nivel * 255 / maximo).astype(np.uint8)

    imagen = np.pad(
        imagen, ((margen, margen), (margen, margen), (0, 0)), constant_values=255
    )
    return np.kron(imagen, np.ones((escala, escala, 1), dtype=np.uint8))


@dataclass
class Resultado:
    capas: int
    textos: list[str | None]

    @property
    def leidas(self) -> int:
        return sum(t is not None for t in self.textos)


def _normalizar(imagen: np.ndarray) -> np.ndarray:
    """Tinta por canal entre 0 (papel) y 1 (máximo), calibrada con la propia imagen.

    El blanco es el margen y el negro los patrones de posición; se toman de
    los percentiles extremos para no depender de la luz ni del papel.
    """
    rgb = imagen.astype(np.float32)
    blanco = np.percentile(rgb, 99, axis=(0, 1))
    negro = np.percentile(rgb, 1, axis=(0, 1))
    rango = np.maximum(blanco - negro, 1.0)
    return np.clip((blanco - rgb) / rango, 0.0, 1.0)


def planos(imagen: np.ndarray, n: int) -> list[np.ndarray]:
    """Separa la imagen en n imágenes en blanco y negro (uint8, 0 = oscuro)."""
    imagen = cv2.medianBlur(np.ascontiguousarray(imagen[..., :3]), 3)
    tinta = _normalizar(imagen)
    salida: list[np.ndarray | None] = [None] * n
    for c, capas in enumerate(reparto(n)):
        if not capas:
            continue
        bits = len(capas)
        maximo = (1 << bits) - 1
        nivel = np.clip(np.round(tinta[..., c] * maximo), 0, maximo).astype(np.int32)
        gray = _gray(nivel)
        for posicion, capa in enumerate(capas):
            bit = (gray >> (bits - 1 - posicion)) & 1
            salida[capa] = np.where(bit == 1, 0, 255).astype(np.uint8)
    return salida  # type: ignore[return-value]


def _leer(plano: np.ndarray) -> str | None:
    detector = cv2.QRCodeDetector()
    con_margen = cv2.copyMakeBorder(
        plano, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255
    )
    texto, puntos, _ = detector.detectAndDecode(con_margen)
    return texto if puntos is not None and texto else None


def decodificar(imagen: np.ndarray, capas: int | None = None) -> Resultado:
    """Lee un QRPLUS. Sin `capas`, prueba de 8 a 1 y se queda con la mejor lectura."""
    if capas is not None:
        return Resultado(capas, [_leer(p) for p in planos(imagen, capas)])

    mejor = Resultado(0, [])
    for n in range(MAX_CAPAS, 0, -1):
        resultado = Resultado(n, [_leer(p) for p in planos(imagen, n)])
        if resultado.leidas == n:
            return resultado
        if resultado.leidas > mejor.leidas:
            mejor = resultado
    return mejor
