# QRPLUS

Varios códigos QR en uno. Un QR normal guarda un bit en cada cuadrado: blanco o negro. QRPLUS prueba tres maneras de meter más de un QR en el mismo espacio: **con colores**, **con formas** o **combinando las dos**.

**Web con la teoría y ejemplos interactivos, en español e inglés: https://pemasem.github.io/QRPLUS/**

<table>
  <tr>
    <th>Colores</th>
    <th>Formas</th>
    <th>Combinado</th>
  </tr>
  <tr>
    <td><img src="ejemplos/colores.png" width="240" alt="QRPLUS por colores: tres QR en ocho colores"></td>
    <td><img src="ejemplos/formas.png" width="240" alt="QRPLUS por formas: dos QR con centro y marco en cada módulo"></td>
    <td><img src="ejemplos/combinado.png" width="240" alt="QRPLUS combinado: centro en blanco y negro y marco en color, cuatro QR"></td>
  </tr>
  <tr>
    <td><b>3 QR</b> (hasta 8)<br>Cada capa es una tinta: cian, magenta y amarilla.</td>
    <td><b>2 QR</b><br>Uno en el centro de cada cuadrado y otro en el marco.</td>
    <td><b>4 QR</b><br>Centro en blanco y negro y tres capas de color en el marco.</td>
  </tr>
  <tr>
    <td>Un móvil normal no lee ninguna capa.</td>
    <td>Un móvil normal lee la primera.</td>
    <td>Un móvil normal lee la primera.</td>
  </tr>
  <tr>
    <td><a href="https://pemasem.github.io/QRPLUS/colores.html">Ver la página</a></td>
    <td><a href="https://pemasem.github.io/QRPLUS/formas.html">Ver la página</a></td>
    <td><a href="https://pemasem.github.io/QRPLUS/combinado.html">Ver la página</a></td>
  </tr>
</table>

Las tres imágenes llevan como primera capa `https://github.com/pemasem/QRPLUS`. En las de formas y combinado, la cámara de un móvil abre esa dirección (comprobado con ZXing, el motor de lectura de muchas apps de Android). Las demás capas solo las saca el lector de QRPLUS:

| Imagen | Capas que lee `qrplus decodificar` |
|---|---|
| `ejemplos/colores.png` | `https://github.com/pemasem/QRPLUS` · `Capa 2: hola` · `Capa 3: adios` |
| `ejemplos/formas.png` | `https://github.com/pemasem/QRPLUS` · `Capa B: solo QRPLUS` |
| `ejemplos/combinado.png` | `https://github.com/pemasem/QRPLUS` · `Capa B` · `Capa C` · `Capa D` |

> **English:** QRPLUS fits several QR codes into one, using colour (up to 8 layers, reliable with 3), shapes (2 layers: a centre square and a frame in each module) or both (4 layers). In the shape and combined modes, any ordinary QR reader reads the first layer. Full bilingual explanation at https://pemasem.github.io/QRPLUS/.

## Empezar

```bash
git clone https://github.com/pemasem/QRPLUS
cd QRPLUS
python -m venv .venv
.venv/Scripts/pip install -e .[test]     # en Linux/macOS: .venv/bin/pip
```

Python 3.10 o superior. Las dependencias son segno (genera los QR), OpenCV, NumPy, Pillow y zxing-cpp (el lector normal).

## Modo 1: colores

<img src="ejemplos/colores.png" width="200" align="right" alt="QRPLUS por colores">

Cada capa es un QR normal y todas tienen la misma versión, así que encajan módulo a módulo. El color de cada módulo dice en qué capas ese módulo es negro.

El modelo es de tinta, como una impresora. La capa 1 es la tinta cian, la 2 la magenta y la 3 la amarilla. Las tintas se mezclan y salen 8 colores. Un módulo vacío en todas las capas queda blanco y uno lleno en todas queda negro. Por eso los patrones de posición, que son iguales en todas las capas, salen negros y el lector los encuentra.

Con más de 3 capas, un canal lleva varias y usa varios niveles de tinta, ordenados en código Gray para que confundir un tono con el de al lado estropee una sola capa. El máximo es 8: 256 colores son 8 bits (2⁸ = 256). Para 256 QR harían falta 2²⁵⁶ colores.

Al leer, la imagen se calibra con su propio blanco (el margen) y su propio negro (los patrones de posición). Después se separa en una imagen en blanco y negro por capa.

```bash
qrplus codificar -o colores.png "texto 1" "texto 2" "texto 3"     # de 1 a 8 textos
qrplus decodificar colores.png                                    # detecta cuántas capas hay
qrplus decodificar foto.jpg --capas 3 --planos capas/             # guarda cada capa separada
```

## Modo 2: formas

<img src="ejemplos/formas.png" width="200" align="right" alt="QRPLUS por formas">

Cada módulo se parte en un cuadrado en el centro y un marco alrededor. La capa A va en el centro y la capa B en el marco. Hay 4 formas posibles: vacío, solo el centro, solo el marco o entero. Son 2 bits, así que caben 2 QR.

```
 vacío      solo A     solo B     A y B
┌─────┐    ┌─────┐    █████    █████
│     │    │ ███ │    █   █    █████
└─────┘    └─────┘    █████    █████
```

Un lector de QR normal no mira el módulo entero: toma una muestra en su centro. Por eso lee la capa A como un QR corriente y no se entera de que hay marcos. El lector de QRPLUS usa esa lectura para localizar el código, endereza la imagen, mide la tinta del marco de cada módulo y saca la capa B.

Dos detalles curiosos: cada lector puede ver una capa distinta (OpenCV promedia el módulo y, si el centro es pequeño, lee la B). Y partir el cuadrado en mitad izquierda y mitad derecha no sirve, porque el centro cae justo en la raya.

```bash
qrplus codificar --modo formas -o formas.png "https://tu-web" "dato extra"
qrplus decodificar --modo formas foto.jpg
```

## Modo 3: combinado

<img src="ejemplos/combinado.png" width="200" align="right" alt="QRPLUS combinado">

Formas y colores a la vez. El centro de cada módulo lleva la capa A en blanco y negro, la que lee cualquier móvil. El marco lleva las capas B, C y D con las tintas cian, magenta y amarilla. Son 2 × 8 = 16 estados por módulo, 4 bits, 4 QR.

Se podría pintar también el centro en color y llegar a 6 capas, pero entonces ningún lector normal leería nada. Con 4, la primera capa funciona como un QR de siempre (por ejemplo, una dirección web para cualquiera) y las otras tres llevan datos para quien tenga el lector.

Es más fiable que 4 capas solo de color: cada zona lleva como mucho un bit por tinta, así que nunca hay que distinguir tonos intermedios.

```bash
qrplus codificar --modo combinado -o combinado.png "https://tu-web" "B" "C" "D"
qrplus decodificar --modo combinado foto.jpg
```

## Desde Python

```python
from qrplus import (
    codificar, decodificar,                      # colores
    codificar_formas, decodificar_formas,        # formas
    codificar_combinado, decodificar_combinado,  # combinado
)

img = codificar(["uno", "dos", "tres"])                     # array RGB uint8
print(decodificar(img).textos)                              # ['uno', 'dos', 'tres']

img = codificar_formas(["https://tu-web", "extra"])         # escala de grises
print(decodificar_formas(img).textos)                       # ['https://tu-web', 'extra']

img = codificar_combinado(["https://tu-web", "B", "C", "D"])
print(decodificar_combinado(img).textos)                    # ['https://tu-web', 'B', 'C', 'D']
```

## Resultados

Banco de pruebas (`python banco.py`) con fotos simuladas: desenfoque, perspectiva leve, luz irregular, ruido y JPEG. Cada celda indica en cuántas de 5 fotos se leyeron **todas** las capas. El ruido es la desviación típica sobre niveles de 0 a 255.

| Modo | Capas | Ruido 0 | Ruido 3 | Ruido 6 | Ruido 10 | Ruido 15 |
|---|---:|:-:|:-:|:-:|:-:|:-:|
| Colores | 1 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Colores | 2 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Colores | 3 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Colores | 4 | 5/5 | 5/5 | 5/5 | 4/5 | 3/5 |
| Colores | 5 | 4/5 | 3/5 | 3/5 | 4/5 | 1/5 |
| Colores | 6 | 2/5 | 2/5 | 2/5 | 4/5 | 1/5 |
| Colores | 7 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| Colores | 8 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| Formas | 2 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| Combinado | 4 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |

En pantalla, los tres modos leen todas sus capas (también colores con 8). En foto, el color empieza a fallar a partir de 4 capas. **Todavía falta probarlo con papel impreso y con móviles reales** (cámara del iPhone, Google Lens).

## Limitaciones

- Las capas extra necesitan el lector de QRPLUS. En el modo de colores, un móvil normal no lee nada.
- Formas y combinado necesitan módulos grandes para que se vea el marco: los ejemplos usan 12 píxeles por módulo.
- Las capas no están cifradas: cualquiera con el algoritmo las lee.
- La calibración supone papel blanco. Con papel de color o una luz muy dominante empeora.

## Ideas pendientes

- Probar con fotos reales impresas en distintas impresoras y con distintos móviles.
- Un lector web con la cámara del móvil.
- Paleta calibrada con los colores reales de cada impresora.
- Corrección de errores entre capas en lugar de capa a capa.

## Trabajos parecidos

La idea no es nueva. Cada parte ya está publicada:

- [Kikuchi et al., ISPACS 2013](https://www-isys.sd.tmu.ac.jp/local/2013/ispacs2013_11_kikuchi.pdf): tres QR por canal de color, en YCbCr para que un lector normal lea uno.
- [HiQ, CUHK 2017](https://arxiv.org/abs/1704.06447): QR de color de n capas y su lectura con el móvil.
- [Two-Level QR, Tkachenko et al. 2016](https://hal-lirmm.ccsd.cnrs.fr/lirmm-01337360): nivel público legible por cualquier app y nivel privado en texturas dentro de los módulos.
- [Back-compatible Color QR Codes, 2022](https://www.sciencedirect.com/science/article/pii/S0031320322004617): color añadido sin romper los lectores normales.
- [HCC2D, 2010](https://annals-csis.org/proceedings/2010/pliks/79.pdf) y [JAB Code](https://github.com/jabcode/jabcode) (ISO/IEC 23634): códigos 2D de color.
- [ChromaQR](https://github.com/w-henderson/ChromaQR), [qrgb](https://pypi.org/project/qrgb/), [multispecqr](https://pypi.org/project/multispecqr/): librerías de QR por canal.

- Patentes: [WO2016108221A1](https://patents.google.com/patent/WO2016108221A1/en) (colores y tonos en los módulos que llevan información extra sin dejar de ser un QR legible), [US20120024956A1](https://patents.google.com/patent/US20120024956A1/en) (códigos ocultos en el centro de cada módulo), [US9805296B2](https://patents.google.com/patent/US9805296B2/en) (QR de color multicapa) y [US9111186B2](https://patents.google.com/patent/US9111186B2/en) (una capa por tinta CMY).

El modo combinado (centro en blanco y negro que lee cualquier móvil y un bit por tinta CMY en el marco) es una variante concreta de estas ideas, sobre todo de WO2016108221A1. QRPLUS es un experimento abierto para medir qué funciona, no una invención.

## Estructura

```
qrplus/core.py        modo de colores
qrplus/formas.py      modo de formas
qrplus/combinado.py   modo combinado
qrplus/__main__.py    línea de órdenes (qrplus codificar / decodificar)
tests/                tests (pytest)
banco.py              banco de pruebas con fotos simuladas
docs/                 web (GitHub Pages); imágenes con docs/generar_imagenes.py
ejemplos/             las tres imágenes de este README
```

## Tests

```bash
.venv/Scripts/python -m pytest -q
```

Licencia MIT.
