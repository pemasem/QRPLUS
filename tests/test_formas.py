import numpy as np
import pytest
import zxingcpp

from qrplus import (
    codificar_combinado,
    codificar_formas,
    decodificar_combinado,
    decodificar_formas,
)
from test_qrplus import _foto_simulada

T = ["https://github.com/pemasem/QRPLUS", "Capa B", "Capa C", "Capa D"]


def test_formas_dibuja_centro_y_marco():
    img = codificar_formas(["a", "b"], escala=12, margen=4)
    assert img.dtype == np.uint8 and img.ndim == 2
    # Esquina del patrón de posición: lleno en las dos capas -> negro entero.
    assert (img[48:60, 48:60] == 0).all()
    with pytest.raises(ValueError):
        codificar_formas(["solo uno"])


@pytest.mark.parametrize("centro", [0.4, 0.5, 0.6])
def test_formas_ida_y_vuelta(centro):
    img = codificar_formas(T[:2], centro=centro)
    assert decodificar_formas(img, centro).textos == T[:2]


def test_un_lector_normal_lee_la_capa_a():
    img = codificar_formas(T[:2])
    assert [r.text for r in zxingcpp.read_barcodes(img)] == [T[0]]
    img = codificar_combinado(T)
    assert [r.text for r in zxingcpp.read_barcodes(img)] == [T[0]]


def test_formas_aguanta_foto_simulada():
    img = np.stack([codificar_formas(T[:2])] * 3, axis=-1)
    assert decodificar_formas(_foto_simulada(img, ruido=8)).textos == T[:2]


def test_combinado_ida_y_vuelta_y_foto():
    img = codificar_combinado(T)
    assert decodificar_combinado(img).textos == T
    assert decodificar_combinado(_foto_simulada(img, ruido=8)).textos == T
    with pytest.raises(ValueError):
        codificar_combinado(T[:3])
