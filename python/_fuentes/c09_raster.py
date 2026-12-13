from nb import Cuaderno

nb = Cuaderno("python/09-raster.ipynb", "Datos ráster con rasterio y rioxarray")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- abrir un ráster en la nube (*Cloud Optimized GeoTIFF*) sin descargarlo entero y leer sus metadatos;
- unir teselas en un mosaico, recortar con un polígono y reproyectar;
- calcular pendiente y sombreado del relieve a partir de un modelo digital de elevación;
- reclasificar un ráster y medir áreas por clase;
- extraer valores en puntos y calcular estadísticas zonales por polígono;
- combinar rásteres de distinta resolución y guardar el resultado como COG.
:::

Equivale a la parte de ráster del capítulo [Análisis espacial: vectores, ráster y NetCDF](https://mromerot.github.io/curso-de-r/09-espacial.html) del Curso de R. La pregunta del cuaderno: **¿los municipios más empinados del suroccidente de Colombia reportan más movimientos en masa?** Trabajamos en Nariño, Putumayo y el sur del Cauca, alrededor de Mocoa, donde la avenida torrencial del 31 de marzo de 2017 dejó más de 300 muertos.
""")

nb.code(r"""
import sys
from pathlib import Path
import urllib.request

if "google.colab" in sys.modules:
    %pip install -q rioxarray

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import numpy as np
import pandas as pd
import xarray as xr
import geopandas as gpd
import rasterio
import rioxarray
from rasterio.enums import Resampling
from rioxarray.merge import merge_arrays
from shapely.geometry import box
import matplotlib.pyplot as plt
from scipy import stats
print("rasterio", rasterio.__version__, "| GDAL", rasterio.__gdal_version__, "| rioxarray", rioxarray.__version__)
""")

nb.md(r"""
## 1. Un ráster es una matriz con georreferencia

Un ráster es una cuadrícula de valores (una matriz de NumPy, cuaderno 03) más la información que ubica cada celda en el mapa:

- **CRS:** el sistema de referencia, como en el cuaderno 08;
- **transformación afín:** la coordenada de la esquina y el tamaño de la celda;
- **valor sin datos** (*nodata*): marca las celdas vacías.

Usamos el **modelo digital de superficie Copernicus GLO-30** de la Agencia Espacial Europea: cobertura global con celdas de 1 segundo de arco (unos 30 m), en teselas de 1° × 1° publicadas en Amazon S3 como **COG** (*Cloud Optimized GeoTIFF*). Un COG está organizado en bloques y trae versiones reducidas (*overviews*): se puede leer solo la parte o la resolución que se necesita, directamente desde la URL.
""")

nb.code(r"""
def tesela_copernicus(lat: int, lon: int) -> str:
    # Tesela 1°x1° cuyo vértice suroeste es (lat N, lon W)
    nombre = f"Copernicus_DSM_COG_10_N{lat:02d}_00_W{lon:03d}_00_DEM"
    return f"https://copernicus-dem-30m.s3.amazonaws.com/{nombre}/{nombre}.tif"

url = tesela_copernicus(1, 77)        # 1°–2° N, 77°–76° W: incluye Mocoa
with rasterio.open(url) as src:
    print("Tamaño:", src.width, "x", src.height, "celdas |", src.count, "banda |", src.dtypes[0])
    print("CRS:", src.crs, "| celda:", src.res)
    print("Transformación:\n", src.transform)
    print("Versiones reducidas (factores):", src.overviews(1))
    vista = src.read(1, out_shape=(src.height // 16, src.width // 16))   # lee solo la versión 1:16

plt.imshow(vista, cmap="terrain")
plt.colorbar(label="Elevación (m)")
plt.title("Vista rápida desde la versión reducida 1:16")
plt.show()
""")

nb.md(r"""
`rasterio` es la interfaz de Python a GDAL: lee y escribe casi cualquier formato ráster. **rioxarray** monta rasterio sobre **xarray**: el ráster se convierte en un `DataArray` con coordenadas `x` e `y`, y los métodos espaciales quedan en el accesor `.rio`. Es la forma más cómoda de trabajar y la que conecta con el cuaderno 10.

## 2. Mosaico de teselas

El área de estudio (0°–2° N, 78°–76° W) ocupa cuatro teselas. `merge_arrays` las une en un solo ráster. Con `masked=True`, las celdas sin datos se vuelven `NaN`.
""")

nb.code(r"""
teselas = [rioxarray.open_rasterio(tesela_copernicus(lat, lon), masked=True).squeeze("band", drop=True)
           for lat in (0, 1) for lon in (77, 78)]
dem = merge_arrays(teselas)
dem.name = "elevacion"
print(dem.shape, dem.rio.crs, f"{dem.nbytes / 1e6:.0f} MB")
dem
""")

nb.md(r"""
Son 52 millones de celdas en grados. Para medir pendientes necesitamos metros, así que reproyectamos a MAGNA-SIRGAS Origen-Nacional (`EPSG:9377`). Para el análisis regional usamos celdas de **90 m**: el archivo pesa nueve veces menos y basta para comparar municipios. El método de remuestreo importa: `bilinear` o `average` para variables continuas como la elevación; `nearest` o `mode` para categorías.
""")

nb.code(r"""
dem90 = dem.rio.reproject(9377, resolution=90, resampling=Resampling.average)
print(dem90.shape, dem90.rio.resolution(), f"{dem90.nbytes / 1e6:.0f} MB")

fig, ax = plt.subplots(figsize=(6, 5.5))
dem90.plot(ax=ax, cmap="terrain", vmin=0, vmax=4500, cbar_kwargs={"label": "Elevación (m)"})
ax.set_title("Copernicus GLO-30 remuestreado a 90 m (EPSG:9377)")
ax.set_aspect("equal")
ax.set_axis_off()
plt.show()
""")

nb.md(r"""
## 3. Pendiente y sombreado del relieve

La **pendiente** es la tasa de cambio de la elevación. Con `np.gradient` obtenemos las derivadas en `x` y en `y` (en metros por metro) y la convertimos a grados. El **sombreado** (*hillshade*) simula la luz de un sol en el noroeste a 45° de altura: no es un dato, pero hace legible el relieve.
""")

nb.code(r"""
def pendiente_y_sombra(dem: xr.DataArray, azimut: float = 315, altura: float = 45):
    tam = abs(dem.rio.resolution()[0])
    dz_dy, dz_dx = np.gradient(dem.values, tam)            # filas (y), columnas (x)
    dz_dy = -dz_dy                                          # las filas crecen hacia el sur
    pend = np.arctan(np.hypot(dz_dx, dz_dy))
    aspecto = np.arctan2(-dz_dx, dz_dy)
    az, alt = np.radians(360 - azimut + 90), np.radians(altura)
    sombra = np.sin(alt) * np.cos(pend) + np.cos(alt) * np.sin(pend) * np.cos(az - aspecto)
    return (dem.copy(data=np.degrees(pend)).rename("pendiente"),
            dem.copy(data=np.clip(sombra, 0, 1)).rename("sombra"))

pend90, sombra90 = pendiente_y_sombra(dem90)
print(f"Pendiente media: {float(pend90.mean()):.1f}° | percentil 95: {float(pend90.quantile(0.95)):.1f}°")

fig, ax = plt.subplots(figsize=(6, 5.5))
sombra90.plot(ax=ax, cmap="gray", add_colorbar=False)
pend90.plot(ax=ax, cmap="YlOrRd", alpha=0.5, vmin=0, vmax=45, cbar_kwargs={"label": "Pendiente (°)"})
ax.set_title("Pendiente sobre sombreado")
ax.set_aspect("equal")
ax.set_axis_off()
plt.show()
""")

nb.md(r"""
:::{note} La resolución cambia la pendiente
Una celda de 90 m promedia el relieve: las laderas cortas y empinadas se suavizan. Con celdas de 30 m la pendiente media sale mayor. Para comparar lugares, use siempre la misma resolución, y para estudios de detalle, la más fina disponible.
:::

## 4. Recortar con un polígono: el municipio de Mocoa

Los municipios con código DIVIPOLA salen de `ungrd.cargar_municipios()`, que hace los pasos del cuaderno 08. `rio.clip` recorta el ráster a la forma del polígono (las celdas de fuera quedan `NaN`). Para Mocoa usamos la resolución completa de 30 m.
""")

nb.code(r"""
mun = ungrd.cargar_municipios().to_crs(9377)
mocoa = mun[mun["divipola"] == "86001"]

dem_mocoa = (dem.rio.clip(mocoa.to_crs(4326).geometry)
                .rio.reproject(9377, resolution=30, resampling=Resampling.bilinear))
pend_mocoa, sombra_mocoa = pendiente_y_sombra(dem_mocoa)
print(f"Mocoa: {float(mocoa['area_km2'].iloc[0]):,.0f} km², elevación de "
      f"{float(dem_mocoa.min()):.0f} a {float(dem_mocoa.max()):.0f} m, pendiente media {float(pend_mocoa.mean()):.1f}°")
""")

nb.md(r"""
## 5. Reclasificar y medir áreas

Para zonificar, la pendiente continua se agrupa en clases. Usamos rangos habituales en los estudios de amenaza por movimientos en masa (los cortes exactos cambian entre metodologías). `np.digitize` asigna a cada celda el número de su clase; cada celda de 30 m equivale a 900 m².
""")

nb.code(r"""
cortes = [5, 15, 30]
nombres = ["Plana (<5°)", "Suave (5–15°)", "Moderada (15–30°)", "Fuerte (>30°)"]
valores = pend_mocoa.values
validas = ~np.isnan(valores)
clase = np.digitize(valores[validas], cortes)

area_km2 = pd.Series(np.bincount(clase, minlength=4) * 30 * 30 / 1e6, index=nombres)
print(pd.DataFrame({"km2": area_km2.round(1), "%": (100 * area_km2 / area_km2.sum()).round(1)}))
""")

nb.code(r"""
from matplotlib.colors import ListedColormap, BoundaryNorm

clases = pend_mocoa.copy(data=np.where(validas, np.digitize(valores, cortes), np.nan))
fig, ax = plt.subplots(figsize=(7, 6))
sombra_mocoa.plot(ax=ax, cmap="gray", add_colorbar=False)
im = clases.plot(ax=ax, cmap=ListedColormap(["#ffffcc", "#fed976", "#fd8d3c", "#bd0026"]),
                 norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5], 4), alpha=0.6, add_colorbar=False)
cb = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3], shrink=0.7)
cb.ax.set_yticklabels(nombres)
cab = ungrd.cargar_divipola().query("divipola == '86001'")
x, y = gpd.points_from_xy(cab["longitud"], cab["latitud"], crs=4326).to_crs(9377)[0].coords[0]
ax.plot(x, y, "k*", ms=12)
ax.annotate("Cabecera", (x, y), xytext=(8, -12), textcoords="offset points")
ax.set_title("Mocoa: clases de pendiente (30 m)")
ax.set_aspect("equal")
ax.set_axis_off()
plt.show()
""")

nb.md(r"""
La cabecera está en el piedemonte, donde la pendiente baja bruscamente. Ahí desembocan los ríos Mocoa, Sangoyaco y Mulato, que bajan de laderas de más de 30°: esa transición explica por qué los flujos de 2017 llegaron con tanta energía a la zona urbana.

## 6. Valores en puntos

Para leer el ráster en una lista de puntos, `sel` con `method="nearest"` y dos `DataArray` que comparten la dimensión `punto` devuelve un valor por par de coordenadas (y no la cuadrícula de todas las combinaciones).
""")

nb.code(r"""
area = box(-78, 0, -76, 2)
cab = ungrd.cargar_divipola()
cab = gpd.GeoDataFrame(cab, geometry=gpd.points_from_xy(cab["longitud"], cab["latitud"]), crs=4326)
cab = cab[cab.within(area)].to_crs(9377)

cab["elev_m"] = dem90.sel(x=xr.DataArray(cab.geometry.x, dims="punto"),
                          y=xr.DataArray(cab.geometry.y, dims="punto"), method="nearest").values
print(cab.set_index("municipio_dane").loc[["PASTO", "IPIALES", "MOCOA"], "elev_m"].round(0))
cab.sort_values("elev_m", ascending=False)[["municipio_dane", "departamento_dane", "elev_m"]].round(0).head(4)
""")

nb.md(r"""
Pasto (unos 2500 m), Ipiales (unos 2900 m) y Mocoa (unos 600 m) salen como se espera, y las cabeceras más altas están en el altiplano nariñense, por encima de 3000 m. Siempre compruebe así unos pocos valores conocidos: un error de CRS o de orden de coordenadas daría elevaciones absurdas.

## 7. Estadísticas zonales: un resumen por polígono

Recortar el ráster polígono por polígono funciona, pero es lento con cientos de polígonos. Es más rápido **rasterizar** los polígonos: crear un ráster con el número de cada municipio en sus celdas y luego agrupar con pandas, como en el cuaderno 05.
""")

nb.code(r"""
from rasterio import features

zona = mun[mun.to_crs(4326).within(area)].reset_index(drop=True)
etiquetas = features.rasterize(((g, i + 1) for i, g in enumerate(zona.geometry)),
                               out_shape=pend90.shape, transform=pend90.rio.transform(), fill=0)

# id de la celda = posición del municipio en `zona` (0 = fuera de todo municipio, se descarta)
celdas = pd.DataFrame({"id": etiquetas.ravel() - 1, "pend": pend90.values.ravel()}).query("id >= 0").dropna()
zonal = celdas.groupby("id")["pend"].agg(pend_media="mean",
                                         pct_fuerte=lambda p: 100 * (p > 30).mean())
zona = zona.join(zonal)                  # une por el índice: posición del municipio
print(len(zona), "municipios completos dentro del área")
zona.sort_values("pend_media", ascending=False)[["municipio_dane", "departamento_dane", "pend_media", "pct_fuerte"]].round(1).head()
""")

nb.md(r"""
Ahora la pregunta del cuaderno. Contamos los movimientos en masa de cada municipio (cuaderno 08) y los relacionamos con la pendiente por correlación de rangos (cuaderno 07).
""")

nb.code(r"""
e = ungrd.cargar_emergencias()
mm = e[e["evento"] == "MOVIMIENTO EN MASA"].groupby("divipola").size().rename("mov_masa")
zona = zona.join(mm, on="divipola").fillna({"mov_masa": 0})
zona["mm_1000km2"] = zona["mov_masa"] / zona["area_km2"] * 1000

rho, p = stats.spearmanr(zona["pend_media"], zona["mm_1000km2"])
print(f"Spearman entre pendiente media y movimientos en masa por 1000 km²: {rho:.2f} (p = {p:.3f})")

fig, ax = plt.subplots(figsize=(6, 4))
for depto, g in zona.groupby("departamento_dane"):
    ax.scatter(g["pend_media"], g["mm_1000km2"], s=25, label=depto.title())
ax.legend(fontsize=8)
for _, f in zona.nlargest(4, "mm_1000km2").iterrows():
    ax.annotate(str(f["municipio_dane"]).title(), (f["pend_media"], f["mm_1000km2"]), fontsize=7,
                xytext=(4, 2), textcoords="offset points")
ax.set_xlabel("Pendiente media (°, celdas de 90 m)")
ax.set_ylabel("Movimientos en masa por 1000 km²\n(reportes 2019–2025)")
plt.show()
""")

nb.md(r"""
La asociación es débil y, con 68 municipios, no es significativa: hay municipios muy empinados casi sin reportes. La pendiente es una condición necesaria, pero no suficiente: también cuentan la geología, la lluvia, la ocupación del territorio y, sobre todo en estos datos, **qué tanto reporta cada municipio**. Un modelo de susceptibilidad serio combina todas esas variables; la [metodología del Servicio Geológico Colombiano](https://www2.sgc.gov.co/ProgramasDeInvestigacion/geoamenazas/Paginas/Metodologias.aspx) es la referencia nacional.

## 8. Combinar rásteres de distinta resolución: la lluvia

La lluvia mensual de **CHIRPS v3** (Climate Hazards Center, UCSB) también se publica como COG, con celdas de 0,05° (unos 5,5 km), sesenta veces más gruesas que las del DEM. Leemos marzo de 2017 solo para el área de estudio con `clip_box`.
""")

nb.code(r"""
url_chirps = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/cogs/chirps-v3.0.2017.03.cog"
lluvia = (rioxarray.open_rasterio(url_chirps, masked=True).squeeze("band", drop=True)
                   .rio.clip_box(-78, 0, -76, 2))
lluvia = lluvia.where(lluvia >= 0)                         # los valores negativos marcan el mar
print(lluvia.shape, lluvia.rio.resolution(), f"máximo {float(lluvia.max()):.0f} mm")
""")

nb.md(r"""
Para cruzar la lluvia con los municipios hay que llevar ambas capas a la **misma cuadrícula**. `reproject_match` remuestrea un ráster a la cuadrícula exacta de otro (CRS, extensión y tamaño de celda). Pasamos la lluvia a la cuadrícula de 90 m con `nearest`, que no inventa detalle: cada celda de 90 m toma el valor de la celda de CHIRPS que la contiene.
""")

nb.code(r"""
lluvia90 = lluvia.rio.reproject_match(pend90, resampling=Resampling.nearest)
celdas["lluvia"] = lluvia90.values.ravel()[celdas.index]
zona = zona.join(celdas.groupby("id")["lluvia"].mean().rename("lluvia_mar2017"))

fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
lluvia.plot(ax=axs[0], cmap="Blues", cbar_kwargs={"label": "mm en marzo de 2017"})
mun.to_crs(4326).boundary.plot(ax=axs[0], color="0.4", lw=0.3)
axs[0].set_xlim(-78, -76); axs[0].set_ylim(0, 2)
axs[0].set_title("CHIRPS v3, celdas de 0,05°")
zona.plot(ax=axs[1], column="lluvia_mar2017", cmap="Blues", edgecolor="0.4", lw=0.3,
          legend=True, legend_kwds={"label": "Lluvia media (mm)"})
zona[zona["divipola"] == "86001"].boundary.plot(ax=axs[1], color="red", lw=1.2)
axs[1].set_title("Media por municipio (Mocoa en rojo)")
axs[1].set_axis_off()
plt.show()
zona.loc[zona["divipola"] == "86001", ["municipio_dane", "lluvia_mar2017"]].round(0)
""")

nb.md(r"""
El piedemonte amazónico, entre Mocoa y el Caquetá, es mucho más lluvioso que el altiplano de Nariño. Ojo: un total mensual de 5 km no muestra el aguacero de la noche del 31 de marzo de 2017, que fue el detonante. Para eso hacen falta datos diarios o por hora, como los de los cuadernos 11 y 12.

## 9. Guardar como COG

Un ráster propio también puede publicarse como COG. Con `driver="COG"`, GDAL crea los bloques y las versiones reducidas.
""")

nb.code(r"""
Path("datos").mkdir(exist_ok=True)
pend_mocoa.rio.to_raster("datos/pendiente_mocoa_30m.tif", driver="COG", compress="DEFLATE")
with rasterio.open("datos/pendiente_mocoa_30m.tif") as src:
    print(src.profile["driver"], src.crs, src.res, "| versiones reducidas:", src.overviews(1))
print(f"{Path('datos/pendiente_mocoa_30m.tif').stat().st_size / 1e6:.1f} MB")
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Calcule la **orientación de las laderas** (*aspect*) del municipio de Mocoa en grados (0° = norte, en sentido horario) y haga un histograma. Pista: con `dz_dx` y `dz_dy` (este y norte positivos), `np.degrees(np.arctan2(-dz_dx, -dz_dy)) % 360` da la dirección hacia la que baja la ladera.
""")
nb.solucion(r"""
dz_dy, dz_dx = np.gradient(dem_mocoa.values, 30)
dz_dy = -dz_dy
orient = np.degrees(np.arctan2(-dz_dx, -dz_dy)) % 360
plana = pend_mocoa.values < 5
plt.hist(orient[~np.isnan(orient) & ~plana], bins=36, range=(0, 360))
plt.xticks([0, 90, 180, 270, 360], ["N", "E", "S", "O", "N"])
plt.xlabel("Orientación de la ladera")
plt.ylabel("Celdas de 30 m")
plt.show()
""")

nb.ejercicio(2, r"""
Repita la sección 5 para **Pasto** (`52001`). ¿Qué proporción de su área tiene pendiente fuerte (>30°)? Compárela con Mocoa.
""")
nb.solucion(r"""
pasto = mun[mun["divipola"] == "52001"]
dem_pasto = (dem.rio.clip(pasto.to_crs(4326).geometry)
                .rio.reproject(9377, resolution=30, resampling=Resampling.bilinear))
pend_pasto, _ = pendiente_y_sombra(dem_pasto)
v = pend_pasto.values[~np.isnan(pend_pasto.values)]
print(f"Pasto: {100 * (v > 30).mean():.1f} % del área con pendiente > 30° "
      f"(Mocoa: {100 * (valores[validas] > 30).mean():.1f} %)")
""")

nb.ejercicio(3, r"""
Compare la pendiente media de Mocoa calculada con celdas de **30 m** y de **90 m**. ¿Cuánto cambia? ¿Qué implica para un análisis que mezcle municipios calculados con resoluciones distintas?
""")
nb.solucion(r"""
p90 = float(zona.loc[zona["divipola"] == "86001", "pend_media"].iloc[0])
print(f"Pendiente media de Mocoa: {float(pend_mocoa.mean()):.1f}° a 30 m | {p90:.1f}° a 90 m")
# A 90 m la pendiente sale menor porque cada celda promedia el relieve: no mezcle resoluciones.
""")

nb.ejercicio(4, r"""
**Reto.** Ajuste una regresión binomial negativa (cuaderno 07) de `mov_masa` contra `pend_media` y `lluvia_mar2017`, usando el logaritmo del área como desplazamiento (`offset`). ¿Cuál variable tiene más peso? Discuta por qué la lluvia de un solo mes es una mala medida de la lluvia típica.
""")
nb.solucion(r"""
import statsmodels.formula.api as smf

d = zona.dropna(subset=["pend_media", "lluvia_mar2017"]).copy()
d["lluvia_100mm"] = d["lluvia_mar2017"] / 100
mod = smf.negativebinomial("mov_masa ~ pend_media + lluvia_100mm", data=d,
                           offset=np.log(d["area_km2"])).fit(disp=False)
print(np.exp(mod.params[["pend_media", "lluvia_100mm"]]).round(3))
print(mod.pvalues[["pend_media", "lluvia_100mm"]].round(3))
# exp(coef) = factor por cada grado de pendiente o cada 100 mm. Un solo mes refleja la lluvia de ese mes,
# no el régimen típico: sería mejor la climatología (cuaderno 11) o índices de lluvia extrema (cuaderno 12).
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta |
| --- | --- |
| Abrir y ver metadatos | `rasterio.open(url)`, `rioxarray.open_rasterio(url, masked=True)` |
| Mosaico | `rioxarray.merge.merge_arrays` |
| Reproyectar y remuestrear | `rio.reproject(crs, resolution=, resampling=)`, `rio.reproject_match(otro)` |
| Recortar | `rio.clip(geometrías)`, `rio.clip_box(xmin, ymin, xmax, ymax)` |
| Derivados del relieve | `np.gradient` → pendiente, orientación, sombreado |
| Reclasificar | `np.digitize`, `np.bincount` × área de la celda |
| Puntos | `sel(x=DataArray, y=DataArray, method="nearest")` |
| Zonales | `rasterio.features.rasterize` + `groupby` |
| Guardar | `rio.to_raster(..., driver="COG")` |

**Anterior:** [08 Datos vectoriales con geopandas](08-geopandas.ipynb) · **Siguiente:** [10 xarray y NetCDF](10-xarray-netcdf.ipynb).

## Para profundizar

- rioxarray. *Getting started*. <https://corteva.github.io/rioxarray/stable/getting_started/getting_started.html>
- Chudley, T. *Geospatial Scientific Computing*, semanas 4 y 7. <https://trchudley.github.io/geospatial-scientific-computing/>
- European Space Agency (2024). *Copernicus Global Digital Elevation Model*. <https://doi.org/10.5270/ESA-c5d3d65>
- Funk, C. et al. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. *Scientific Data*, 2, 150066. <https://doi.org/10.1038/sdata.2015.66>
- Horn, B. K. P. (1981). Hill shading and the reflectance map. *Proceedings of the IEEE*, 69(1), 14–47. <https://doi.org/10.1109/PROC.1981.11918>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
