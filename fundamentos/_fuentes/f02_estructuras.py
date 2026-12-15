import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "python" / "_fuentes"))
from nb import Cuaderno  # noqa: E402

nb = Cuaderno("fundamentos/02-estructuras-datos.ipynb", "Estructuras de datos y algoritmos")


def interactivo(nombre: str, cuerpo: str = "", args_colab: str = "") -> None:
    """Ilustración interactiva: {anywidget} en la web y una celda equivalente para Colab (oculta en la web)."""
    nb.md(f":::{{anywidget}} interactivos/{nombre}.mjs\n{cuerpo.strip()}\n:::")
    nb._celda("code", f'interactivo("{nombre}"{args_colab})  # En Colab: ejecute para ver la ilustración', tags=["remove-cell"])


nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- elegir entre lista, tupla, diccionario y conjunto según lo que su programa necesita hacer con los datos;
- leer y recorrer documentos JSON anidados, como los que devuelven las API de datos abiertos;
- reconocer la estructura de un GeoJSON (colección, entidades, geometrías y coordenadas) y crearlo o leerlo desde Python;
- usar pilas y colas (`list` y `collections.deque`) para procesar elementos en orden;
- explicar con la notación O grande por qué una búsqueda binaria o un diccionario escalan mejor que un recorrido;
- ordenar y seleccionar los mayores valores con `sorted`, `key` y `heapq`.
:::

Una **estructura de datos** es una forma de organizar valores en la memoria para que ciertas operaciones sean rápidas: buscar, agregar, quitar, recorrer en orden. Un **algoritmo** es la receta paso a paso que hace esas operaciones. Elegir bien la estructura casi siempre importa más que optimizar el código: el mismo programa puede tardar un segundo o una hora según se guarden los datos.

El hilo conductor son los datos abiertos de la UNGRD y el DIVIPOLA del DANE, que se descargan en formato JSON desde [datos.gov.co](https://www.datos.gov.co). Las ilustraciones interactivas se pueden manipular directamente en la página web; en Colab, ejecute la celda que sigue a cada una.
""")

nb._celda("code", r'''
# Solo para Colab: muestra las ilustraciones interactivas del libro dentro del cuaderno.
from IPython.display import HTML, display
import json, uuid

def interactivo(nombre, **datos):
    base = "https://cdn.jsdelivr.net/gh/mromerot/data.science@main/fundamentos/interactivos/"
    uid = "w" + uuid.uuid4().hex[:8]
    display(HTML(f"""<div id="{uid}"></div><script type="module">
    import w from "{base}{nombre}.mjs";
    const d = {json.dumps(datos)};
    w.render({{model: {{get: k => d[k], set() {{}}, on() {{}}, save_changes() {{}}}}, el: document.getElementById("{uid}")}});
    </script>"""))
''', tags=["remove-cell"])

# ---------------------------------------------------------------------------
nb.md(r"""
## 1. Las cuatro colecciones de Python

| Estructura | Ejemplo | Ordenada | Cambia | Duplicados | Se busca por |
| --- | --- | --- | --- | --- | --- |
| `list` | `["Montería", "Neiva"]` | sí | sí | sí | posición |
| `tuple` | `(-75.88, 8.75)` | sí | no | sí | posición |
| `dict` | `{"23001": "Montería"}` | sí (orden de inserción) | sí | claves únicas | clave |
| `set` | `{"Inundación", "Sismo"}` | no | sí | no | pertenencia |

Una **lista** es una fila de casillas numeradas desde 0. Leer la casilla `i` es inmediato, porque Python calcula dónde está; agregar al final también. Pero insertar al principio obliga a correr todos los demás elementos una posición.
""")

nb.code(r"""
eventos = ["Inundación", "Vendaval", "Movimiento en masa", "Incendio forestal"]
print(eventos[0], "|", eventos[-1], "|", eventos[1:3])

eventos.append("Sequía")          # al final: rápido, O(1)
eventos.insert(0, "Sismo")        # al principio: corre todo, O(n)
print(eventos)
""")

nb.md(r"""
Una **tupla** es una lista que no cambia. Sirve para valores que van juntos y no deben modificarse por error, como unas coordenadas, y puede ser clave de un diccionario porque es *inmutable*.
""")

nb.code(r"""
monteria = (-75.881, 8.748)        # (longitud, latitud)
lon, lat = monteria                # desempaquetar
print(f"lon={lon}, lat={lat}")

try:
    monteria[0] = 0
except TypeError as e:
    print("Error esperado:", e)
""")

nb.md(r"""
## 2. Diccionarios y conjuntos: buscar sin recorrer

Un **diccionario** guarda pares *clave → valor*. Internamente es una **tabla hash**: Python transforma la clave en un número (su *hash*) y ese número indica en qué casilla (*cubeta*) guardar el valor. Para buscar, repite el cálculo y va directo a la casilla. Una lista, en cambio, se revisa elemento por elemento hasta encontrar lo buscado.

Elija un municipio y compare cuántas comparaciones necesita cada estructura:
""")

interactivo("lista-vs-diccionario")

nb.md(r"""
El hash de la ilustración es didáctico; el de Python es otro y cambia entre sesiones para las cadenas de texto. Lo que importa es la idea: **el costo de buscar en un diccionario o un conjunto no crece con el tamaño** (en promedio), y en una lista sí.

Comprobémoslo con los 1 122 municipios del DIVIPOLA, que descargamos en JSON desde la API de datos.gov.co. La API de Socrata devuelve como máximo 1 000 filas si no se pide un `$limit` mayor.
""")

nb.code(r"""
import requests

url = "https://www.datos.gov.co/resource/gdxc-w37w.json"
municipios = requests.get(url, params={"$limit": 2000}, timeout=60).json()

print(type(municipios), len(municipios))
print(municipios[0])
""")

nb.code(r"""
import timeit

codigos_lista = [m["cod_mpio"] for m in municipios]
codigos_conj = set(codigos_lista)
nombre_por_codigo = {m["cod_mpio"]: m["nom_mpio"] for m in municipios}

buscado = "99773"   # Cumaribo (Vichada): está al final de la lista
t_lista = timeit.timeit(lambda: buscado in codigos_lista, number=2000)
t_conj = timeit.timeit(lambda: buscado in codigos_conj, number=2000)
print(f"lista: {t_lista*1e6/2000:.1f} µs por búsqueda")
print(f"set:   {t_conj*1e6/2000:.2f} µs por búsqueda  → {t_lista/t_conj:.0f} veces más rápido")
print(nombre_por_codigo[buscado])
""")

nb.md(r"""
Un **conjunto** (`set`) es un diccionario sin valores: solo claves. Además de buscar rápido, hace operaciones de teoría de conjuntos, muy útiles para comparar listas de municipios, eventos o estaciones.
""")

nb.code(r"""
costa = {"Cartagena", "Barranquilla", "Santa Marta", "Riohacha", "Montería"}
con_inundacion = {"Montería", "Barranquilla", "Neiva", "Cali"}

print("En ambos:        ", costa & con_inundacion)
print("Costa sin reporte:", costa - con_inundacion)
print("Todos:           ", sorted(costa | con_inundacion))
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 3. JSON: estructuras anidadas

**JSON** (*JavaScript Object Notation*) es el formato de texto con el que se intercambian datos en la web. Tiene solo seis tipos de valor, que Python lee así:

| JSON | Python |
| --- | --- |
| objeto `{"clave": valor}` | `dict` |
| arreglo `[1, 2, 3]` | `list` |
| cadena `"texto"` | `str` |
| número `3.14` | `int` o `float` |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

Lo poderoso es el **anidamiento**: un objeto puede contener listas de objetos que contienen otros objetos. Por eso un JSON es un **árbol**, y verlo como grafo ayuda a entenderlo. Edite el texto de la izquierda (pruebe borrar una coma), pliegue nodos con `−` y haga clic en cualquier fila para ver cómo leer ese valor en Python:
""")

interactivo("json-grafo", '{titulo: "Visor de JSON", variable: "registro"}', ', variable="registro"')

nb.md(r"""
El registro del visor es un ejemplo construido para el cuaderno. En Python, `json.loads` convierte el texto en diccionarios y listas, y `json.dumps` hace lo contrario. Cada nivel del árbol se recorre con un corchete más:
""")

nb.code(r"""
import json

texto = '''
{
  "evento": "Inundación",
  "fecha": "2025-04-12",
  "municipio": {"nombre": "Montería", "divipola": "23001", "departamento": "Córdoba"},
  "afectados": {"personas": 1520, "familias": 410, "viviendas_averiadas": 96},
  "apoyos": ["kits de alimentos", "agua potable", "colchonetas"],
  "coordenadas": [-75.881, 8.748],
  "declarada_calamidad": true,
  "observaciones": null
}
'''
registro = json.loads(texto)

print(registro["municipio"]["nombre"])
print(registro["afectados"]["personas"] / registro["afectados"]["familias"], "personas por familia")
print(registro["apoyos"][1])
print(registro["observaciones"] is None)
""")

nb.code(r"""
# .get() evita el KeyError cuando una clave puede faltar
print(registro.get("muertos", 0))

# json.dumps vuelve a texto; ensure_ascii=False conserva las tildes
print(json.dumps(registro["municipio"], ensure_ascii=False, indent=2))
""")

nb.md(r"""
### Recorrer un árbol con recursión

Cuando no se sabe de antemano la forma del JSON, se recorre con una función **recursiva**: una función que se llama a sí misma en cada rama hasta llegar a las hojas. Es exactamente lo que hace el visor para dibujar el grafo.
""")

nb.code(r"""
def recorrer(valor, ruta="registro"):
    # Devuelve (ruta, valor) de cada hoja del árbol JSON.
    if isinstance(valor, dict):
        for clave, v in valor.items():
            yield from recorrer(v, f'{ruta}["{clave}"]')
    elif isinstance(valor, list):
        for i, v in enumerate(valor):
            yield from recorrer(v, f"{ruta}[{i}]")
    else:
        yield ruta, valor

for ruta, valor in recorrer(registro):
    print(f"{ruta:42} → {valor!r}")
""")

nb.md(r"""
### JSON real: la API de emergencias de la UNGRD

Las API de datos abiertos devuelven una **lista de objetos**: un objeto por fila. Pidamos tres registros del conjunto *Emergencias UNGRD* de 2025 (`2343-nuqp`). Observe un detalle importante: **todos los valores llegan como texto**, incluso las cifras. El JSON permite números, pero esta API no los usa, así que hay que convertirlos.
""")

nb.code(r"""
url = "https://www.datos.gov.co/resource/2343-nuqp.json"
filas = requests.get(url, params={"$limit": 3, "$select": "fecha,departamento,municipio,evento,personas,familias"},
                     timeout=60).json()
print(json.dumps(filas[0], ensure_ascii=False, indent=2))
print(type(filas[0]["personas"]))
""")

nb.code(r"""
import pandas as pd

# Una lista de objetos planos es casi una tabla
tabla = pd.DataFrame(filas).astype({"personas": int, "familias": int})
tabla
""")

nb.code(r"""
# Si los objetos están anidados, json_normalize los aplana con nombres "padre.hijo"
pd.json_normalize(registro)
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 4. GeoJSON

**GeoJSON** es JSON con reglas para describir lugares. Lo define el estándar [RFC 7946](https://www.rfc-editor.org/rfc/rfc7946) (2016) y es el formato más común para intercambiar datos geográficos en la web: lo leen y escriben los mapas web (Leaflet, MapLibre), las API de datos abiertos, `geopandas`, QGIS y Google Earth Engine. Como es texto, se puede abrir con cualquier editor y guardar en Git.

### Tres niveles

Un GeoJSON completo es un árbol de tres niveles, que el visor de JSON de la sección anterior dibuja con el ejemplo «GeoJSON (un punto)»:

1. **`FeatureCollection`**: la colección. Tiene una lista `features`.
2. **`Feature`** (entidad): un objeto del mundo, por ejemplo un municipio o el sitio de una emergencia. Une una `geometry` (dónde está) con sus `properties` (qué es: nombre, código, personas afectadas…). Las propiedades son un diccionario libre.
3. **Geometría**: un `type` y sus `coordinates`.

### Los tipos de geometría

Todo se construye a partir de la **posición**, una lista `[longitud, latitud]`. Cada tipo anida las posiciones un nivel más:

| Tipo | `coordinates` es… | Ejemplo en gestión del riesgo |
| --- | --- | --- |
| `Point` | una posición `[lon, lat]` | sitio de una emergencia, estación |
| `LineString` | lista de posiciones | río, vía, ruta de evacuación |
| `Polygon` | lista de **anillos** (el primero es el borde, los demás son huecos) | municipio, zona de amenaza |
| `MultiPoint`, `MultiLineString`, `MultiPolygon` | lista de lo anterior | un departamento con islas |
| `GeometryCollection` | lista `geometries` de tipos mezclados | poco usada |

### Las reglas que más errores causan

- **El orden es `[longitud, latitud]`**, es decir `[x, y]`. Al hablar decimos «latitud, longitud», y por eso es el error más frecuente: Montería es `[-75.881, 8.748]`. Invertido, `[8.748, -75.881]`, cae en la Antártida.
- **Siempre WGS 84** (EPSG:4326), en grados decimales. El estándar eliminó el miembro `crs`; si un archivo lo trae (como los de geoBoundaries que usaremos), es herencia de la versión de 2008.
- **Los anillos se cierran**: la primera y la última posición son iguales, y un anillo necesita al menos cuatro.
- **Regla de la mano derecha**: el borde exterior va en sentido antihorario y los huecos en sentido horario. Muchos programas lo toleran al revés, pero conviene cumplirlo.
- **Precisión**: seis decimales (≈ 10 cm) bastan. Más decimales solo agrandan el archivo.

Pruebe el editor: cambie una coordenada y vea moverse el punto, borre la última posición de un polígono para abrir el anillo, o cargue «Error: [lat, lon]». Al pasar el cursor sobre el mapa verá la posición en el orden de GeoJSON.
""")

interactivo("geojson-mapa", '{titulo: "Editor de GeoJSON", variable: "geo"}', ', variable="geo"')

nb.md(r"""
### Crear un GeoJSON desde Python

Un GeoJSON es solo un diccionario de Python con la forma correcta. Construyamos uno con las cabeceras municipales de Córdoba a partir del DIVIPOLA que ya descargamos. Atención a otra trampa de datos: la API entrega las coordenadas como texto y con **coma decimal** (`"-75,581775"`), así que hay que convertirlas.
""")

nb.code(r"""
def a_numero(texto):
    return round(float(texto.replace(",", ".")), 6)

cordoba = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [a_numero(m["longitud"]), a_numero(m["latitud"])]},
            "properties": {"divipola": m["cod_mpio"], "nombre": m["nom_mpio"]},
        }
        for m in municipios if m["dpto"] == "CÓRDOBA"
    ],
}

print(len(cordoba["features"]), "municipios")
print(json.dumps(cordoba["features"][0], ensure_ascii=False))

with open("cordoba.geojson", "w", encoding="utf-8") as f:
    json.dump(cordoba, f, ensure_ascii=False)
""")

nb.md(r"""
El archivo `cordoba.geojson` se puede arrastrar a [geojson.io](https://geojson.io) o a QGIS para verlo en un mapa.

### Leer un GeoJSON real

Ahora el camino inverso: los límites de los 33 departamentos (Marco Geoestadístico Nacional del DANE, redistribuido por [geoBoundaries](https://www.geoboundaries.org) con licencia CC BY 4.0). Fijamos el *commit* del repositorio para que el cuaderno dé siempre el mismo resultado.
""")

nb.code(r"""
URL_DEPTOS = ("https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/"
              "gbOpen/COL/ADM1/geoBoundaries-COL-ADM1_simplified.geojson")
deptos = requests.get(URL_DEPTOS, timeout=120).json()

print(deptos.keys())
print(deptos["type"], "con", len(deptos["features"]), "entidades")
print(deptos["features"][0]["properties"])
""")

nb.code(r"""
from collections import Counter

# ¿Qué tipos de geometría hay? Los departamentos con islas son MultiPolygon.
print(Counter(f["geometry"]["type"] for f in deptos["features"]))

def posiciones(coords):
    # Recorre cualquier nivel de anidamiento hasta llegar a las posiciones [lon, lat].
    if isinstance(coords[0], (int, float)):
        yield coords
    else:
        for c in coords:
            yield from posiciones(c)

vertices = {f["properties"]["shapeName"]: sum(1 for _ in posiciones(f["geometry"]["coordinates"]))
            for f in deptos["features"]}
print("Más vértices:", max(vertices, key=vertices.get), max(vertices.values()))
""")

nb.md(r"""
Para analizar estos datos (áreas, uniones espaciales, mapas) no se trabaja con diccionarios sino con **geopandas**, que lee el GeoJSON en una tabla con una columna de geometrías. El cuaderno [08 de la sección Python](../python/08-geopandas.ipynb) lo explica a fondo.
""")

nb.code(r"""
import geopandas as gpd

gdf = gpd.GeoDataFrame.from_features(deptos["features"], crs="EPSG:4326")
gdf[["shapeName", "shapeISO", "geometry"]].head()
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 5. Pilas y colas

Dos estructuras definen *en qué orden salen* los elementos:

- **Pila** (*stack*, LIFO): sale primero el último que entró. En Python, una lista con `append` y `pop`. Se usa para deshacer acciones, recorrer árboles en profundidad o revisar paréntesis balanceados.
- **Cola** (*queue*, FIFO): sale primero el que llegó primero. En Python, `collections.deque` con `append` y `popleft`. Se usa para atender solicitudes por orden de llegada o recorrer un grafo por niveles.

Agregue reportes y atiéndalos en las dos estructuras al tiempo:
""")

interactivo("pila-cola")

nb.code(r"""
from collections import deque

reportes = ["R1 Inundación", "R2 Vendaval", "R3 Sismo"]

pila = list(reportes)
cola = deque(reportes)

print("Pila atiende:", pila.pop())       # R3: el más reciente
print("Cola atiende:", cola.popleft())   # R1: el más antiguo
""")

nb.md(r"""
¿Por qué no usar una lista también como cola? Porque `lista.pop(0)` corre todos los elementos un puesto, y eso cuesta O(n). `deque` está hecha para agregar y quitar por los dos extremos en O(1).
""")

nb.code(r"""
n = 100_000
t_lista = timeit.timeit("while x: x.pop(0)", setup=f"x = list(range({n}))", number=1)
t_deque = timeit.timeit("while x: x.popleft()", setup=f"from collections import deque; x = deque(range({n}))", number=1)
print(f"vaciar {n:,} elementos por el frente → list: {t_lista:.3f} s · deque: {t_deque:.4f} s")
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 6. Algoritmos de búsqueda y notación O grande

La **notación O grande** describe cómo crece el número de pasos de un algoritmo cuando crece la cantidad de datos *n*, sin importar la velocidad del computador:

| Notación | Nombre | Ejemplo | n = 1 000 000 |
| --- | --- | --- | --- |
| O(1) | constante | buscar en `dict` o `set` | 1 paso |
| O(log n) | logarítmica | búsqueda binaria | ~20 pasos |
| O(n) | lineal | `x in lista` | 1 000 000 pasos |
| O(n log n) | casi lineal | `sorted()` | ~20 000 000 pasos |
| O(n²) | cuadrática | comparar todos contra todos | 10¹² pasos |

La **búsqueda binaria** solo funciona si la lista está **ordenada**: mira el elemento del centro y descarta la mitad donde el valor no puede estar. Compare las dos búsquedas y mueva el control para ver cómo se separan cuando *n* crece:
""")

interactivo("busqueda")

nb.code(r"""
import bisect

def busqueda_binaria(lista, x):
    lo, hi = 0, len(lista) - 1
    pasos = 0
    while lo <= hi:
        pasos += 1
        medio = (lo + hi) // 2
        if lista[medio] == x:
            return medio, pasos
        if lista[medio] < x:
            lo = medio + 1
        else:
            hi = medio - 1
    return -1, pasos

codigos = sorted(codigos_lista)
pos, pasos = busqueda_binaria(codigos, "99773")
print(f"posición {pos} de {len(codigos)}, en {pasos} pasos")
print("bisect da la misma posición:", bisect.bisect_left(codigos, "99773"))
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 7. Ordenar y seleccionar

`sorted()` devuelve una lista nueva ordenada; `lista.sort()` ordena en el sitio. Las dos usan *Timsort*, un algoritmo O(n log n) **estable**: si dos elementos empatan, conservan el orden que tenían. El parámetro `key` indica por qué ordenar.
""")

nb.code(r"""
reportes = [
    {"municipio": "Montería", "evento": "Inundación", "personas": 1520},
    {"municipio": "Riohacha", "evento": "Vendaval", "personas": 85},
    {"municipio": "Neiva", "evento": "Incendio forestal", "personas": 0},
    {"municipio": "Quibdó", "evento": "Inundación", "personas": 2310},
    {"municipio": "Pasto", "evento": "Sismo", "personas": 85},
]

por_personas = sorted(reportes, key=lambda r: r["personas"], reverse=True)
for r in por_personas:
    print(f'{r["personas"]:>5}  {r["municipio"]}')
""")

nb.code(r"""
# Ordenar por dos criterios: evento (A→Z) y, dentro de cada evento, personas (mayor primero)
for r in sorted(reportes, key=lambda r: (r["evento"], -r["personas"])):
    print(r["evento"], r["municipio"], r["personas"])
""")

nb.md(r"""
Para quedarse con los *k* mayores no hace falta ordenar todo. Un **montículo** (*heap*) es un árbol que siempre tiene el menor elemento arriba; `heapq.nlargest` lo usa para encontrar los *k* mayores en O(n log k).
""")

nb.code(r"""
import heapq

print(heapq.nlargest(2, reportes, key=lambda r: r["personas"]))
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## 8. Ejercicios
""")

nb.ejercicio(1, r"""
Con la lista `municipios` del DIVIPOLA, construya un diccionario `por_departamento` cuya clave sea el nombre del departamento y cuyo valor sea la **lista** de nombres de sus municipios. ¿Cuántos municipios tiene Antioquia? Pista: `dict.setdefault` o `collections.defaultdict(list)`.
""")
nb.solucion(r"""
from collections import defaultdict

por_departamento = defaultdict(list)
for m in municipios:
    por_departamento[m["dpto"]].append(m["nom_mpio"])

print(len(por_departamento), "departamentos")
print("Antioquia:", len(por_departamento["ANTIOQUIA"]), "municipios")
""")

nb.ejercicio(2, r"""
Escriba una función `profundidad(valor)` que devuelva cuántos niveles tiene un JSON: un valor simple tiene profundidad 0, `{"a": 1}` tiene 1 y `{"a": {"b": [1]}}` tiene 3. Pruébela con `registro`.
""")
nb.solucion(r"""
def profundidad(valor):
    if isinstance(valor, dict):
        return 1 + max((profundidad(v) for v in valor.values()), default=0)
    if isinstance(valor, list):
        return 1 + max((profundidad(v) for v in valor), default=0)
    return 0

print(profundidad(5), profundidad({"a": 1}), profundidad({"a": {"b": [1]}}))
print("registro:", profundidad(registro))
""")

nb.ejercicio(3, r"""
Un validador de reportes debe comprobar que los paréntesis, corchetes y llaves de un texto estén balanceados, por ejemplo `{"a": [1, (2)]}` sí y `{"a": [1, 2}` no. Escríbalo con una **pila**: cuando aparece un signo de apertura se apila; cuando aparece uno de cierre debe coincidir con el de la cima.
""")
nb.solucion(r"""
def balanceado(texto):
    pares = {")": "(", "]": "[", "}": "{"}
    pila = []
    for c in texto:
        if c in "([{":
            pila.append(c)
        elif c in pares:
            if not pila or pila.pop() != pares[c]:
                return False
    return not pila

for t in ['{"a": [1, (2)]}', '{"a": [1, 2}', "(()", texto]:
    print(balanceado(t), t[:30].replace("\n", " "))
""")

nb.ejercicio(4, r"""
Se tienen dos listas de 50 000 códigos cada una y se quiere saber cuántos están en ambas. Compare el tiempo de `[c for c in a if c in b]` con listas y con `set(a) & set(b)`. ¿Qué notación O tiene cada forma?
""")
nb.solucion(r"""
import random, time

random.seed(1)
a = [str(random.randint(0, 200_000)) for _ in range(50_000)]
b = [str(random.randint(0, 200_000)) for _ in range(50_000)]

inicio = time.perf_counter(); comunes_set = set(a) & set(b); t_set = time.perf_counter() - inicio
muestra = a[:2_000]   # con listas completas tardaría demasiado: se mide una muestra y se extrapola
inicio = time.perf_counter(); _ = [c for c in muestra if c in b]; t_lista = (time.perf_counter() - inicio) * len(a) / len(muestra)

print(f"comunes: {len(comunes_set)}")
print(f"listas ≈ {t_lista:.1f} s (O(n·m)) · conjuntos = {t_set*1000:.1f} ms (O(n + m))")
""")

nb.ejercicio(5, r"""
Escriba una función `caja(geometria)` que devuelva el rectángulo que envuelve cualquier geometría GeoJSON, como `(lon_min, lat_min, lon_max, lat_max)`. Úsela con la geometría de Córdoba en `deptos` y compruebe el resultado con `gdf.total_bounds` de ese departamento. Pista: la función `posiciones` ya recorre cualquier anidamiento.
""")
nb.solucion(r"""
def caja(geometria):
    lons, lats = zip(*(p[:2] for p in posiciones(geometria["coordinates"])))
    return min(lons), min(lats), max(lons), max(lats)

geom_cordoba = next(f["geometry"] for f in deptos["features"] if f["properties"]["shapeName"] == "Córdoba")
print([round(v, 3) for v in caja(geom_cordoba)])
print(gdf.loc[gdf.shapeName == "Córdoba"].total_bounds.round(3))
""")

# ---------------------------------------------------------------------------
nb.md(r"""
## Resumen

| Necesito… | Use | Costo típico |
| --- | --- | --- |
| una secuencia que crece por el final | `list` | `append` O(1), `x in` O(n) |
| un registro fijo de pocos campos | `tuple` | inmutable, sirve de clave |
| intercambiar datos geográficos | GeoJSON (`dict` + `list`) | posiciones `[lon, lat]` en WGS 84 |
| buscar por un identificador | `dict` | O(1) |
| quitar duplicados o comparar grupos | `set` | O(1) por elemento |
| atender en orden de llegada | `deque` | `popleft` O(1) |
| deshacer o recorrer en profundidad | `list` como pila | `pop` O(1) |
| buscar en datos ordenados | `bisect` | O(log n) |
| los *k* mayores | `heapq.nlargest` | O(n log k) |

En el siguiente cuaderno, **Programación orientada a objetos**, estas estructuras se empaquetan junto con las funciones que las usan, en clases.

## Fuentes

- Python Software Foundation. (2026). *Data Structures*. The Python Tutorial. <https://docs.python.org/3/tutorial/datastructures.html>
- Python Software Foundation. (2026). *TimeComplexity*. Python Wiki. <https://wiki.python.org/moin/TimeComplexity>
- Butler, H., Daly, M., Doyle, A., Gillies, S., Hagen, S. y Schaub, T. (2016). *The GeoJSON Format* (RFC 7946). IETF. <https://www.rfc-editor.org/rfc/rfc7946>
- Runfola, D. et al. (2020). geoBoundaries: A global database of political administrative boundaries. *PLOS ONE*, 15(4), e0231866. <https://www.geoboundaries.org>
- Bray, T. (Ed.). (2017). *The JavaScript Object Notation (JSON) Data Interchange Format* (RFC 8259). IETF. <https://www.rfc-editor.org/rfc/rfc8259>
- Bhargava, A. Y. (2016). *Grokking Algorithms*. Manning.
- DANE. *DIVIPOLA: códigos de municipios*. datos.gov.co, conjunto `gdxc-w37w`. <https://www.datos.gov.co/d/gdxc-w37w>
- UNGRD. *Emergencias UNGRD*. datos.gov.co, conjunto `2343-nuqp`. <https://www.datos.gov.co/d/2343-nuqp>
- Las ilustraciones interactivas se inspiran en [JSON Crack](https://jsoncrack.com/editor) y en [Designed to Scale](https://designedtoscale.app); su código está en `fundamentos/interactivos/` del repositorio del libro.
""")

if __name__ == "__main__":
    nb.guardar(Path(__file__).resolve().parents[2])
