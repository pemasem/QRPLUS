"""Uso:
    python -m qrplus codificar -o salida.png "texto 1" "texto 2" "texto 3"
    python -m qrplus decodificar foto.jpg [--capas 3] [--planos carpeta]
    python -m qrplus codificar --modo formas -o f.png "capa A" "capa B"
    python -m qrplus codificar --modo combinado -o c.png "A" "B" "C" "D"
    python -m qrplus decodificar --modo formas f.png

Modos: colores (1 a 8 capas), formas (2 capas, la A la lee cualquier móvil),
combinado (4 capas, la A la lee cualquier móvil).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from .combinado import codificar_combinado, decodificar_combinado
from .core import MAX_CAPAS, codificar, decodificar, planos
from .formas import codificar_formas, decodificar_formas

MODOS = {"colores": None, "formas": 2, "combinado": 4}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qrplus", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="orden", required=True)

    cod = sub.add_parser("codificar", help="crea un QRPLUS con un QR por texto (1 a 8)")
    cod.add_argument("textos", nargs="+")
    cod.add_argument("--modo", choices=MODOS, default="colores")
    cod.add_argument("-o", "--salida", default="qrplus.png")
    cod.add_argument("--escala", type=int, default=10, help="píxeles por módulo")
    cod.add_argument("--error", default="m", choices="lmqh", help="corrección de errores")

    dec = sub.add_parser("decodificar", help="lee un QRPLUS desde una imagen o foto")
    dec.add_argument("imagen")
    dec.add_argument("--modo", choices=MODOS, default="colores")
    dec.add_argument("--capas", type=int, choices=range(1, MAX_CAPAS + 1))
    dec.add_argument("--planos", help="carpeta donde guardar cada capa en blanco y negro")

    args = parser.parse_args(argv)

    if args.orden == "codificar":
        fijas = MODOS[args.modo]
        if fijas is not None and len(args.textos) != fijas:
            parser.error(f"el modo {args.modo} lleva exactamente {fijas} textos")
        if len(args.textos) > MAX_CAPAS:
            parser.error(f"como mucho {MAX_CAPAS} textos")
        if args.modo == "formas":
            imagen = codificar_formas(args.textos, escala=max(args.escala, 12), error=args.error)
        elif args.modo == "combinado":
            imagen = codificar_combinado(args.textos, escala=max(args.escala, 12), error=args.error)
        else:
            imagen = codificar(args.textos, escala=args.escala, error=args.error)
        Image.fromarray(imagen).save(args.salida)
        print(f"{args.salida}: {len(args.textos)} capas, {imagen.shape[1]}x{imagen.shape[0]} px")
        return 0

    imagen = np.array(Image.open(args.imagen).convert("RGB"))
    if args.modo == "formas":
        resultado = decodificar_formas(imagen)
    elif args.modo == "combinado":
        resultado = decodificar_combinado(imagen)
    else:
        resultado = decodificar(imagen, args.capas)
    if args.planos and args.modo == "colores":
        carpeta = Path(args.planos)
        carpeta.mkdir(parents=True, exist_ok=True)
        for i, plano in enumerate(planos(imagen, resultado.capas or 1)):
            Image.fromarray(plano).save(carpeta / f"capa_{i + 1}.png")
    print(f"capas: {resultado.capas}, leídas: {resultado.leidas}")
    for i, texto in enumerate(resultado.textos, 1):
        print(f"  {i}: {texto if texto is not None else '(no se pudo leer)'}")
    return 0 if resultado.textos and resultado.leidas == resultado.capas else 1


if __name__ == "__main__":
    sys.exit(main())
