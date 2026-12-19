from nb import Cuaderno

nb = Cuaderno("python/03-numpy.ipynb", "NumPy: cálculo con arreglos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar por qué NumPy es la base de pandas, xarray y casi todo el Python científico;
- crear arreglos y conocer su forma (`shape`) y su tipo (`dtype`);
- reemplazar bucles por **operaciones vectorizadas**;
- filtrar con **máscaras booleanas** y combinar arreglos de distinta forma con ***broadcasting***;
- generar números aleatorios reproducibles.
:::

Usaremos la serie completa del **ONI**, de 1950 a hoy: más de 900 temporadas. Con ella veremos cómo ha cambiado la frecuencia de El Niño y La Niña.
""")

nb.md(r"""
## 1. ¿Por qué NumPy?

Una lista de Python puede contener objetos de cualquier tipo, cada uno guardado por separado en memoria. Un **arreglo de NumPy** guarda números de un solo tipo en un bloque continuo, y sus operaciones corren en código compilado. La diferencia de velocidad es de decenas de veces o más.
""")

nb.code(r"""
import numpy as np

n = 1_000_000
lista = list(range(n))
arreglo = np.arange(n)

%timeit [x * 2 for x in lista]
%timeit arreglo * 2
""")

nb.md(r"""
## 2. Crear arreglos
""")

nb.code(r"""
a = np.array([1.5, 2.0, 3.5])
print(a, a.dtype, a.shape, a.ndim)

print(np.arange(0, 1, 0.25))          # como range, pero acepta decimales
print(np.linspace(0, 1, 5))           # 5 valores equiespaciados entre 0 y 1, inclusive
print(np.zeros((2, 3)))               # matriz 2 × 3 de ceros
print(np.arange(12).reshape(3, 4))    # cambiar la forma: 3 filas × 4 columnas
""")

nb.md(r"""
## 3. Leer la serie del ONI

El archivo de la NOAA es texto con cuatro columnas: temporada (`DJF`, `JFM`…), año, temperatura total y anomalía (`ANOM`, el ONI). NumPy lee texto con `np.loadtxt`. Tomaremos solo las columnas numéricas: año y anomalía.
""")

nb.code(r"""
import io
import urllib.request

URL = "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"
texto = urllib.request.urlopen(URL, timeout=60).read().decode()
print(texto[:120])

datos = np.loadtxt(io.StringIO(texto), skiprows=1, usecols=(1, 3))
anio = datos[:, 0].astype(int)
oni = datos[:, 1]
print(datos.shape, oni.dtype)
print("Primera temporada:", anio[0], "· última:", anio[-1], "· valores:", oni.size)
""")

nb.md(r"""
Las temporadas son promedios móviles de tres meses: `DJF` es diciembre-enero-febrero, `JFM` es enero-febrero-marzo, y así hasta `NDJ`. Hay 12 por año. El último año está incompleto porque el archivo se actualiza cada mes.

## 4. Operaciones vectorizadas y agregaciones

Las operaciones aritméticas y las funciones de NumPy (*ufuncs*: `np.abs`, `np.sqrt`, `np.exp`…) se aplican **a todo el arreglo a la vez**, sin bucles.
""")

nb.code(r"""
print(f"Media {oni.mean():+.3f} °C | desviación {oni.std():.3f} | mín {oni.min():+.2f} | máx {oni.max():+.2f}")

i_max = oni.argmax()                    # posición del máximo
print("Máximo ONI de la serie:", oni[i_max], "en", anio[i_max])

intensidad = np.abs(oni)                # valor absoluto elemento a elemento
print("Promedio de |ONI|:", intensidad.mean().round(3))
""")

nb.md(r"""
## 5. Máscaras booleanas

Una comparación sobre un arreglo devuelve un **arreglo de `True` y `False`**, llamado máscara, que sirve para filtrar. Para combinar condiciones se usan `&` (y), `|` (o) y `~` (no), **con paréntesis**.
""")

nb.code(r"""
nino = oni >= 0.5
nina = oni <= -0.5
neutral = ~(nino | nina)

print(nino[:6])
print(f"El Niño: {nino.sum()} temporadas ({nino.mean():.1%})")      # True cuenta como 1
print(f"La Niña: {nina.sum()} temporadas ({nina.mean():.1%})")
print(f"Neutral: {neutral.sum()} temporadas ({neutral.mean():.1%})")

fuertes = oni[oni >= 1.5]                # filtrar con la máscara
print("Temporadas con El Niño fuerte o más:", fuertes.size)
""")

nb.code(r"""
# np.where(condición, si_verdadero, si_falso): una clasificación vectorizada
fase = np.where(nino, "El Niño", np.where(nina, "La Niña", "Neutral"))
valores, conteos = np.unique(fase, return_counts=True)
dict(zip(valores.tolist(), conteos.tolist()))
""")

nb.md(r"""
:::{warning} Error frecuente: `and` y `or` con arreglos
`(oni > 0) and (oni < 1)` produce `ValueError: The truth value of an array... is ambiguous`. Con arreglos use `&` y `|`, y ponga cada comparación entre paréntesis: `(oni > 0) & (oni < 1)`.
:::

## 6. Matrices, ejes y *broadcasting*

Si ponemos los años completos en una **matriz años × temporadas**, cada fila es un año y cada columna una temporada. El argumento `axis` indica en qué dirección se agrega:

- `axis=0` recorre las filas y da un valor por columna (por temporada);
- `axis=1` recorre las columnas y da un valor por fila (por año).
""")

nb.code(r"""
anios, cuentas = np.unique(anio, return_counts=True)
completos = anios[cuentas == 12]              # solo años con sus 12 temporadas
mascara = np.isin(anio, completos)
matriz = oni[mascara].reshape(-1, 12)        # -1: NumPy calcula el número de filas
print("Forma:", matriz.shape, "· años", completos[0], "a", completos[-1])

estaciones = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
por_temporada = np.abs(matriz).mean(axis=0)  # un valor por columna
print("Temporada con ENSO más intenso en promedio:", estaciones[por_temporada.argmax()])

maximo_anual = matriz.max(axis=1)            # un valor por fila
print("Años con ONI máximo ≥ 2:", completos[maximo_anual >= 2].tolist())
""")

nb.md(r"""
El ***broadcasting*** permite operar arreglos de formas distintas: NumPy «estira» el más pequeño sin copiarlo. Por ejemplo, para restarle a cada temporada su promedio histórico, una matriz `(años, 12)` menos un vector `(12,)` se resta fila por fila.
""")

nb.code(r"""
promedio_temporada = matriz.mean(axis=0)          # forma (12,)
desviacion = matriz - promedio_temporada          # (años, 12) - (12,) → (años, 12)
print(matriz.shape, promedio_temporada.shape, desviacion.shape)
print("Media de cada columna después de restar:", desviacion.mean(axis=0).round(10)[:4])
""")

nb.md(r"""
:::{tip} Consejo: la regla del *broadcasting*
NumPy compara las formas **desde la derecha**. Dos dimensiones son compatibles si son iguales o si una vale 1. `(76, 12)` y `(12,)` son compatibles; `(76, 12)` y `(76,)` no lo son. Para restar un valor por fila, use `vector[:, np.newaxis]`, que tiene forma `(76, 1)`.
:::

## 7. ¿Cambió la frecuencia de El Niño? Promedios por década
""")

nb.code(r"""
decada = (anio // 10) * 10
for d in np.unique(decada):
    m = decada == d
    print(f"{d}s: El Niño {nino[m].mean():5.1%} | La Niña {nina[m].mean():5.1%} | n = {m.sum()}")
""")

nb.md(r"""
La década de 2020 está incompleta. Una tabla así **describe** la serie, pero no prueba que haya una tendencia: para eso hace falta estadística (cuaderno 07) y tener en cuenta la autocorrelación de la serie.

## 8. Números aleatorios reproducibles

Use siempre un **generador con semilla**: `np.random.default_rng(semilla)`. Con la misma semilla se obtienen los mismos números, y el análisis se puede repetir.

Ejemplo: un ***bootstrap*** estima la incertidumbre del promedio del ONI. Se toman muchas muestras con reemplazo y se mira cómo varía el promedio.
""")

nb.code(r"""
rng = np.random.default_rng(42)
medias = np.array([rng.choice(oni, size=oni.size, replace=True).mean() for _ in range(2000)])
li, ls = np.percentile(medias, [2.5, 97.5])
print(f"Promedio del ONI: {oni.mean():+.3f} °C (IC 95 % bootstrap: {li:+.3f} a {ls:+.3f})")
""")

nb.md(r"""
:::{note}
Este *bootstrap* supone que las temporadas son independientes, y no lo son: cada temporada comparte dos meses con la siguiente. El intervalo real es más ancho. El ejemplo sirve para aprender la técnica, no para concluir.
:::

## 9. Un primer gráfico

Matplotlib grafica arreglos de NumPy directamente. Veremos visualización a fondo en el cuaderno 06.
""")

nb.code(r"""
import matplotlib.pyplot as plt

t = anio + (np.arange(oni.size) % 12) / 12        # tiempo decimal aproximado
fig, ax = plt.subplots(figsize=(10, 3.5))
ax.fill_between(t, oni, 0, where=oni >= 0, color="#d6604d", lw=0, label="Cálido")
ax.fill_between(t, oni, 0, where=oni < 0, color="#4393c3", lw=0, label="Frío")
for y in (0.5, -0.5):
    ax.axhline(y, color="0.3", lw=0.8, ls="--")
ax.set_title("Índice Oceánico de El Niño (ONI), 1950–2026")
ax.set_ylabel("Anomalía (°C)")
ax.legend(loc="upper left", frameon=False)
fig.text(0.01, -0.02, "Fuente: NOAA CPC, oni.ascii.txt", fontsize=8)
plt.tight_layout()
plt.show()
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Encuentre las **cinco temporadas con el ONI más alto** de toda la serie y muestre su año y valor, de mayor a menor.

*Pista:* `np.argsort` devuelve las posiciones que ordenarían el arreglo.
""")
nb.solucion(r"""
orden = np.argsort(oni)[::-1][:5]      # de mayor a menor
for i in orden:
    print(anio[i], f"{oni[i]:+.2f}")
""")

nb.ejercicio(2, r"""
Con la `matriz` de la sección 6, calcule para cada año el **número de temporadas de La Niña** (ONI ≤ −0,5) y muestre los cinco años con más temporadas de La Niña.
""")
nb.solucion(r"""
nina_por_anio = (matriz <= -0.5).sum(axis=1)
top = np.argsort(nina_por_anio)[::-1][:5]
for i in top:
    print(completos[i], nina_por_anio[i], "temporadas")
""")

nb.ejercicio(3, r"""
Normalice el ONI como **puntaje z**: reste la media y divida por la desviación estándar, sin bucles. Compruebe que el resultado tiene media ≈ 0 y desviación ≈ 1, y cuente cuántas temporadas están a más de 2 desviaciones de la media.
""")
nb.solucion(r"""
z = (oni - oni.mean()) / oni.std()
print(f"media {z.mean():.2e} | desviación {z.std():.3f}")
print("Temporadas con |z| > 2:", int((np.abs(z) > 2).sum()))
""")

nb.ejercicio(4, r"""
**Reto.** Identifique los **episodios de El Niño** con el criterio de la NOAA: rachas de al menos cinco temporadas consecutivas con ONI ≥ 0,5. Muestre cuántos episodios hay y el año de inicio, la duración y el ONI máximo de los cinco más largos.

*Pista:* con `np.diff` sobre la máscara convertida a enteros (con un 0 añadido a cada lado) encontrará dónde empiezan (+1) y terminan (−1) las rachas.
""")
nb.solucion(r"""
m = np.concatenate([[0], nino.astype(int), [0]])
cambios = np.diff(m)
inicios = np.where(cambios == 1)[0]
fines = np.where(cambios == -1)[0]            # posición siguiente al último valor de la racha
duracion = fines - inicios
episodios = [(anio[i], d, oni[i:f].max()) for i, f, d in zip(inicios, fines, duracion) if d >= 5]
print("Episodios de El Niño:", len(episodios))
for a, d, mx in sorted(episodios, key=lambda e: e[1], reverse=True)[:5]:
    print(f"desde {a}: {d} temporadas, máximo {mx:+.2f}")
""")

nb.md(r"""
## Resumen

| Concepto | Recuerde |
| --- | --- |
| Arreglo | Un solo `dtype`, forma `shape`; mucho más rápido que una lista. |
| Vectorización | Opere el arreglo completo; evite los bucles. |
| Máscaras | `arr[cond]`, combinadas con `&`, `\|` y `~` entre paréntesis; `.sum()` y `.mean()` cuentan y dan proporciones. |
| Ejes | `axis=0` da un valor por columna; `axis=1`, uno por fila. |
| *Broadcasting* | Se comparan las formas desde la derecha; son compatibles si son iguales o una es 1. |
| Aleatoriedad | `np.random.default_rng(semilla)` para que el resultado se pueda repetir. |

**Anterior:** [02.1 Paquetes, ayuda y estilo](02-1-paquetes-ayuda-estilo.ipynb) · **Siguiente:** [04 pandas I](04-pandas-leer-limpiar.ipynb).

## Para profundizar

- NumPy. *NumPy: the absolute basics for beginners*. <https://numpy.org/doc/stable/user/absolute_beginners.html>
- Project Pythia. *Intermediate NumPy* y *NumPy broadcasting*. <https://foundations.projectpythia.org/>
- NOAA Climate Prediction Center. *Oceanic Niño Index*. <https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
