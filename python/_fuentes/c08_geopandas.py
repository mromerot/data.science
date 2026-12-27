from nb import Cuaderno

nb = Cuaderno("python/08-geopandas.ipynb", "Datos vectoriales con geopandas")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- leer capas vectoriales (GeoJSON, GeoPackage, GeoParquet) en un `GeoDataFrame`;
- entender y cambiar el sistema de referencia de coordenadas (CRS), y saber cuándo medir en metros;
- convertir una tabla con latitud y longitud en una capa de puntos;
- hacer uniones espaciales (`sjoin`) y por atributos (`merge`), y revisar sus resultados;
- agregar polígonos (`dissolve`), crear zonas de influencia (`buffer`) y recortar capas;
- hacer mapas temáticos estáticos e interactivos y guardar el resultado.
:::

Equivale a la parte de datos vectoriales del capítulo [Análisis espacial: vectores, ráster y NetCDF](https://mromerot.github.io/curso-de-r/09-espacial.html) del Curso de R. La pregunta del cuaderno: **¿en qué municipios de Colombia se concentran los movimientos en masa reportados a la UNGRD entre 2019 y 2025?** Para responderla hay que unir las emergencias (una tabla con código DIVIPOLA) con los límites municipales (una capa de polígonos sin ese código).
""")

nb.code(r"""
import sys
from pathlib import Path
import urllib.request

if "google.colab" in sys.modules:
    %pip install -q mapclassify          # clasificación de valores para mapas temáticos

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
print("geopandas", gpd.__version__)
""")

nb.md(r"""
## 1. Un `GeoDataFrame` es un `DataFrame` con geometría

Los límites municipales vienen del Marco Geoestadístico Nacional del DANE (versión 2020), redistribuidos por el proyecto [geoBoundaries](https://www.geoboundaries.org/) con licencia CC BY 4.0. Usamos la versión simplificada (10 MB) y fijamos el *commit* del repositorio para que el cuaderno dé siempre el mismo resultado.

`gpd.read_file` lee casi cualquier formato vectorial, desde un archivo local o desde una URL.
""")

nb.code(r"""
URL_MUNICIPIOS = ("https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/"
                  "gbOpen/COL/ADM2/geoBoundaries-COL-ADM2_simplified.geojson")
mun = gpd.read_file(URL_MUNICIPIOS)
print(type(mun).__name__, mun.shape)
mun.head(3)
""")

nb.md(r"""
Es un `DataFrame` de pandas con una columna especial, `geometry`, que guarda objetos de [shapely](https://shapely.readthedocs.io/) (polígonos, líneas o puntos). Todo lo que aprendió en los cuadernos 04 y 05 (`loc`, `query`, `groupby`, `merge`) funciona igual. Además, cada geometría tiene propiedades y métodos espaciales:
""")

nb.code(r"""
mun.geometry.geom_type.value_counts()
""")

nb.code(r"""
fig, ax = plt.subplots(figsize=(5, 6))
mun.plot(ax=ax, color="0.9", edgecolor="0.4", linewidth=0.2)
ax.set_title("1122 unidades del MGN 2020")
ax.set_axis_off()
""")

nb.md(r"""
## 2. Sistemas de referencia: grados no son metros

El atributo `crs` dice cómo interpretar las coordenadas. `EPSG:4326` (WGS 84) son grados de latitud y longitud: sirve para guardar y compartir, pero **no para medir**, porque un grado de longitud mide 111 km en el ecuador y menos hacia los polos.

Para medir áreas y distancias en Colombia, use el **sistema oficial MAGNA-SIRGAS / Origen-Nacional** (`EPSG:9377`), adoptado por el IGAC en 2020: una proyección transversa de Mercator en metros, válida para todo el país.
""")

nb.code(r"""
print(mun.crs)
mun_m = mun.to_crs(9377)
print(mun_m.crs.name)

mun["area_km2"] = mun_m.area / 1e6
print(f"Área total: {mun['area_km2'].sum():,.0f} km² (Colombia continental e insular: 1 141 748 km²)")
mun.nlargest(5, "area_km2")[["shapeName", "area_km2"]].round(0)
""")

nb.md(r"""
:::{warning} El error silencioso
Si calcula `mun.area` sin reproyectar, geopandas devuelve un número en grados cuadrados (y una advertencia). No significa nada físico. Antes de medir, revise siempre `crs` y use `to_crs`.
:::

## 3. De una tabla con coordenadas a una capa de puntos

La tabla DIVIPOLA del DANE (cuaderno 05) trae el código de cada municipio y las coordenadas de su cabecera. `gpd.points_from_xy` la convierte en una capa de puntos. Fíjese en el orden: primero **x = longitud**, luego **y = latitud**.
""")

nb.code(r"""
divipola = ungrd.cargar_divipola()
cabeceras = gpd.GeoDataFrame(divipola,
                             geometry=gpd.points_from_xy(divipola["longitud"], divipola["latitud"]),
                             crs=4326)
print(len(cabeceras), "cabeceras")
cabeceras[["divipola", "municipio_dane", "departamento_dane", "geometry"]].head(3)
""")

nb.md(r"""
## 4. Unión espacial: darle a cada polígono su código DIVIPOLA

Los polígonos de geoBoundaries tienen nombre (`shapeName`), pero no el código DIVIPOLA, que es la llave de las emergencias. Una tentación es unir por nombre. Veamos qué tan bien funciona:
""")

nb.code(r"""
nombre_tabla = set(cabeceras["municipio_dane"].map(ungrd.normalizar))
nombre_capa = mun["shapeName"].map(ungrd.normalizar)
print(f"Polígonos cuyo nombre aparece en DIVIPOLA: {nombre_capa.isin(nombre_tabla).mean():.1%}")
print(mun.loc[~nombre_capa.isin(nombre_tabla), "shapeName"].head(6).tolist())
""")

nb.md(r"""
Además de los nombres distintos («Mompos» frente a «Santa Cruz de Mompox»), hay nombres repetidos en varios departamentos: hay más de un «Guamal», un «San Pedro» o un «Buenavista». Unir por nombre es frágil.

La alternativa es una **unión espacial**: cada cabecera cae dentro de un municipio. `gpd.sjoin` une dos capas según una relación geométrica (`predicate`): `within`, `intersects`, `contains`, `touches`…
""")

nb.code(r"""
union = gpd.sjoin(cabeceras, mun[["shapeID", "shapeName", "geometry"]], how="left", predicate="within")
print("Cabeceras sin polígono:", union["shapeID"].isna().sum())
print("Polígonos con dos cabeceras:", union["shapeID"].duplicated().sum())
print("Polígonos sin cabecera:", (~mun["shapeID"].isin(union["shapeID"])).sum())
""")

nb.md(r"""
Casi perfecto, pero **siempre revise los casos raros** de una unión espacial:
""")

nb.code(r"""
dobles = union[union["shapeID"].duplicated(keep=False)]
print(dobles[["divipola", "municipio_dane", "departamento_dane", "shapeName"]].to_string())
print()
print(mun.loc[~mun["shapeID"].isin(union["shapeID"]), ["shapeName", "shapeID"]].to_string())
""")

nb.md(r"""
Hay dos causas distintas:

1. **Geometría simplificada.** La cabecera de Margarita (Bolívar) queda al otro lado del río, dentro del polígono simplificado de Guamal (Magdalena). Se corrige asignándola al polígono «Margarita», que quedó libre.
2. **Cambios de la división política.** Nuevo Belén de Bajirá se creó como municipio de Chocó después de 2020 y todavía no tiene polígono propio en el MGN 2020: su cabecera cae dentro de Riosucio. Mapiripana (Guainía) es un área no municipalizada sin código en la tabla.

La regla práctica: cuando un polígono recibe dos puntos, se queda con el que tiene su mismo nombre; los demás se intentan asignar por nombre a los polígonos libres.
""")

nb.code(r"""
union["coincide"] = union["municipio_dane"].map(ungrd.normalizar) == union["shapeName"].map(ungrd.normalizar)
# 1. en los polígonos con dos cabeceras se queda la del mismo nombre
union = union.sort_values("coincide", ascending=False)
union.loc[union["shapeID"].duplicated(), "shapeID"] = None
# 2. las cabeceras sueltas se asignan, por nombre, a polígonos libres
libres = mun.loc[~mun["shapeID"].isin(union["shapeID"])].assign(clave=lambda d: d["shapeName"].map(ungrd.normalizar))
sueltas = union["shapeID"].isna()
union.loc[sueltas, "shapeID"] = (union.loc[sueltas, "municipio_dane"].map(ungrd.normalizar)
                                 .map(libres.set_index("clave")["shapeID"]))
print(union.loc[sueltas, ["municipio_dane", "shapeID"]])

mun = mun.merge(union[["shapeID", "divipola", "municipio_dane", "departamento_dane"]].dropna(subset=["shapeID"]),
                on="shapeID", how="left")
print("Polígonos con código DIVIPOLA:", mun["divipola"].notna().sum(), "de", len(mun))
""")

nb.md(r"""
:::{note} Por qué esta pieza está en `ungrd.py`
Los cuadernos siguientes necesitan los municipios con su código. La función `ungrd.cargar_municipios()` hace exactamente estos pasos y guarda una copia en GeoParquet.
:::

## 5. Unión por atributos y mapa temático

Con el código DIVIPOLA en los polígonos, unir las emergencias es un `merge` de pandas. Contamos los movimientos en masa por municipio y los normalizamos por área: un municipio grande tiene más terreno donde ocurrir eventos.
""")

nb.code(r"""
e = ungrd.cargar_emergencias()
mm = (e[e["evento"] == "MOVIMIENTO EN MASA"]
        .groupby("divipola").size().rename("mov_masa").reset_index())
print(f"{mm['mov_masa'].sum():,} movimientos en masa en {len(mm)} municipios")

mun = mun.merge(mm, on="divipola", how="left", validate="one_to_one")
mun["mov_masa"] = mun["mov_masa"].fillna(0).astype(int)
mun["mm_1000km2"] = mun["mov_masa"] / mun["area_km2"] * 1000
mun.nlargest(8, "mov_masa")[["municipio_dane", "departamento_dane", "mov_masa", "mm_1000km2"]].round(1)
""")

nb.md(r"""
Un **mapa coroplético** colorea cada polígono según un valor. Como los datos son muy sesgados (pocos municipios con muchos eventos), una escala lineal deja casi todo el mapa del mismo color. La opción `scheme` (del paquete `mapclassify`) agrupa los valores en clases; aquí, cuantiles.
""")

nb.code(r"""
fig, axs = plt.subplots(1, 2, figsize=(11, 6.5))
mun_m = mun.to_crs(9377)
mun_m.plot(column="mov_masa", ax=axs[0], cmap="OrRd", legend=True,
           legend_kwds={"label": "Eventos 2019–2025", "shrink": 0.6})
axs[0].set_title("Escala lineal: casi todo es claro")

mun_m.plot(ax=axs[1], color="0.92")                         # fondo: municipios sin reportes
mun_m[mun_m["mov_masa"] > 0].plot(column="mm_1000km2", ax=axs[1], cmap="OrRd", scheme="quantiles", k=5,
           legend=True, legend_kwds={"title": "Eventos por 1000 km²", "loc": "upper left",
                                     "bbox_to_anchor": (0.82, 0.45), "fontsize": 8, "fmt": "{:.0f}"})
axs[1].set_title("Quintiles de densidad (gris: sin reportes)")
for ax in axs:
    ax.set_axis_off()
fig.suptitle("Movimientos en masa reportados a la UNGRD, 2019–2025")
fig.tight_layout()
""")

nb.md(r"""
El patrón sigue la región Andina: el Eje Cafetero, Cundinamarca, Huila, los Santanderes y Nariño concentran los eventos por unidad de área. La Orinoquia y la Amazonia casi no los reportan. Recuerde que son **reportes**: un municipio con más capacidad institucional reporta más, y eso también aparece en el mapa.

## 6. Agregar polígonos con `dissolve`

`dissolve` es el `groupby` espacial: une las geometrías de cada grupo y agrega las columnas. Con él pasamos de municipios a departamentos.
""")

nb.code(r"""
dep = (mun.dropna(subset=["departamento_dane"]).to_crs(9377)
          .dissolve(by="departamento_dane", aggfunc={"mov_masa": "sum", "area_km2": "sum"}))
dep["mm_1000km2"] = dep["mov_masa"] / dep["area_km2"] * 1000
print(len(dep), "departamentos")
dep.sort_values("mm_1000km2", ascending=False)[["mov_masa", "area_km2", "mm_1000km2"]].head(6).round(1)
""")

nb.code(r"""
ax = dep.plot(column="mm_1000km2", cmap="OrRd", edgecolor="white", linewidth=0.5,
              legend=True, figsize=(5, 6), legend_kwds={"label": "Eventos por 1000 km²", "shrink": 0.6})
xmin, _, _, ymax = dep.total_bounds
top4 = dep.nlargest(4, "mm_1000km2").representative_point()   # punto garantizado dentro del polígono
for i, (nombre, p) in enumerate(top4.iloc[(-top4.y).argsort()].items()):   # de norte a sur
    ax.annotate(nombre.title(), (p.x, p.y), xytext=(xmin + 50_000, ymax - 350_000 - i * 130_000),
                ha="right", va="center", fontsize=8,
                arrowprops={"arrowstyle": "-", "color": "0.3", "lw": 0.6})
ax.set_axis_off()
plt.show()
""")

nb.md(r"""
:::{tip} `centroid` frente a `representative_point()`
El centroide de un polígono con forma de «C» puede caer fuera de él. `representative_point()` siempre cae dentro: úselo para etiquetas.
:::

## 7. Operaciones geométricas: zona de influencia y recorte

El 31 de marzo de 2017 una avenida torrencial destruyó parte de Mocoa (Putumayo). ¿Qué municipios están a menos de 50 km de su cabecera y cuántos movimientos en masa reportaron? Las operaciones en metros requieren, otra vez, el CRS proyectado.
""")

nb.code(r"""
cab_m = cabeceras.to_crs(9377)
mocoa = cab_m[cab_m["divipola"] == "86001"]
zona = mocoa.buffer(50_000)                          # 50 km
cerca = mun.to_crs(9377).clip(zona)                  # recorta los polígonos a la zona
cerca = cerca[cerca.area > 0]
print(f"{len(cerca)} municipios a menos de 50 km de Mocoa")

fig, ax = plt.subplots(figsize=(6, 5))
cerca.plot(ax=ax, column="mov_masa", cmap="OrRd", edgecolor="0.3", legend=True,
           legend_kwds={"label": "Movimientos en masa", "shrink": 0.7})
zona.boundary.plot(ax=ax, color="k", linestyle="--")
mocoa.plot(ax=ax, color="k", markersize=20)
for _, f in cerca.iterrows():
    p = f.geometry.representative_point()
    ax.annotate(str(f["municipio_dane"]).title(), (p.x, p.y), fontsize=7, ha="center")
ax.set_axis_off()
ax.set_title("Municipios a menos de 50 km de Mocoa")
plt.show()
""")

nb.md(r"""
Otras operaciones útiles, todas con la misma lógica:

| Operación | Qué hace |
| --- | --- |
| `a.intersects(b)`, `a.within(b)` | Prueba una relación (devuelve verdadero o falso) |
| `a.distance(b)` | Distancia (en las unidades del CRS) |
| `gpd.overlay(a, b, how="intersection")` | Intersección, unión o diferencia entre dos capas |
| `gpd.sjoin_nearest(a, b)` | Une cada elemento con el más cercano de la otra capa |
| `geometry.simplify(tolerancia)` | Simplifica contornos para dibujar más rápido |

## 8. Mapa interactivo

`explore()` crea un mapa web con [folium](https://python-visualization.github.io/folium/): se puede acercar, mover y pasar el ratón sobre cada municipio.
""")

nb.code(r"""
sur = mun[mun["departamento_dane"].isin(["PUTUMAYO", "NARIÑO", "CAUCA"])].copy()
sur["geometry"] = sur.simplify(0.005)                # contornos más livianos para la web
(sur.explore(column="mm_1000km2", cmap="OrRd", scheme="quantiles", k=5,
            tooltip=["municipio_dane", "mov_masa", "mm_1000km2"],
            style_kwds={"weight": 0.5}))
""")

nb.md(r"""
## 9. Guardar el resultado

| Formato | Para qué |
| --- | --- |
| **GeoParquet** (`to_parquet`) | Análisis: rápido, compacto, conserva tipos. El formato recomendado hoy |
| **GeoPackage** (`to_file(..., driver="GPKG")`) | Intercambio con QGIS y ArcGIS; admite varias capas en un archivo |
| **GeoJSON** | Web; siempre en EPSG:4326; archivos grandes |
| **Shapefile** | Solo si alguien lo exige: nombres de columna de 10 caracteres y varios archivos por capa |
""")

nb.code(r"""
Path("datos").mkdir(exist_ok=True)
mun.to_parquet("datos/municipios_mov_masa.parquet")
mun.to_file("datos/municipios_mov_masa.gpkg", layer="municipios", driver="GPKG")
for f in sorted(Path("datos").glob("municipios_mov_masa.*")):
    print(f.name, f"{f.stat().st_size / 1e6:.1f} MB")
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Repita el mapa coroplético de la sección 5 para los **incendios forestales**. ¿Qué regiones concentran los reportes? ¿Se parece al patrón de los movimientos en masa?
""")
nb.solucion(r"""
inc = e[e["evento"] == "INCENDIO FORESTAL"].groupby("divipola").size().rename("incendios").reset_index()
m2 = mun.merge(inc, on="divipola", how="left").fillna({"incendios": 0})
m2["inc_1000km2"] = m2["incendios"] / m2["area_km2"] * 1000
ax = m2.to_crs(9377).plot(column="inc_1000km2", cmap="YlOrBr", scheme="quantiles", k=5, legend=True,
                          figsize=(5, 6), legend_kwds={"loc": "lower left", "fontsize": 8})
ax.set_axis_off()
ax.set_title("Incendios forestales por 1000 km², 2019–2025")
plt.show()
# Se concentran en la región Andina y el Caribe (Cundinamarca, Boyacá, Huila, Tolima, Magdalena),
# con más peso en zonas secas que el patrón de los movimientos en masa.
""")

nb.ejercicio(2, r"""
Calcule la **distancia en kilómetros** de cada cabecera municipal de Putumayo a la cabecera de Mocoa. ¿Cuál es la más lejana? Recuerde trabajar en el CRS proyectado (`cab_m`).
""")
nb.solucion(r"""
put = cab_m[cab_m["departamento_dane"] == "PUTUMAYO"].copy()
put["km_a_mocoa"] = put.distance(mocoa.geometry.iloc[0]) / 1000
put.sort_values("km_a_mocoa", ascending=False)[["municipio_dane", "km_a_mocoa"]].round(0).head()
""")

nb.ejercicio(3, r"""
Haga un `dissolve` por **región natural** con este diccionario parcial de departamentos y compare la densidad de movimientos en masa entre regiones. Los departamentos que no están en el diccionario quedan fuera.

```python
regiones = {"ANTIOQUIA": "Andina", "CALDAS": "Andina", "RISARALDA": "Andina", "QUINDIO": "Andina",
            "SANTANDER": "Andina", "BOYACA": "Andina", "CUNDINAMARCA": "Andina", "TOLIMA": "Andina",
            "HUILA": "Andina", "META": "Orinoquia", "CASANARE": "Orinoquia", "ARAUCA": "Orinoquia",
            "VICHADA": "Orinoquia", "AMAZONAS": "Amazonia", "CAQUETA": "Amazonia", "GUAVIARE": "Amazonia",
            "VAUPES": "Amazonia", "GUAINIA": "Amazonia", "PUTUMAYO": "Amazonia"}
```

Pista: normalice `departamento_dane` con `ungrd.normalizar` antes de usar el diccionario.
""")
nb.solucion(r"""
regiones = {"ANTIOQUIA": "Andina", "CALDAS": "Andina", "RISARALDA": "Andina", "QUINDIO": "Andina",
            "SANTANDER": "Andina", "BOYACA": "Andina", "CUNDINAMARCA": "Andina", "TOLIMA": "Andina",
            "HUILA": "Andina", "META": "Orinoquia", "CASANARE": "Orinoquia", "ARAUCA": "Orinoquia",
            "VICHADA": "Orinoquia", "AMAZONAS": "Amazonia", "CAQUETA": "Amazonia", "GUAVIARE": "Amazonia",
            "VAUPES": "Amazonia", "GUAINIA": "Amazonia", "PUTUMAYO": "Amazonia"}
r = mun.assign(region=mun["departamento_dane"].map(ungrd.normalizar).map(regiones)).dropna(subset=["region"])
r = r.dissolve(by="region", aggfunc={"mov_masa": "sum", "area_km2": "sum"})
r["mm_1000km2"] = r["mov_masa"] / r["area_km2"] * 1000
r[["mov_masa", "area_km2", "mm_1000km2"]].round(1)
""")

nb.ejercicio(4, r"""
**Reto.** ¿Cuántos movimientos en masa hubo dentro de la zona de 50 km de Mocoa? Ojo: la tabla de emergencias solo tiene el municipio, no la coordenada del evento. Proponga una forma de responder (por ejemplo, sumando los municipios cuya cabecera cae en la zona) y discuta su limitación.
""")
nb.solucion(r"""
dentro = cab_m[cab_m.within(zona.iloc[0])]
total = mun.loc[mun["divipola"].isin(dentro["divipola"]), "mov_masa"].sum()
print(f"{len(dentro)} cabeceras dentro de la zona; {total} movimientos en masa en esos municipios")
# Limitación: se atribuye todo el municipio a la zona aunque parte de él quede fuera,
# y se pierden municipios cuya cabecera está fuera pero su territorio entra. Sin coordenadas
# del evento, una alternativa es repartir por proporción de área (cerca.area / área del municipio).
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta |
| --- | --- |
| Leer y escribir | `gpd.read_file`, `to_parquet`, `to_file(driver="GPKG")` |
| Sistema de referencia | `crs`, `to_crs(9377)` para medir en Colombia |
| Puntos desde coordenadas | `gpd.points_from_xy(lon, lat)` |
| Uniones | `gpd.sjoin` (espacial), `merge` (atributos), `sjoin_nearest` |
| Agregación | `dissolve(by=..., aggfunc=...)` |
| Geometría | `buffer`, `clip`, `overlay`, `distance`, `representative_point` |
| Mapas | `plot(column=..., scheme=...)`, `explore()` |

**Anterior:** [07.1 Límite central e intervalos de confianza](07-1-inferencia.ipynb) · **Siguiente:** [09 Ráster con rioxarray](09-raster.ipynb).

## Para profundizar

- geopandas. *User guide*. <https://geopandas.org/en/stable/docs/user_guide.html>
- Rey, S., Arribas-Bel, D. y Wolf, L. J. (2023). *Geographic Data Science with Python*. CRC Press. <https://geographicdata.science/book/>
- Wu, Q. *Introduction to GIS Programming*, capítulo de geopandas. <https://gispro.gishub.org/>
- IGAC (2020). Resolución 471 de 2020: sistema de proyección cartográfica oficial para Colombia, origen único nacional (EPSG:9377).
- Runfola, D. et al. (2020). geoBoundaries: A global database of political administrative boundaries. *PLoS ONE*, 15(4), e0231866. <https://doi.org/10.1371/journal.pone.0231866>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
