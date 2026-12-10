"""QRPLUS: varios códigos QR en uno, por colores, por formas o combinando los dos."""

from .combinado import codificar_combinado, decodificar_combinado
from .core import MAX_CAPAS, Resultado, codificar, decodificar, planos, reparto
from .formas import codificar_formas, decodificar_formas

__all__ = [
    "MAX_CAPAS", "Resultado", "codificar", "decodificar", "planos", "reparto",
    "codificar_formas", "decodificar_formas", "codificar_combinado", "decodificar_combinado",
]
__version__ = "0.2.0"
