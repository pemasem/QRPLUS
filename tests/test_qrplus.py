import cv2
import numpy as np
import pytest

from qrplus import codificar, decodificar, reparto

TEXTOS = [f"https://example.com/capa/{i}" for i in range(1, 9)]


def test_reparto_circular():
    assert reparto(3) == [[0], [1], [2]]
    assert reparto(8) == [[0, 3, 6], [1, 4, 7], [2, 5]]
    with pytest.raises(ValueError):
        reparto(9)


def test_extremos_blanco_y_negro():
    imagen = codificar(TEXTOS[:3], escala=1, margen=4)
    assert tuple(imagen[0, 0]) == (255, 255, 255)  # margen
    assert tuple(imagen[4, 4]) == (0, 0, 0)  # esquina de un patrón de posición


@pytest.mark.parametrize("n", range(1, 9))
def test_ida_y_vuelta_limpio(n):
    imagen = codificar(TEXTOS[:n])
    assert decodificar(imagen, n).textos == TEXTOS[:n]


@pytest.mark.parametrize("n", [1, 2, 3])
def test_deteccion_automatica_de_capas(n):
    imagen = codificar(TEXTOS[:n])
    resultado = decodificar(imagen)
    assert resultado.capas == n
    assert resultado.textos == TEXTOS[:n]


def _foto_simulada(imagen, ruido, seed=0):
    """Desenfoque, perspectiva leve, brillo irregular, ruido y JPEG."""
    rng = np.random.default_rng(seed)
    h, w = imagen.shape[:2]
    img = cv2.GaussianBlur(imagen, (5, 5), 1.2).astype(np.float32)
    origen = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    destino = origen + rng.uniform(-0.03, 0.03, (4, 2)).astype(np.float32) * w
    m = cv2.getPerspectiveTransform(origen, destino)
    img = cv2.warpPerspective(img, m, (w, h), borderValue=(255, 255, 255))
    degradado = np.linspace(0.85, 1.0, w, dtype=np.float32)[None, :, None]
    img = img * degradado + rng.normal(0, ruido, img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    _, jpg = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return cv2.imdecode(jpg, cv2.IMREAD_UNCHANGED)


def test_tres_capas_aguantan_foto_simulada():
    imagen = codificar(TEXTOS[:3])
    assert decodificar(_foto_simulada(imagen, ruido=6), 3).textos == TEXTOS[:3]
