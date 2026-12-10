# QRPLUS

Varios códigos QR en uno. Un QR normal guarda 1 bit por módulo (blanco o negro). QRPLUS prueba tres maneras de guardar más:

| Modo | Capas | ¿Un móvil lee la primera? | Página |
|---|---|---|---|
| Colores | 1 a 8 (fiable con 3) | No | [colores](https://pemasem.github.io/QRPLUS/colores.html) |
| Formas: centro y marco de cada módulo | 2 | Sí | [formas](https://pemasem.github.io/QRPLUS/formas.html) |
| Combinado: centro en B/N y marco en color | 4 | Sí | [combinado](https://pemasem.github.io/QRPLUS/combinado.html) |

«Un móvil lee la primera» está comprobado con ZXing. Falta probarlo con la cámara del iPhone, con Google Lens y con papel impreso.

El resto de este README explica el modo de colores. Los otros dos están en sus páginas y en `qrplus/formas.py` y `qrplus/combinado.py`.

**Páginas con la teoría y ejemplos (español e inglés): https://pemasem.github.io/QRPLUS/**

![Tres QR en uno](ejemplos/tres_capas.png)

Esta imagen lleva tres QR: `https://github.com/pemasem/QRPLUS`, `Capa 2: hola` y `Capa 3: adiós`.

## Cómo funciona

Cada capa es un QR normal. Todas las capas tienen la misma versión, así que encajan módulo a módulo. El color de cada módulo dice en qué capas ese módulo es negro.

Las capas se reparten entre los canales en orden circular: la capa 1 va al canal R, la 2 al G, la 3 al B, la 4 otra vez al R, y así. Con 3 capas cada canal solo tiene dos niveles y salen 8 colores: blanco, cian, magenta, amarillo, rojo, verde, azul y negro. Es lo mismo que hace una impresora con sus tintas C, M e Y.

El modelo es de tinta: cuantas más capas tiene un módulo en negro, más oscuro sale. Un módulo vacío en todas las capas es blanco y uno lleno en todas es negro. Como los patrones de posición son iguales en todas las capas, salen negros y el lector los encuentra igual que en un QR normal.

Si un canal lleva más de una capa, usa varios niveles de tinta ordenados en código Gray. Así, confundir un tono con el de al lado solo estropea una capa.

Al leer, la imagen se calibra con su propio blanco (el margen) y su propio negro (los patrones de posición). Después se separa en una imagen en blanco y negro por capa y cada una se lee con el lector de QR de OpenCV.

## Por qué 8 como máximo y no 256

Con 256 colores por píxel caben 8 bits, que son 8 QR (2⁸ = 256). Para guardar 256 QR harían falta 2²⁵⁶ colores.

Además, el límite real lo marca la cámara y no el formato. Hay que distinguir muchos tonos con una luz y una tinta que no son perfectas. Este es el resultado del banco de pruebas (`python banco.py`), con fotos simuladas con desenfoque, perspectiva, luz irregular, ruido y JPEG. Cada celda indica en cuántas de 5 pruebas se leyeron todas las capas:

| capas | ruido 0 | ruido 3 | ruido 6 | ruido 10 | ruido 15 |
|------:|:-------:|:-------:|:-------:|:--------:|:--------:|
| 1 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| 2 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| 3 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| 4 | 5/5 | 5/5 | 5/5 | 4/5 | 3/5 |
| 5 | 4/5 | 3/5 | 3/5 | 4/5 | 1/5 |
| 6 | 2/5 | 2/5 | 2/5 | 4/5 | 1/5 |
| 7 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| 8 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |

Con 3 capas es fiable. De 4 a 6 depende de la foto. Con 7 y 8 el lector actual no lee ninguna. Falta medirlo con fotos reales de papel impreso.

## Uso

```bash
python -m venv .venv
.venv/Scripts/pip install -e .[test]     # en Linux/macOS: .venv/bin/pip

qrplus codificar -o tres.png "texto 1" "texto 2" "texto 3"
qrplus decodificar foto.jpg               # detecta cuántas capas hay
qrplus decodificar foto.jpg --capas 3 --planos capas/   # guarda cada capa en blanco y negro

qrplus codificar --modo formas -o f.png "https://tu-web" "dato extra"
qrplus codificar --modo combinado -o c.png "https://tu-web" "B" "C" "D"
qrplus decodificar --modo combinado foto.jpg
```

Desde Python:

```python
from qrplus import codificar, decodificar

imagen = codificar(["uno", "dos", "tres"])   # array RGB uint8
print(decodificar(imagen).textos)            # ['uno', 'dos', 'tres']
```

## Limitaciones

- La cámara normal del móvil solo ve un QR raro. Hace falta este lector u otro que separe los colores.
- Las capas no se ven por separado, pero tampoco están cifradas. Cualquiera con el algoritmo las lee.
- La calibración supone papel blanco y tinta negra en los patrones de posición. Con papel de color o una luz muy dominante empeora.

## Ideas pendientes

- Probar con fotos reales impresas en distintas impresoras y con distintos móviles.
- Un lector web con la cámara del móvil.
- Una paleta calibrada (medir los colores reales de la impresora) en lugar de niveles uniformes.
- Corrección de errores entre capas en lugar de capa a capa.

## Trabajos parecidos

La idea no es nueva. Cada parte ya está publicada:

- [Kikuchi et al., ISPACS 2013](https://www-isys.sd.tmu.ac.jp/local/2013/ispacs2013_11_kikuchi.pdf): tres QR por canal de color, en YCbCr para que un lector normal lea uno.
- [HiQ, CUHK 2017](https://arxiv.org/abs/1704.06447): QR de color de n capas y su lectura con el móvil.
- [Two-Level QR, Tkachenko et al. 2016](https://hal-lirmm.ccsd.cnrs.fr/lirmm-01337360): nivel público legible por cualquier app y nivel privado en texturas dentro de los módulos.
- [Back-compatible Color QR Codes, 2022](https://www.sciencedirect.com/science/article/pii/S0031320322004617): color añadido sin romper los lectores normales.
- [HCC2D, 2010](https://annals-csis.org/proceedings/2010/pliks/79.pdf) y [JAB Code](https://github.com/jabcode/jabcode) (ISO/IEC 23634): códigos 2D de color.
- [ChromaQR](https://github.com/w-henderson/ChromaQR), [qrgb](https://pypi.org/project/qrgb/), [multispecqr](https://pypi.org/project/multispecqr/): librerías de QR por canal.

Lo que prueba QRPLUS es combinarlas: un centro en blanco y negro que lee cualquier móvil y tres capas de color en el marco. No hemos encontrado esta combinación publicada, lo que no quiere decir que no exista.

## Tests

```bash
.venv/Scripts/python -m pytest -q
```

Licencia MIT.
