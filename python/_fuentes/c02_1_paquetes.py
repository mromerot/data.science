from nb import Cuaderno

nb = Cuaderno("python/02-1-paquetes-ayuda-estilo.ipynb", "Paquetes, ayuda y estilo")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar qué hacen `import`, `as` y `from`, y por qué se escribe `import numpy as np`;
- instalar paquetes sin dañar otros proyectos y registrar sus versiones;
- pedir ayuda desde Python y leer un mensaje de error;
- anotar el código con comentarios, *docstrings* y tipos;
- escribir con el estilo de PEP 8 y dejar que una herramienta lo revise;
- usar los pocos comandos de terminal que Python necesita: `pwd`, `ls`, `cd` y `python archivo.py`.
:::

Casi todos los cuadernos que siguen empiezan con una línea como `import numpy as np`. Este explica qué hace esa línea y reúne los hábitos que hacen legible un código meses después. Equivale a la sección «Ayuda, paquetes y estilo» del capítulo [Fundamentos de R](https://mromerot.github.io/curso-de-r/00-fundamentos.html).
""")

nb.md(r"""
## 1. Qué es un paquete

Python trae pocas funciones siempre disponibles, como `print()`, `len()` o `sum()`. El resto está en archivos aparte que se cargan cuando hacen falta:

| Término | Qué es | Ejemplo |
| --- | --- | --- |
| **Módulo** | Un archivo `.py` con funciones y variables | `enso.py`, del [cuaderno 02](02-programacion.ipynb) |
| **Paquete** | Una carpeta de módulos que se importa con un solo nombre | `numpy`, `pandas` |
| **Biblioteca estándar** | Módulos y paquetes que ya vienen con Python: no se instalan | `math`, `pathlib`, `datetime` |
| **Paquetes de terceros** | Los publica la comunidad, sobre todo en [PyPI](https://pypi.org/): hay que instalarlos | `numpy`, `pandas`, `geopandas` |

Son dos pasos distintos. **Instalar** copia el paquete al computador, una vez por entorno. **Importar** lo carga en la memoria, en cada sesión.

## 2. Qué hace `import`
""")

nb.code(r"""
import math

print(math.sqrt(2))
print(type(math))
""")

nb.md(r"""
La línea `import math` hace tres cosas:

1. **Busca** el módulo: primero entre los ya cargados y los incorporados a Python, y luego en las carpetas de `sys.path`.
2. **Lo ejecuta una sola vez** y lo guarda en memoria. Si lo importa de nuevo, Python reutiliza el que ya cargó.
3. **Crea una variable**, `math`, que apunta al módulo.

El punto de `math.sqrt` significa «la función `sqrt` que está **dentro de** `math`». Ese prefijo evita choques: `math.sqrt` y `numpy.sqrt` conviven sin confundirse.

### Qué hace `as`

`as` cambia el nombre de esa variable. `import numpy as np` carga NumPy y lo llama `np`. No crea una copia ni carga una versión reducida: es el mismo paquete con un nombre más corto.
""")

nb.code(r"""
import numpy as np

print(np.sqrt(2))
print(np.__name__)          # el nombre real del paquete no cambia
print("np" in globals())    # existe la variable np...
print("numpy" in globals()) # ...pero no una variable llamada numpy
""")

nb.md(r"""
Por eso, después de `import numpy as np`, escribir `numpy.sqrt(2)` da `NameError`: el único nombre disponible es `np`.

### Por qué se abrevia

- **Se escribe muchas veces.** En un análisis, el nombre del paquete aparece en casi todas las líneas. `np.mean(np.log(x))` se lee mejor que `numpy.mean(numpy.log(x))`.
- **Conserva el origen.** El prefijo `np.` sigue indicando de dónde viene cada función.
- **Es una convención compartida.** Python aceptaría `import numpy as banano`, pero la documentación, los foros y los libros usan `np`. Con el alias habitual, cualquiera entiende su código y los ejemplos se pueden copiar sin cambios.

Estos son los alias habituales de los paquetes de esta sección:

| Importación | Para qué |
| --- | --- |
| `import numpy as np` | Cálculo con arreglos |
| `import pandas as pd` | Tablas de datos |
| `import matplotlib.pyplot as plt` | Gráficos |
| `import seaborn as sns` | Gráficos estadísticos |
| `import geopandas as gpd` | Datos vectoriales |
| `import xarray as xr` | Datos climáticos en varias dimensiones |
| `import statsmodels.formula.api as smf` | Modelos estadísticos con fórmulas |

Si un nombre ya es corto o se usa pocas veces (`math`, `json`, `rasterio`), no lo abrevie. Tampoco invente alias: `import pandas as p` obliga a quien lee a buscar qué es `p`.

### Las formas de importar

| Forma | Cómo se usa | Cuándo |
| --- | --- | --- |
| `import math` | `math.sqrt(2)` | Nombre corto o uso ocasional |
| `import numpy as np` | `np.sqrt(2)` | Paquetes con alias habitual |
| `from pathlib import Path` | `Path("datos")` | Necesita una o dos cosas del módulo |
| `from enso import clasificar_enso as clasificar` | `clasificar(1.2)` | El nombre es largo o choca con otro |
| `from numpy import *` | `sqrt(2)` | **Nunca** en un análisis |

La última importa todos los nombres públicos del paquete. Con NumPy son cerca de 500, y diez de ellos reemplazan funciones de Python, como `sum`, `max` y `round`. Este ejemplo muestra el efecto con una sola:
""")

nb.code(r"""
print("sum de Python:", sum(range(5), -1))      # 0+1+2+3+4, empezando en -1

from numpy import sum                           # lo mismo que haría «from numpy import *»
print("sum de NumPy: ", sum(range(5), -1))      # aquí -1 significa «último eje»

del sum                                         # borra el nombre importado: vuelve el sum de Python
print("de nuevo Python:", sum(range(5), -1))
""")

nb.md(r"""
La misma línea da 9 o 10 según cuál `sum` esté activo, y no aparece ningún error. Con `np.sum` la diferencia estaría a la vista.

:::{warning} Error frecuente: ponerle a su archivo el nombre de un paquete
Si guarda su script como `numpy.py` o `random.py`, `import numpy` puede cargar **su archivo** en lugar del paquete, porque Python busca antes en la carpeta del script. Suele verse como `AttributeError: module 'numpy' has no attribute ...`. Cambie el nombre del archivo y reinicie la sesión.
:::

## 3. Instalar paquetes

Si el paquete no está instalado, `import` falla con `ModuleNotFoundError`:
""")

nb.code(r"""
try:
    import paquete_que_no_existe
except ModuleNotFoundError as error:
    print(type(error).__name__, "→", error)
""")

nb.md(r"""
El instalador estándar es `pip`. Dónde se escribe la orden depende de dónde esté trabajando:

| Dónde | Orden |
| --- | --- |
| Celda de Colab o Jupyter | `%pip install geopandas` |
| Terminal | `python -m pip install geopandas` |
| Terminal, con conda | `conda install -c conda-forge geopandas` |
| Terminal, con [uv](https://docs.astral.sh/uv/) | `uv pip install geopandas` |

`%pip` instala en el Python que usa el cuaderno; `python -m pip`, en el que responde a `python` en la terminal. Un `pip` a secas puede pertenecer a otro Python: es la causa más común de «lo instalé, pero no lo encuentra».

Colab ya trae NumPy, pandas y Matplotlib, entre muchos otros. Lo que usted instale allí dura hasta que termine la sesión.

:::{note} El nombre de instalación puede ser distinto
Algunos paquetes se instalan con un nombre y se importan con otro: `scikit-learn` se importa como `sklearn`, `pillow` como `PIL`, `beautifulsoup4` como `bs4` y `pyyaml` como `yaml`. Confirme el nombre en la documentación antes de instalar: hay paquetes maliciosos con nombres parecidos a los conocidos.
:::

### Un entorno por proyecto y versiones anotadas

Dos proyectos pueden necesitar versiones distintas del mismo paquete. Un **entorno virtual** es una carpeta con su propio Python y sus propios paquetes, separada de las demás. En la terminal, dentro de la carpeta del proyecto:

```bash
python -m venv .venv                    # crear el entorno (una vez)
source .venv/bin/activate               # activarlo en macOS y Linux
.venv\Scripts\activate                  # activarlo en Windows
python -m pip install numpy pandas      # instalar dentro del entorno
python -m pip freeze > requirements.txt # anotar las versiones exactas
python -m pip install -r requirements.txt  # recrearlo en otro computador
```

El capítulo [Python y Jupyter en VS Code](../vscode/04-python-jupyter.md) muestra cómo hacerlo desde el editor. Para saber qué versión está usando:
""")

nb.code(r"""
from importlib.metadata import version

for paquete in ["numpy", "pandas", "matplotlib"]:
    print(f"{paquete}=={version(paquete)}")
""")

nb.md(r"""
:::{warning} No instale paquetes dentro de un script compartido
Un script que instala modifica el computador de quien lo ejecuta y puede cambiar versiones de otros proyectos. Anote los paquetes en `requirements.txt`. En un cuaderno para Colab sí es aceptable una celda `%pip install` al comienzo, porque la máquina es temporal.
:::

## 4. Cómo pedir ayuda

Empiece por la ayuda que ya tiene en la sesión: corresponde exactamente a la versión instalada.

| Orden | Qué muestra | Dónde funciona |
| --- | --- | --- |
| `help(round)` | La documentación completa | En todas partes |
| `round?` | La misma ayuda, más compacta | Jupyter y Colab |
| `clasificar??` | El código fuente, si está en Python | Jupyter y Colab |
| `dir(objeto)` | Los nombres que contiene el objeto | En todas partes |
| `np.*mean*?` | Los nombres que contienen «mean» | Jupyter y Colab |
| {kbd}`Tab` después de `np.` | Lista para autocompletar | Jupyter, Colab y editores |
| {kbd}`Shift+Tab` dentro de los paréntesis | Los argumentos de la función | Jupyter |
""")

nb.code(r"""
help(math.isclose)
""")

nb.md(r"""
La primera línea es la **firma**, y enseña a usar la función:

- `a, b` no tienen valor por defecto: son obligatorios.
- `rel_tol=1e-09` tiene valor por defecto: es opcional.
- Lo que va después de `*` debe escribirse con su nombre: `math.isclose(a, b, abs_tol=0.01)`.
- Una `/` en otras firmas indica lo contrario: lo que va antes se escribe sin nombre.

Cuando no recuerde cómo se llama algo, busque en la lista de nombres:
""")

nb.code(r"""
print([nombre for nombre in dir(np) if "mean" in nombre])
print([nombre for nombre in dir(str) if nombre.startswith("is")])
""")

nb.md(r"""
### Cuando algo falla

1. **Lea la última línea del error**: dice el tipo y el motivo. Luego suba hasta encontrar la línea de **su** código.
2. **Revise los datos que entraron**: `type(x)`, `len(x)` o `x.shape`. Muchos errores vienen de un tipo inesperado.
3. **Consulte la documentación oficial** del paquete, en la versión que tiene instalada.
4. **Busque el mensaje** sin las partes propias de su caso, como rutas y nombres de archivo.
5. **Pregunte con un ejemplo mínimo**: pocas líneas, con datos inventados, que otra persona pueda ejecutar y que produzcan el mismo error. Agregue qué esperaba, el error completo y las versiones. Al reducir el caso, muchas veces aparece la causa.

Los asistentes de IA explican bien un error si les da esa misma información. Verifique lo que propongan: pueden inventar argumentos o usar funciones retiradas. `help()` lo confirma en segundos. No pegue claves ni datos personales.

| Error | Suele significar |
| --- | --- |
| `ModuleNotFoundError` | El paquete no está instalado en este entorno, o el nombre está mal escrito |
| `NameError` | La variable no existe: falta ejecutar una celda o hacer el `import` |
| `AttributeError` | Ese objeto no tiene esa función, o un archivo suyo tapa al paquete |
| `TypeError` | Tipo equivocado, o faltan o sobran argumentos |
| `FileNotFoundError` | La ruta no existe desde la carpeta actual (sección 7) |

## 5. Anotar el código

Hay cuatro formas de anotar, y cada una responde a una pregunta distinta:

| Anotación | Sintaxis | Responde |
| --- | --- | --- |
| Comentario | `# texto` | ¿**Por qué** se hizo así? |
| *Docstring* | `'''texto'''` o `\"\"\"texto\"\"\"` al inicio de la función | ¿Cómo se **usa**? |
| Anotación de tipo | `oni: float` | ¿Qué **recibe** y qué **devuelve**? |
| Celda de texto | Markdown | ¿Qué se busca y qué **significa** el resultado? |

Python ignora los comentarios. Los buenos explican lo que el código no puede decir: una decisión, una unidad, una fuente o una rareza de los datos.

| Evite | Prefiera |
| --- | --- |
| `x = x / 1000  # divide por 1000` | `lluvia_m = lluvia_mm / 1000  # mm → m, para multiplicar por m²` |
| `# filtra los datos` | `# Se excluye 2019: la serie solo tiene seis meses` |
| `# código viejo, no borrar` | Borrarlo: Git guarda la versión anterior |
| `# arreglar` | `# TODO: usar la serie del IDEAM cuando esté completa` |

Para comentar varias líneas a la vez, selecciónelas y pulse {kbd}`Ctrl+/` ({kbd}`Cmd+/` en Mac).

El *docstring* y los tipos tienen una ventaja sobre el comentario: **`help()` los muestra**. Al escribirlos, está creando la ayuda de sus propias funciones.
""".replace(r'\"', '"'))

nb.code(r'''
def volumen_lluvia(area_km2: float, lluvia_mm: float) -> float:
    """Calcula el volumen de agua que cae sobre una cuenca.

    Parámetros
    ----------
    area_km2 : área de la cuenca, en kilómetros cuadrados.
    lluvia_mm : lámina de lluvia, en milímetros.

    Devuelve
    --------
    Volumen en metros cúbicos.

    Ejemplo
    -------
    >>> volumen_lluvia(25, 40)
    1000000.0
    """
    # 1 mm sobre 1 km² son 1000 m³: el factor evita convertir dos veces.
    return area_km2 * lluvia_mm * 1000.0


help(volumen_lluvia)
''')

nb.md(r"""
:::{warning} Los tipos no se verifican al ejecutar
Las anotaciones documentan y ayudan al editor, pero Python no las impone. `volumen_lluvia("25", 2)` falla solo al llegar a la multiplicación por `1000.0`, no al recibir un texto. Para revisarlas antes de ejecutar existen herramientas como [mypy](https://mypy.readthedocs.io/) o Pylance, en VS Code.
:::

## 6. Guía de estilo

El estilo no cambia el resultado, sino el esfuerzo de leerlo. La referencia es [PEP 8](https://peps.python.org/pep-0008/), la guía oficial de Python. Con esto basta para empezar:

| Recomendado | Evitar |
| --- | --- |
| `lluvia_anual` en variables y funciones | `LluviaAnual`, `lluviaAnual`, `x2` |
| `UMBRAL_ONI = 0.5` en constantes | Un `0.5` suelto y sin explicación |
| `class Estacion` en clases | `class estacion` |
| `x = 5`, `a + b` | `x=5`, `a+b` |
| `round(x, ndigits=1)` (sin espacios en los argumentos) | `round( x,ndigits = 1 )` |
| Cuatro espacios de sangría | Tabuladores, o mezclarlos con espacios |
| Líneas de hasta 79 caracteres (99 si el equipo lo acuerda) | Líneas que obligan a desplazarse |
| `if dato is None:` | `if dato == None:` |
| `if es_capital:` | `if es_capital == True:` |
| `Path("datos") / "oni.csv"` | `"C:/Users/yo/Escritorio/oni.csv"` |
| Nombres que Python no use ya, como `valores` | `list`, `sum` o `max` como variables: tapan las funciones de Python |

Puede usar tildes y `ñ` en los nombres (`año = 2025`), pero muchos equipos las evitan para facilitar la escritura en otros teclados. En comentarios y textos, escriba con todas las tildes.

### El orden de los `import`

Van al comienzo del archivo, uno por línea y en tres grupos separados por una línea en blanco: biblioteca estándar, paquetes de terceros y módulos propios.

```python
import json
from pathlib import Path

import numpy as np
import pandas as pd

import enso
```

Así, quien abre el archivo ve de inmediato qué necesita para ejecutarlo.

### Deje que una herramienta lo revise

No hace falta memorizar la guía. [Ruff](https://docs.astral.sh/ruff/) señala problemas y da formato. Suponga un archivo `borrador.py` como este:

```python
import os
import numpy as np
def promedio( x,y ):
    if x==None: return y
    return np.mean( [x,y] )
```

En la terminal, o en una celda con `!` al comienzo:

```bash
python -m pip install ruff
ruff check --extend-select E borrador.py  # señala problemas; E agrega las reglas de PEP 8
ruff format borrador.py                   # corrige espacios, sangría y líneas en blanco
```

Después de `ruff format`, el archivo queda así:

```python
import os
import numpy as np


def promedio(x, y):
    if x == None:
        return y
    return np.mean([x, y])
```

El formato se arregló solo. El `import os` sobrante y el `== None` siguen ahí: `ruff check` los señala (avisos `F401` y `E711`) y usted decide cómo corregirlos. El capítulo [Python y Jupyter en VS Code](../vscode/04-python-jupyter.md) trata la revisión del código desde el editor.

## 7. La terminal mínima para Python

Instalar paquetes, activar entornos y ejecutar scripts se hace en la **terminal**. Para empezar bastan estas órdenes:

| Orden | Qué hace | En Windows (PowerShell) |
| --- | --- | --- |
| `pwd` | Muestra la carpeta actual | Igual |
| `ls` | Lista su contenido | Igual |
| `cd proyecto` | Entra a la carpeta `proyecto` (*change directory*) | Igual |
| `cd ..` | Sube un nivel | Igual |
| `cd ~` | Va a su carpeta personal | Igual |
| `mkdir datos` | Crea una carpeta | Igual |
| `python analisis.py` | Ejecuta un script | `python` o `py` |

Si una carpeta tiene espacios, escriba la ruta entre comillas: `cd "Mis documentos"`. La tecla {kbd}`Tab` completa los nombres y {kbd}`↑` recupera la orden anterior.

`cd` importa porque las **rutas relativas** parten de la carpeta actual. `datos/oni.csv` existe si está parado en la carpeta del proyecto, pero no desde otra. Ese es el origen de la mayoría de los `FileNotFoundError`.

### Órdenes de terminal dentro de un cuaderno

| Prefijo | Qué hace | Ejemplo |
| --- | --- | --- |
| `!` | Ejecuta una línea en una terminal aparte, que se cierra al terminar | `!ls` |
| `%` | Orden «mágica» de Jupyter: actúa sobre el cuaderno | `%cd datos`, `%pip install ruff` |
| `%%bash` | Ejecuta toda la celda en bash | Varias órdenes seguidas |

La diferencia entre `!cd` y `%cd` sorprende a casi todos:
""")

nb.code(r"""
from pathlib import Path

Path("taller").mkdir(exist_ok=True)
inicio = Path.cwd()                  # cwd: current working directory, lo mismo que pwd

!cd taller
print("Después de !cd, ¿cambió la carpeta?", Path.cwd() != inicio)

%cd -q taller
print("Después de %cd, ¿cambió la carpeta?", Path.cwd() != inicio, "→", Path.cwd().name)

%cd -q ..
print("De vuelta al inicio:", Path.cwd() == inicio)
""")

nb.md(r"""
`!cd` cambia de carpeta en una terminal que desaparece enseguida; `%cd` cambia la del cuaderno.

### De la celda al script

Un script es un archivo `.py` que se ejecuta completo, de arriba hacia abajo. Este recibe dos números desde la terminal:
""")

nb.code(r'''
%%writefile taller/volumen.py
"""Calcula el volumen de lluvia sobre una cuenca.

Uso: python volumen.py AREA_KM2 LLUVIA_MM
"""
import sys


def volumen_lluvia(area_km2: float, lluvia_mm: float) -> float:
    """Volumen en metros cúbicos."""
    return area_km2 * lluvia_mm * 1000.0


if __name__ == "__main__":
    area, lluvia = float(sys.argv[1]), float(sys.argv[2])
    print(f"{volumen_lluvia(area, lluvia):,.0f} m³")
''')

nb.code(r"""
!cd taller && python volumen.py 25 40
""")

nb.md(r"""
`&&` encadena dos órdenes en la misma terminal, y por eso aquí `cd` sí tiene efecto. Las palabras que siguen al nombre del script llegan en la lista `sys.argv`, siempre como texto.

El bloque `if __name__ == "__main__":` se cumple cuando el archivo se **ejecuta**, no cuando se **importa**. Así, el mismo archivo sirve como programa y como módulo:
""")

nb.code(r"""
%cd -q taller
import volumen                                # no imprime nada: solo carga las funciones
%cd -q ..
print(volumen.volumen_lluvia(10, 5))
""")

nb.md(r"""
Para copiar, mover, buscar y encadenar órdenes con tuberías, siga con [Linux y línea de comandos](../fundamentos/01-linux-linea-comandos.ipynb), que incluye una terminal de práctica.
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Este código falla con `NameError`. Explique por qué y corríjalo sin cambiar la primera línea.

```python
import statistics as st
print(statistics.median([45, 60, 110, 210]))
```
""")
nb.solucion(r"""
# «as st» crea solo el nombre st: la variable statistics no existe.
import statistics as st
print(st.median([45, 60, 110, 210]))
""")

nb.ejercicio(2, r"""
Sin buscar en internet, encuentre en el módulo `math` la función que convierte grados en radianes y lea su ayuda. Luego calcule el seno de 30 grados.

*Pista:* filtre `dir(math)` por los nombres que contienen `"rad"`.
""")
nb.solucion(r"""
print([n for n in dir(math) if "rad" in n])
help(math.radians)
print(round(math.sin(math.radians(30)), 3))
""")

nb.ejercicio(3, r"""
Reescriba esta función con buen estilo: nombres claros, espacios, una constante para el umbral, tipos y *docstring*. Debe dar el mismo resultado.

```python
def F(l):
    # recorre la lista
    n=0
    for i in l:
        if i>50: n=n+1
    return n
```

La función cuenta los días con lluvia superior a 50 mm.
""", inicio="lluvia_diaria = [12, 55.5, 0, 80, 50, 61]\n# Escriba su código aquí\n")
nb.solucion(r'''
UMBRAL_LLUVIA_MM = 50    # valor ilustrativo; ajústelo a la estación


def contar_dias_lluviosos(lluvias_mm: list[float], umbral_mm: float = UMBRAL_LLUVIA_MM) -> int:
    """Cuenta los días con lluvia estrictamente mayor que el umbral."""
    return len([lluvia for lluvia in lluvias_mm if lluvia > umbral_mm])


lluvia_diaria = [12, 55.5, 0, 80, 50, 61]
print(contar_dias_lluviosos(lluvia_diaria))    # el día de 50 mm exactos no cuenta
''')

nb.ejercicio(4, r"""
Ordene estas importaciones según PEP 8, use los alias habituales y quite la que sobra. El código usa `Path`, `json`, `np` y `pd`.

```python
from numpy import *
import pandas, json
import os
from pathlib import Path
```
""")
nb.solucion(r"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

print(Path("oni.csv").suffix, json.dumps({"oni": 0.5}), np.mean([1, 2]), pd.Series([1, 2]).sum())
""")

nb.md(r"""
## Resumen

| Concepto | Recuerde |
| --- | --- |
| `import` | Busca el módulo, lo ejecuta una vez y crea una variable con su nombre. |
| `as` | Cambia ese nombre. `np` y `pd` son convenciones, no reglas de Python. |
| `from x import *` | Evítelo: reemplaza funciones sin avisar. |
| Instalar | Una vez por entorno: `%pip` en el cuaderno, `python -m pip` en la terminal. |
| Ayuda | `help()`, `?` y `dir()`; en un error, empiece por la última línea. |
| Anotar | El comentario dice por qué; el *docstring*, cómo se usa; el tipo, qué entra y qué sale. |
| Estilo | `snake_case`, cuatro espacios, `import` en tres grupos; Ruff revisa el resto. |
| Terminal | Las rutas relativas parten de la carpeta actual; en un cuaderno se cambia con `%cd`, no con `!cd`. |

**Anterior:** [02 Programación](02-programacion.ipynb) · **Siguiente:** [03 NumPy](03-numpy.ipynb).

## Para profundizar

- Python Software Foundation. *El tutorial de Python*, capítulos 6 (módulos) y 12 (entornos virtuales y paquetes). <https://docs.python.org/es/3/tutorial/>
- van Rossum, G., Warsaw, B. y Coghlan, N. *PEP 8: Style Guide for Python Code*. <https://peps.python.org/pep-0008/>
- Goodger, D. y van Rossum, G. *PEP 257: Docstring Conventions*. <https://peps.python.org/pep-0257/>
- Python Packaging Authority. *Python Packaging User Guide*. <https://packaging.python.org/>
- Stack Overflow. *How to create a Minimal, Reproducible Example*. <https://stackoverflow.com/help/minimal-reproducible-example>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
