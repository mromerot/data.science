from nb import Cuaderno

nb = Cuaderno("python/02-programacion.ipynb", "Programación: control de flujo, funciones, errores y archivos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- tomar decisiones con `if`, `elif` y `else`;
- repetir tareas con `for` y `while`, y escribir comprensiones de listas;
- escribir funciones documentadas, con valores por defecto y anotaciones de tipo;
- manejar errores con `try` y `except`;
- leer y escribir archivos con `pathlib` y organizar el código en módulos.
:::

Equivale al capítulo [Programación en R](https://mromerot.github.io/curso-de-r/01-programacion.html) del Curso de R. El hilo conductor es el **Índice Oceánico de El Niño (ONI)** de la NOAA: la anomalía de temperatura del mar en la región Niño 3.4 del Pacífico, en promedios móviles de tres meses. En Colombia, El Niño suele traer menos lluvia y más incendios forestales, y La Niña, más lluvias e inundaciones.
""")

nb.code(r"""
# Las 12 últimas temporadas del ONI (°C), descargadas de la NOAA el 12 de diciembre de 2026
# https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt
temporadas = ["OND 2025", "NDJ 2025", "DJF 2026", "JFM 2026", "FMA 2026", "MAM 2026",
              "AMJ 2026", "MJJ 2026", "JJA 2026", "JAS 2026", "ASO 2026", "SON 2026"]
oni = [-0.61, -0.60, -0.39, -0.21, 0.11, 0.46, 0.95, 1.39, 1.80, 2.16, 2.51, 2.73]
""")

nb.md(r"""
## 1. Condicionales

La NOAA clasifica cada temporada así: **El Niño** si ONI ≥ +0,5 °C, **La Niña** si ONI ≤ −0,5 °C, y **neutral** en otro caso. Un *episodio* exige además que el umbral se mantenga cinco temporadas seguidas; eso lo veremos en el ejercicio 4.

Python evalúa las condiciones en orden y ejecuta solo el primer bloque que se cumple. La **sangría** (cuatro espacios) marca qué código pertenece a cada bloque.
""")

nb.code(r"""
valor = oni[-1]
if valor >= 0.5:
    fase = "El Niño"
elif valor <= -0.5:
    fase = "La Niña"
else:
    fase = "Neutral"
print(f"{temporadas[-1]}: ONI = {valor:+.2f} → {fase}")
""")

nb.code(r"""
# Expresión condicional en una línea: útil para casos de dos opciones
estado = "por encima" if valor > 0 else "por debajo"
print(f"La temperatura del Pacífico está {estado} de lo normal.")
""")

nb.md(r"""
## 2. Bucles

`for` recorre los elementos de una colección. Tres funciones lo hacen más claro:

- `range(n)` genera los números 0, 1, …, n−1;
- `enumerate(lista)` da la posición y el valor;
- `zip(a, b)` recorre dos listas en paralelo.
""")

nb.code(r"""
for temporada, valor in zip(temporadas, oni):
    marca = "▲" if valor >= 0.5 else ("▼" if valor <= -0.5 else "·")
    print(f"{temporada}  {valor:+.2f}  {marca}")
""")

nb.code(r"""
# while repite mientras se cumpla la condición. break sale del bucle.
# ¿En qué temporada se cruzó por primera vez el umbral de El Niño fuerte (1.5 °C)?
i = 0
while i < len(oni):
    if oni[i] >= 1.5:
        print("Primera temporada con ONI ≥ 1.5:", temporadas[i])
        break
    i += 1
""")

nb.md(r"""
## 3. Comprensiones

Una **comprensión** construye una lista (o un diccionario, o un conjunto) en una línea: `[expresión for x in colección if condición]`. Es más corta y, con frecuencia, más rápida que un bucle con `append`.
""")

nb.code(r"""
positivas = [t for t, v in zip(temporadas, oni) if v > 0]
redondeado = [round(v) for v in oni]
fase_por_temporada = {t: ("El Niño" if v >= 0.5 else "La Niña" if v <= -0.5 else "Neutral")
                      for t, v in zip(temporadas, oni)}
print(positivas)
print(redondeado)
print(fase_por_temporada["DJF 2026"])
""")

nb.md(r"""
:::{tip} Consejo: legibilidad primero
Si una comprensión necesita más de una condición o no cabe en una línea, escriba un bucle normal. El código se lee muchas más veces de las que se escribe.
:::

## 4. Funciones

Una función agrupa código que se reutiliza. Una buena función:

- hace **una sola tarea**;
- tiene un nombre que es un verbo;
- trae un ***docstring*** que explica qué recibe y qué devuelve;
- lleva **anotaciones de tipo**, que no cambian cómo se ejecuta pero documentan y ayudan al editor.
""")

nb.code(r'''
def clasificar_enso(oni: float, umbral: float = 0.5) -> str:
    """Clasifica una temporada según el ONI.

    Parámetros
    ----------
    oni : anomalía de temperatura en Niño 3.4 (°C).
    umbral : valor absoluto a partir del cual hay El Niño o La Niña (0.5 por defecto, criterio NOAA).

    Devuelve
    --------
    "El Niño", "La Niña" o "Neutral".
    """
    if oni >= umbral:
        return "El Niño"
    if oni <= -umbral:
        return "La Niña"
    return "Neutral"


print(clasificar_enso(2.73))
print(clasificar_enso(-0.61))
print(clasificar_enso(0.46, umbral=0.4))   # argumento con nombre
''')

nb.code(r'''
def intensidad(oni: float) -> str:
    """Intensidad según el valor absoluto del ONI (categorías de uso común en la NOAA)."""
    a = abs(oni)
    if a < 0.5:
        return "neutral"
    elif a < 1.0:
        return "débil"
    elif a < 1.5:
        return "moderado"
    elif a < 2.0:
        return "fuerte"
    return "muy fuerte"


def resumen(valores: list[float]) -> tuple[float, float, float]:
    """Devuelve mínimo, promedio y máximo (una función puede devolver varios valores en una tupla)."""
    return min(valores), sum(valores) / len(valores), max(valores)


minimo, promedio, maximo = resumen(oni)
print(f"Mín {minimo:+.2f} | prom {promedio:+.2f} | máx {maximo:+.2f} ({intensidad(maximo)})")
''')

nb.code(r"""
# Las funciones son objetos: se pueden pasar a otras funciones.
# sorted con key= ordena según el resultado de una función (aquí una función anónima, lambda).
pares = list(zip(temporadas, oni))
print(sorted(pares, key=lambda par: abs(par[1]), reverse=True)[:3])
""")

nb.md(r"""
:::{warning} Error frecuente: valores por defecto mutables
No use una lista o un diccionario como valor por defecto (`def f(x, acumulado=[])`). Ese valor se crea **una sola vez**, al definir la función, y se comparte entre llamadas. Use `None` y créelo dentro de la función.
:::

Para comprobar que una función hace lo que debe, `assert` detiene el programa si una condición es falsa. Es la forma más simple de prueba; en el cuaderno 13 veremos `pytest`.
""")

nb.code(r"""
assert clasificar_enso(0.5) == "El Niño"
assert clasificar_enso(-0.5) == "La Niña"
assert clasificar_enso(0.0) == "Neutral"
assert intensidad(2.73) == "muy fuerte"
print("Todas las pruebas pasaron.")
""")

nb.md(r"""
## 5. Errores y excepciones

Cuando algo falla, Python **lanza una excepción** con un tipo (`ValueError`, `KeyError`, `FileNotFoundError`…) y un *traceback*. El *traceback* se lee **de abajo hacia arriba**: la última línea dice qué pasó y las anteriores, dónde.

Con `try` y `except` se atrapa un error esperado; con `raise` se lanza uno propio. Atrape solo los errores que sabe manejar: un `except:` sin tipo esconde fallos reales.
""")

nb.code(r"""
datos_crudos = ["2.73", "2.51", "s/d", "2.16", ""]

valores = []
for texto in datos_crudos:
    try:
        valores.append(float(texto))
    except ValueError:
        print(f"Valor no numérico ignorado: {texto!r}")
print(valores)
""")

nb.code(r'''
def validar_oni(valor: float) -> float:
    """Lanza ValueError si el valor está fuera del rango físico razonable del ONI."""
    if not -4 <= valor <= 4:
        raise ValueError(f"ONI fuera de rango: {valor}")
    return valor


try:
    validar_oni(27.4)   # alguien pasó la temperatura total, no la anomalía
except ValueError as error:
    print("Error:", error)
''')

nb.md(r"""
## 6. Archivos con `pathlib`

`pathlib.Path` representa rutas de forma independiente del sistema operativo: la barra `/` une partes de una ruta. Para archivos CSV sencillos basta el módulo `csv`. Para análisis de datos usaremos pandas desde el cuaderno 04.
""")

nb.code(r"""
from pathlib import Path
import csv

carpeta = Path("datos")
carpeta.mkdir(exist_ok=True)
archivo = carpeta / "oni_reciente.csv"

with archivo.open("w", newline="", encoding="utf-8") as f:   # with cierra el archivo al terminar
    escritor = csv.writer(f)
    escritor.writerow(["temporada", "oni", "fase"])
    for t, v in zip(temporadas, oni):
        escritor.writerow([t, v, clasificar_enso(v)])

print(archivo, "existe:", archivo.exists())
print(archivo.read_text(encoding="utf-8")[:120])
""")

nb.code(r"""
with archivo.open(encoding="utf-8") as f:
    filas = list(csv.DictReader(f))      # cada fila es un diccionario
print(filas[0])
print(sorted(p.name for p in carpeta.glob("*.csv")))
""")

nb.md(r"""
## 7. Módulos

Un **módulo** es un archivo `.py`. Cuando las funciones de un cuaderno se usan en otros, se mueven a un módulo y se importan. Así el cuaderno queda corto y las funciones, en un solo lugar.

En Jupyter, el comando mágico `%%writefile` escribe la celda en un archivo.
""")

nb.code(r'''
%%writefile enso.py
"""Funciones para clasificar el ENSO a partir del ONI."""


def clasificar_enso(oni: float, umbral: float = 0.5) -> str:
    """Devuelve "El Niño", "La Niña" o "Neutral"."""
    if oni >= umbral:
        return "El Niño"
    if oni <= -umbral:
        return "La Niña"
    return "Neutral"
''')

nb.code(r"""
import importlib
import enso
importlib.reload(enso)            # recarga si se editó el archivo en esta sesión

from enso import clasificar_enso as clasificar
print(enso.clasificar_enso(1.2), clasificar(-1.0))
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Escriba una función `contar_fases(valores)` que reciba una lista de ONI y devuelva un diccionario con cuántas temporadas hay de cada fase, por ejemplo `{"El Niño": 7, "La Niña": 2, "Neutral": 3}`. Úsela con la lista `oni`.
""")
nb.solucion(r'''
def contar_fases(valores: list[float]) -> dict[str, int]:
    """Cuenta cuántas temporadas hay en cada fase del ENSO."""
    conteo = {"El Niño": 0, "La Niña": 0, "Neutral": 0}
    for v in valores:
        conteo[clasificar_enso(v)] += 1
    return conteo


print(contar_fases(oni))
''')

nb.ejercicio(2, r"""
Reescriba este bucle como una comprensión de diccionario que asocie cada temporada con su intensidad, solo para las temporadas con ONI positivo:

```python
resultado = {}
for t, v in zip(temporadas, oni):
    if v > 0:
        resultado[t] = intensidad(v)
```
""")
nb.solucion(r"""
resultado = {t: intensidad(v) for t, v in zip(temporadas, oni) if v > 0}
resultado
""")

nb.ejercicio(3, r"""
Escriba `leer_oni(ruta)`, que lea el CSV de la sección 6 y devuelva una lista de tuplas `(temporada, oni)` con el ONI como `float`. Si el archivo no existe, la función debe imprimir un mensaje claro y devolver una lista vacía.
""")
nb.solucion(r'''
def leer_oni(ruta) -> list[tuple[str, float]]:
    """Lee un CSV con columnas temporada y oni."""
    try:
        with Path(ruta).open(encoding="utf-8") as f:
            return [(fila["temporada"], float(fila["oni"])) for fila in csv.DictReader(f)]
    except FileNotFoundError:
        print(f"No existe el archivo: {ruta}")
        return []


print(leer_oni("datos/oni_reciente.csv")[-2:])
print(leer_oni("datos/no_existe.csv"))
''')

nb.ejercicio(4, r"""
**Reto.** Para la NOAA, un **episodio** de El Niño requiere al menos **cinco temporadas consecutivas** con ONI ≥ 0,5. Escriba `hay_episodio(valores, umbral=0.5, minimo=5)`, que devuelva `True` si la lista contiene una racha así. ¿Hay un episodio de El Niño en la lista `oni`? ¿Y uno de La Niña? (Para La Niña puede pasar los valores con el signo cambiado.)
""")
nb.solucion(r'''
def hay_episodio(valores: list[float], umbral: float = 0.5, minimo: int = 5) -> bool:
    """True si hay al menos `minimo` valores seguidos >= umbral."""
    racha = 0
    for v in valores:
        racha = racha + 1 if v >= umbral else 0
        if racha >= minimo:
            return True
    return False


print("Episodio de El Niño:", hay_episodio(oni))
print("Episodio de La Niña:", hay_episodio([-v for v in oni]))
''')

nb.md(r"""
## Resumen

| Concepto | Recuerde |
| --- | --- |
| `if`, `elif`, `else` | Se ejecuta solo el primer bloque verdadero; la sangría marca los bloques. |
| `for`, `while` | `enumerate` y `zip` evitan manejar índices a mano; `break` sale del bucle. |
| Comprensiones | `[f(x) for x in xs if cond]`; si se complican, use un bucle. |
| Funciones | Una tarea, *docstring*, anotaciones de tipo; nunca listas como valor por defecto. |
| Excepciones | Atrape solo errores esperados y con su tipo; el *traceback* se lee de abajo hacia arriba. |
| Archivos | `pathlib.Path`, `with ... open(...)` y `encoding="utf-8"`. |
| Módulos | Funciones reutilizables en un `.py` que se importa. |

**Anterior:** [01 Fundamentos](01-fundamentos.ipynb) · **Siguiente:** [02.1 Paquetes, ayuda y estilo](02-1-paquetes-ayuda-estilo.ipynb).

## Para profundizar

- Python Software Foundation. *El tutorial de Python*, capítulos 4 (control de flujo), 8 (errores) y 6 (módulos). <https://docs.python.org/es/3/tutorial/>
- NOAA Climate Prediction Center. *Cold & warm episodes by season* (definición del ONI). <https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
