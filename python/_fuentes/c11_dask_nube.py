from nb import Cuaderno

nb = Cuaderno("python/11-dask-nube.ipynb", "Dask y datos en la nube: ERA5 y CMIP6 sin descargar archivos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar la evaluación perezosa, los bloques (*chunks*) y el grafo de tareas de Dask;
- trabajar con arreglos más grandes que la memoria;
- abrir un almacén Zarr en la nube y estimar cuánto cuesta una consulta antes de hacerla;
- buscar datos en un catálogo y calcular sobre muchos conjuntos a la vez con un solo `compute`;
- construir un conjunto multimodelo de proyecciones climáticas para Colombia;
- aplicar buenas prácticas: tamaño de bloque, `persist`, límites de los servidores y Zarr local.
:::

En el cuaderno 10 cargamos 40 MB en memoria. Los datos climáticos modernos se miden en terabytes o petabytes: no caben en un computador y no tiene sentido descargarlos. La pregunta del cuaderno: **¿cuánto se calentará Colombia a finales de siglo según los modelos climáticos, y qué tan de acuerdo están entre sí?** Para responderla leeremos 24 conjuntos de datos de modelos en la nube, sin descargar un solo archivo.
""")

nb.code(r"""
import sys
from pathlib import Path
import time

if "google.colab" in sys.modules:
    %pip install -q "zarr>=3" gcsfs

import numpy as np
import pandas as pd
import xarray as xr
import dask
import dask.array as da
import matplotlib.pyplot as plt
print("dask", dask.__version__, "| xarray", xr.__version__)
""")

nb.md(r"""
## 1. Dask: dividir, planear y luego calcular

Dask parte un arreglo grande en **bloques** (*chunks*), cada uno un arreglo de NumPy que sí cabe en memoria. Las operaciones no se ejecutan de inmediato: Dask arma un **grafo de tareas** (qué hacer con cada bloque) y lo ejecuta en paralelo solo cuando se pide el resultado con `compute()`. Eso se llama **evaluación perezosa**.

Un arreglo de 25 000 × 25 000 números de doble precisión ocupa 5 GB: no cabe holgadamente en la memoria de Colab. Con Dask no hay problema:
""")

nb.code(r"""
x = da.random.default_rng(42).normal(10, 2, size=(25_000, 25_000), chunks=(5_000, 5_000))
x
""")

nb.md(r"""
La tabla muestra el tamaño total, el de cada bloque (200 MB) y el número de bloques (25). Nada se ha calculado todavía: `x` es un plan. Encadenemos operaciones y pidamos el resultado:
""")

nb.code(r"""
anomalia = x - x.mean(axis=0)           # restar la media de cada columna
resultado = (anomalia ** 2).mean()      # varianza total
print("Tareas en el grafo:", len(resultado.__dask_graph__()))

t = time.perf_counter()
valor = resultado.compute()
print(f"Varianza = {valor:.3f} (esperada: 4) en {time.perf_counter() - t:.1f} s")
""")

nb.md(r"""
Dask procesó los bloques de a pocos y en paralelo, sin tener nunca los 5 GB en memoria. Para ver el avance de un cálculo largo, envuélvalo en `with dask.diagnostics.ProgressBar():`. La misma idea funciona para leer datos: cada bloque puede ser un pedazo de archivo en la nube que se trae solo cuando hace falta.

:::{tip} Tamaño de bloque
Apunte a bloques de **50 a 200 MB**. Muy pequeños: el grafo tiene millones de tareas y la administración domina. Muy grandes: no caben varios en memoria a la vez y se pierde el paralelismo.
:::

## 2. Zarr en la nube: ERA5 completo sin descargarlo

**Zarr** es un formato para arreglos grandes diseñado para la nube: cada bloque es un objeto independiente en un almacenamiento como Google Cloud Storage o Amazon S3, y un archivo pequeño de metadatos describe el conjunto. Abrirlo es leer solo esos metadatos.

Google publica el reanálisis **ERA5** completo del ECMWF (cada hora desde 1940, celdas de 0,25°, 273 variables) como Zarr de acceso público: es el proyecto ARCO-ERA5. El eje de tiempo va de 1900 a 2050 porque el almacén reserva espacio; fuera del periodo con datos, los valores están vacíos.
""")

nb.code(r"""
t = time.perf_counter()
era5 = xr.open_zarr("gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3",
                    chunks={}, storage_options={"token": "anon"})
print(f"Abierto en {time.perf_counter() - t:.0f} s: {len(era5.data_vars)} variables, "
      f"{era5.nbytes / 1e15:.1f} PB, de {pd.Timestamp(era5.time.values[0]):%Y-%m-%d} a {pd.Timestamp(era5.time.values[-1]):%Y-%m-%d}")
t2m = era5["2m_temperature"]
t2m
""")

nb.md(r"""
3,7 **petabytes** abiertos leyendo solo los metadatos (unos segundos, o algo más si la red está lenta). Fíjese en el bloque: `(1, 721, 1440)`, **una hora del planeta entero**. Así se organizó este almacén, y esa decisión determina qué consultas son baratas:

- **Un mapa de una hora:** lee 1 bloque.
- **La serie de 30 años en un punto:** lee 263 000 bloques, uno por hora, de los que usa un solo valor.

Antes de calcular, estime el costo: cuántos bloques toca la consulta y cuántos bytes hay que traer.
""")

nb.code(r"""
def costo(arr):
    # Bytes por bloque completo x bloques que toca la selección
    n_bloques = arr.data.npartitions
    bytes_bloque = np.prod(t2m.data.chunksize) * t2m.dtype.itemsize
    return f"{n_bloques:,} bloques, ~{n_bloques * bytes_bloque / 1e9:,.1f} GB sin comprimir por leer"

colombia = dict(latitude=slice(13.5, -4.5), longitude=slice(281, 293.5))
print("Mapa de una hora:      ", costo(t2m.sel(time="2024-04-15T18:00", **colombia)))
print("Un día, cada hora:     ", costo(t2m.sel(time=slice("2024-04-15T05:00", "2024-04-16T04:00"), **colombia)))
print("Serie de 30 años, punto:", costo(t2m.sel(time=slice("1991", "2020"), latitude=4.5, longitude=286.0)))
""")

nb.md(r"""
La serie de 30 años en un solo punto obligaría a leer más de un terabyte. Para esa consulta existen copias del mismo dato organizadas por tiempo (bloques largos en el tiempo y pequeños en el espacio). En la nube, **la organización de los bloques importa tanto como el formato**.

Hagamos la consulta barata: un día completo, hora por hora, sobre Colombia. Son 24 bloques que Dask lee en paralelo.
""")

nb.code(r"""
dia = t2m.sel(time=slice("2024-04-15T05:00", "2024-04-16T04:00"), **colombia) - 273.15   # día local (UTC−5)
dia = dia.compute()

ciudades = {"Bogotá": (4.6, 285.9), "Barranquilla": (11.0, 285.2), "Leticia": (-4.2, 290.1)}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1, 1.4]})
dia.sel(time="2024-04-15T19:00").plot(ax=ax1, cmap="RdYlBu_r", cbar_kwargs={"label": "°C"})
ax1.set_title("ERA5, 15 abr. 2024, 14:00 hora local")
ax1.set_aspect("equal")
for nombre, (lat, lon) in ciudades.items():
    serie = dia.sel(latitude=lat, longitude=lon, method="nearest")
    ax2.plot((serie.time.dt.hour - 5) % 24, serie, marker=".", label=nombre)
ax2.set_xlabel("Hora local (UTC−5)")
ax2.set_ylabel("Temperatura a 2 m (°C)")
ax2.legend()
ax2.set_title("Ciclo diario")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
:::{note} Celdas de 25 km
Una celda de ERA5 promedia unos 25 × 25 km. En la cordillera eso mezcla valles, laderas y páramos, y el valor de la celda puede diferir varios grados del de una estación meteorológica. Para valores locales hay que comparar con estaciones y corregir el sesgo.
:::

## 3. Catálogos: encontrar datos sin conocer las rutas

Los modelos climáticos del **CMIP6** (la base del Sexto Informe del IPCC) están en Google Cloud como Zarr, gracias al proyecto Pangeo. Un **catálogo** en CSV lista medio millón de conjuntos con sus atributos: modelo (`source_id`), escenario (`experiment_id`), miembro del ensamble (`member_id`), tabla de frecuencia (`table_id`), variable y ruta (`zstore`). Buscarlos es un filtro de pandas, como en el cuaderno 04.
""")

nb.code(r"""
catalogo = pd.read_csv("https://storage.googleapis.com/cmip6/pangeo-cmip6.csv",
                       usecols=["source_id", "experiment_id", "member_id", "table_id",
                                "variable_id", "zstore", "version"])
print(f"{len(catalogo):,} conjuntos en el catálogo")

modelos = ["ACCESS-CM2", "CanESM5", "EC-Earth3", "IPSL-CM6A-LR", "MIROC6", "MPI-ESM1-2-HR",
           "MRI-ESM2-0", "NorESM2-MM"]
sel = (catalogo.query("table_id == 'Amon' and variable_id == 'tas' and member_id == 'r1i1p1f1'"
                      " and experiment_id in ['historical', 'ssp245', 'ssp585'] and source_id in @modelos")
               .sort_values("version").groupby(["source_id", "experiment_id"]).tail(1))  # versión más reciente
sel.pivot(index="source_id", columns="experiment_id", values="version")
""")

nb.md(r"""
- `Amon` = valores mensuales de la atmósfera; `tas` = temperatura del aire cerca de la superficie.
- `r1i1p1f1` = la primera simulación de cada modelo (cada modelo corre varias con condiciones iniciales distintas).
- **Escenarios:** `historical` (1850–2014, forzamientos observados), `ssp245` (emisiones intermedias) y `ssp585` (emisiones muy altas).

## 4. Un conjunto multimodelo con un solo `compute`

Abrimos los 24 conjuntos de forma perezosa. Cada modelo tiene su propia malla, su calendario y sus rarezas (algunos traen el tiempo desordenado), así que una función pequeña los normaliza. Luego definimos las medias de cada periodo y **pedimos todo junto**: Dask lee en paralelo solo los bloques necesarios.
""")

nb.code(r"""
def abrir_cmip6(zstore: str, var: str = "tas") -> xr.DataArray:
    ds = xr.open_zarr(zstore, storage_options={"token": "anon"},
                      decode_times=xr.coders.CFDatetimeCoder(use_cftime=True))   # calendarios de modelo
    d = ds[var].sortby("time")
    return d.sel(lat=slice(-5, 14), lon=slice(280, 294))       # caja de Colombia, longitud 0–360

periodos = {"historical": ("1981", "2010"), "ssp245": ("2071", "2100"), "ssp585": ("2071", "2100")}
perezosos = {}
for _, f in sel.iterrows():
    d = abrir_cmip6(f["zstore"])
    perezosos[(f["source_id"], f["experiment_id"])] = d.sel(time=slice(*periodos[f["experiment_id"]])).mean("time")

t = time.perf_counter()
(medias,) = dask.compute(perezosos)
print(f"{len(medias)} medias de 30 años calculadas en {time.perf_counter() - t:.0f} s")
""")

nb.md(r"""
Las mallas son distintas (de unos 70 km a casi 300 km), así que para combinarlas interpolamos todo a una malla común de 1°. Luego calculamos el **cambio** de cada modelo respecto a su propio periodo histórico: los modelos tienen sesgos, pero el cambio es más robusto que el valor absoluto.
""")

nb.code(r"""
malla = dict(lat=np.arange(-4.5, 13.6, 1.0), lon=np.arange(280.5, 293.6, 1.0))
cambio = {}
for (modelo, esc), m in medias.items():
    if esc != "historical":
        cambio[(modelo, esc)] = (m - medias[(modelo, "historical")]).interp(**malla)

ens = xr.concat([xr.concat([cambio[(mo, esc)] for mo in modelos], dim=pd.Index(modelos, name="modelo"))
                 for esc in ["ssp245", "ssp585"]], dim=pd.Index(["ssp245", "ssp585"], name="escenario"))
ens = ens.drop_vars("height", errors="ignore").rename("cambio_tas")
ens.attrs = {"units": "°C", "long_name": "Cambio de temperatura 2071–2100 frente a 1981–2010"}
print(ens.sizes)
""")

nb.code(r"""
fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
for ax, esc in zip(axs[:2], ["ssp245", "ssp585"]):
    ens.sel(escenario=esc).mean("modelo").plot(ax=ax, cmap="Reds", vmin=1, vmax=6,
                                               cbar_kwargs={"label": "°C"})
    ax.set_title(f"Media de 8 modelos, {esc.upper()}")
    ax.set_aspect("equal")

prom = ens.mean(["lat", "lon"]).to_pandas().T.sort_values("ssp585")
prom.plot.barh(ax=axs[2], color=["#fdae61", "#d7191c"])
axs[2].set_xlabel("Calentamiento medio en la caja de Colombia (°C)")
axs[2].set_ylabel("")
axs[2].set_title("Cada modelo")
fig.tight_layout()
plt.show()
print(prom.describe().loc[["mean", "min", "max"]].round(1))
""")

nb.md(r"""
Todos los modelos calientan Colombia, pero con un rango amplio: para emisiones muy altas, de unos 3 °C a más de 6 °C. Los que más calientan (CanESM5, ACCESS-CM2 e IPSL-CM6A-LR) tienen una sensibilidad climática por encima del rango probable que evaluó el IPCC (2,5 a 4 °C de calentamiento por duplicar el CO₂): son parte de los llamados *hot models*. Por eso el IPCC no promedia los modelos sin más: los pondera o los acota con el calentamiento observado. La lección práctica: **use siempre varios modelos y muestre el rango**, no un solo número.

## 5. Buenas prácticas

| Práctica | Por qué |
| --- | --- |
| Estime el costo antes de `compute()` (`npartitions`, `nbytes`) | Una consulta mal orientada puede leer terabytes |
| Junte los cálculos en un solo `dask.compute(...)` | Lee cada bloque una vez y paraleliza todo |
| Use `persist()` para resultados intermedios que reutilizará | Quedan en memoria y no se recalculan |
| No haga `.values` ni `float()` dentro de un bucle | Cada uno dispara un `compute` separado |
| Para cálculos grandes, use `dask.distributed.Client()` | Da un tablero para ver el progreso y la memoria |
| Respete los límites de los servidores | |

El último punto merece un ejemplo. La lluvia CHIRPS del cuaderno 09 está en un servidor web de la Universidad de California en Santa Bárbara, no en un almacenamiento de nube. Si se le piden decenas de archivos en paralelo, responde con el error **HTTP 429** (*Too Many Requests*). Con servidores así, lea en secuencia, guarde una copia local y no repita la descarga. Los almacenamientos de nube (Google Cloud Storage, Amazon S3) sí están hechos para miles de lecturas en paralelo.

## 6. Guardar en Zarr local

Zarr también sirve en el disco local: es rápido, comprimido y se puede leer por bloques. Guardamos el conjunto multimodelo para usarlo después sin volver a la nube.
""")

nb.code(r"""
Path("datos").mkdir(exist_ok=True)
ens.to_dataset().to_zarr("datos/cmip6_colombia_tas.zarr", mode="w", zarr_format=2)   # formato 2: lo leen todas las versiones
xr.open_zarr("datos/cmip6_colombia_tas.zarr")
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Cambie el tamaño de bloque del arreglo de la sección 1 a `(1_000, 1_000)` y a `(25_000, 1_000)`. ¿Cuántas tareas tiene el grafo en cada caso y cuánto tarda el cálculo?
""")
nb.solucion(r"""
for bloques in [(1_000, 1_000), (25_000, 1_000), (5_000, 5_000)]:
    y = da.random.default_rng(42).normal(10, 2, size=(25_000, 25_000), chunks=bloques)
    r = ((y - y.mean(axis=0)) ** 2).mean()
    t = time.perf_counter()
    r.compute()
    print(f"Bloques {bloques}: {len(r.__dask_graph__()):>6,} tareas, {time.perf_counter() - t:.1f} s")
""")

nb.ejercicio(2, r"""
Con ERA5, compare la temperatura de las 14:00 hora local (19:00 UTC) del 15 de abril de 2024 con la del 15 de abril de 1984 sobre Colombia. Antes de calcular, use la función `costo` para verificar que solo lee dos bloques.
""")
nb.solucion(r"""
a = t2m.sel(time="2024-04-15T19:00", **colombia)
b = t2m.sel(time="1984-04-15T19:00", **colombia)
print(costo(a), "|", costo(b))
dif = (a - b).compute()
dif.plot(cmap="RdBu_r", center=0, cbar_kwargs={"label": "°C"})
plt.title("Diferencia 2024 − 1984 (una sola hora: es tiempo, no clima)")
plt.gca().set_aspect("equal")
plt.show()
""")

nb.ejercicio(3, r"""
Repita la sección 4 con la **precipitación** (`pr`, en kg m⁻² s⁻¹) y exprese el cambio en **porcentaje** respecto al periodo histórico. ¿Están de acuerdo los modelos sobre el signo del cambio en Colombia?
""")
nb.solucion(r"""
sel_pr = (catalogo.query("table_id == 'Amon' and variable_id == 'pr' and member_id == 'r1i1p1f1'"
                         " and experiment_id in ['historical', 'ssp585'] and source_id in @modelos")
                  .sort_values("version").groupby(["source_id", "experiment_id"]).tail(1))
perez = {(f["source_id"], f["experiment_id"]):
         abrir_cmip6(f["zstore"], "pr").sel(time=slice(*periodos[f["experiment_id"]])).mean(["time", "lat", "lon"])
         for _, f in sel_pr.iterrows()}
(pr,) = dask.compute(perez)
pct = pd.Series({mo: 100 * (float(pr[(mo, "ssp585")]) / float(pr[(mo, "historical")]) - 1)
                 for mo in modelos if (mo, "ssp585") in pr and (mo, "historical") in pr})
print(pct.round(1).sort_values())
# A diferencia de la temperatura, los modelos no coinciden en el signo: la incertidumbre en lluvia es mucho mayor.
""")

nb.ejercicio(4, r"""
**Reto.** Calcule la serie anual 1950–2100 de la temperatura media en la caja de Colombia para un modelo (`MPI-ESM1-2-HR`) y los escenarios `ssp245` y `ssp585`, uniendo el periodo histórico con cada escenario. Antes de calcular, revise con `npartitions` cuántos bloques lee. Grafique las dos trayectorias.
""")
nb.solucion(r"""
fig, ax = plt.subplots(figsize=(9, 3.5))
filas = sel[sel["source_id"] == "MPI-ESM1-2-HR"].set_index("experiment_id")["zstore"]
hist = abrir_cmip6(filas["historical"]).sel(time=slice("1950", None))
for esc, color in [("ssp245", "#fdae61"), ("ssp585", "#d7191c")]:
    serie = xr.concat([hist, abrir_cmip6(filas[esc])], dim="time").mean(["lat", "lon"])
    print(esc, "bloques:", serie.data.npartitions)
    anual = (serie.groupby("time.year").mean() - 273.15).compute()
    ax.plot(anual.year, anual, color=color, label=esc)
ax.set_ylabel("°C")
ax.legend()
ax.set_title("MPI-ESM1-2-HR: temperatura media en la caja de Colombia")
plt.show()
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta |
| --- | --- |
| Arreglos más grandes que la memoria | `dask.array` con `chunks=`; `compute()` al final |
| Ver el progreso | `with dask.diagnostics.ProgressBar():`, o el tablero de `dask.distributed.Client` |
| Abrir Zarr en la nube | `xr.open_zarr("gs://...", storage_options={"token": "anon"})` |
| Estimar el costo | `arr.data.npartitions`, `chunksize`, `nbytes` |
| Buscar en catálogos | CSV o STAC + filtros de pandas |
| Calcular muchos conjuntos a la vez | Diccionario de resultados perezosos + `dask.compute(dic)` |
| Calendarios de modelos | `decode_times=xr.coders.CFDatetimeCoder(use_cftime=True)` |
| Guardar | `to_zarr()` local o en la nube |

**Anterior:** [10 xarray y NetCDF](10-xarray-netcdf.ipynb) · **Siguiente:** [12 Índices de extremos climáticos con xclim](12-xclim-extremos.ipynb).

## Para profundizar

- Dask. *Dask Array* y *Best practices*. <https://docs.dask.org/en/stable/array-best-practices.html>
- Project Pythia. *Dask Cookbook* y *CMIP6 Cookbook*. <https://projectpythia.org/dask-cookbook/>
- Carver, R. W. y Merose, A. (2023). ARCO-ERA5: An analysis-ready cloud-optimized reanalysis dataset. *22nd Conference on AI for Environmental Science*, AMS. <https://github.com/google-research/arco-era5>
- Eyring, V. et al. (2016). Overview of the Coupled Model Intercomparison Project Phase 6 (CMIP6). *Geoscientific Model Development*, 9, 1937–1958. <https://doi.org/10.5194/gmd-9-1937-2016>
- Hausfather, Z. et al. (2022). Climate simulations: recognize the 'hot model' problem. *Nature*, 605, 26–29. <https://doi.org/10.1038/d41586-022-01192-2>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
