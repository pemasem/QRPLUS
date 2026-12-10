"""QRPLUS: hasta 8 códigos QR superpuestos en una imagen en color."""

from .core import MAX_CAPAS, Resultado, codificar, decodificar, planos, reparto

__all__ = ["MAX_CAPAS", "Resultado", "codificar", "decodificar", "planos", "reparto"]
__version__ = "0.1.0"
