from nb import Cuaderno

nb = Cuaderno("python/10-xarray-netcdf.ipynb", "xarray y NetCDF: datos climáticos en cuadrícula")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar la estructura de un `Dataset` de xarray (dimensiones, coordenadas, variables y atributos) y la convención CF;
- abrir un NetCDF remoto por OPeNDAP y leer solo el subconjunto que necesita;
- seleccionar por etiquetas (`sel`), por posición (`isel`) y por el punto más cercano;
- calcular promedios ponderados por área, climatologías y anomalías con `groupby`, y medias móviles con `rolling`;
- aplicar una operación a todas las celdas a la vez (tendencias con `polyfit`) y hacer mapas en paneles;
- guardar un NetCDF comprimido.
:::

Equivale a la parte de NetCDF del capítulo [Análisis espacial: vectores, ráster y NetCDF](https://mromerot.github.io/curso-de-r/09-espacial.html) del Curso de R. En los cuadernos 05 a 07 usamos el **Índice Oceánico de El Niño (ONI)** como dato ya hecho. La pregunta de este cuaderno: **¿podemos calcular el ONI nosotros mismos a partir de la temperatura del mar, y qué más nos dice esa temperatura sobre Colombia?**
""")

nb.code(r"""
import sys
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt
print("xarray", xr.__version__)
""")

nb.md(r"""
## 1. Anatomía de un `Dataset`

Usamos **ERSST v5** (*Extended Reconstructed Sea Surface Temperature*) de la NOAA: temperatura superficial del mar mensual desde 1854, en celdas de 2° × 2°. Es la base con la que la NOAA calcula el ONI oficial.

El archivo completo es un NetCDF de 166 MB, pero no hace falta descargarlo: el servidor THREDDS de la NOAA lo ofrece por **OPeNDAP**, un protocolo que permite abrir el archivo remoto y transferir solo lo que se pide. `open_dataset` lee nada más los metadatos.
""")

nb.code(r"""
URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.ersst.v5/sst.mnmean.nc"
ds = xr.open_dataset(URL)
ds
""")

nb.md(r"""
Las piezas de un `Dataset`:

| Pieza | En este archivo | Para qué |
| --- | --- | --- |
| **Dimensiones** | `time`, `lat`, `lon` | Los ejes de los arreglos (con su tamaño) |
| **Coordenadas** | valores de fecha, latitud y longitud | Etiquetas para seleccionar por valor, como el índice de pandas |
| **Variables** | `sst` (y `time_bnds`) | Los arreglos de datos; un `Dataset` es un diccionario de `DataArray` |
| **Atributos** | unidades, nombre largo, fuente, licencia | Metadatos. NetCDF sigue la **convención CF** (*Climate and Forecast*) para que cualquier programa los entienda |

Un `DataArray` es un arreglo de NumPy con nombres de dimensión y coordenadas. Por eso se escribe `media(dim="time")` y no `media(axis=0)`: el código dice lo que hace.
""")

nb.code(r"""
sst = ds["sst"]
print(sst.dims, sst.shape)
print("Unidades:", sst.attrs["units"], "|", sst.attrs["long_name"])
print("Latitud de", float(sst.lat[0]), "a", float(sst.lat[-1]), "| longitud de", float(sst.lon[0]), "a", float(sst.lon[-1]))
""")

nb.md(r"""
Dos detalles de este archivo que hay que conocer antes de seleccionar:

- **La latitud va de norte a sur** (88 → −88). Un corte por latitud se escribe de mayor a menor: `lat=slice(10, -10)`.
- **La longitud va de 0° a 360°**, no de −180° a 180°. Colombia (79° W a 67° W) está entre 281° y 293°.

## 2. Seleccionar: `sel`, `isel` y el punto más cercano

`sel` selecciona por **valor de coordenada** e `isel` por **posición**. Ambos aceptan valores sueltos, listas y cortes (`slice`). Busquemos la temperatura del mar en Tumaco (1,8° N, 78,8° W), en la celda más cercana:
""")

nb.code(r"""
celda = sst.sel(lat=1.8, lon=360 - 78.8, method="nearest")
print("Celda más cercana:", float(celda.lat), "N,", 360 - float(celda.lon), "W")
print("Meses sin dato desde 1950:", int(celda.sel(time=slice("1950", None)).isnull().sum()), "de",
      celda.sel(time=slice("1950", None)).size)
""")

nb.md(r"""
¡Todo vacío! Con celdas de 2°, la más cercana a Tumaco (2° N, 78° W) cae en tierra, y ERSST solo tiene datos sobre el mar: las celdas de tierra son `NaN`. Antes de interpretar un punto, compruebe que tiene datos. Usamos la celda de mar vecina, a 2° N, 80° W, unos 130 km mar adentro:
""")

nb.code(r"""
tumaco = sst.sel(lat=2, lon=360 - 80)
tumaco.sel(time=slice("1950", None)).resample(time="YS").mean().plot(figsize=(8, 3))
plt.title("Temperatura del mar frente a Tumaco, media anual")
plt.ylabel("°C")
plt.show()
""")

nb.md(r"""
Hasta ahora casi nada se ha descargado: xarray trae los datos cuando hacen falta para calcular o dibujar. Para trabajar con comodidad, cargamos en memoria (`load`) el subconjunto que vamos a usar: 1950–2025 entre 60° N y 60° S, unos 40 MB.
""")

nb.code(r"""
sst = ds["sst"].sel(time=slice("1950", "2025"), lat=slice(60, -60)).load()
print(sst.shape, f"{sst.nbytes / 1e6:.0f} MB")
""")

nb.md(r"""
## 3. Promedios ponderados por área: la región Niño 3.4

El ONI se calcula sobre la región **Niño 3.4**: 5° N–5° S, 170° W–120° W (190°–240° en esta longitud). En una cuadrícula de latitud y longitud las celdas no tienen la misma área: se achican hacia los polos en proporción al **coseno de la latitud**. Cerca del ecuador el efecto es pequeño, pero en promedios de regiones grandes, como el global, ignorar el peso da resultados sesgados.
""")

nb.code(r"""
pesos = np.cos(np.deg2rad(sst.lat))
nino34 = sst.sel(lat=slice(5, -5), lon=slice(190, 240)).weighted(pesos).mean(["lat", "lon"])

global_sin_peso = sst.mean(["lat", "lon"]).mean()
global_con_peso = sst.weighted(pesos).mean(["lat", "lon"]).mean()
print(f"Temperatura media del mar entre 60° N y 60° S: {float(global_con_peso):.2f} °C con pesos, "
      f"{float(global_sin_peso):.2f} °C sin pesos")
""")

nb.md(r"""
Sin pesos, las celdas de latitudes altas (frías) cuentan de más y la media baja más de un grado y medio.

## 4. Climatología y anomalías con `groupby`

Una **anomalía** es la diferencia con lo normal para ese mes del año. Lo normal es la **climatología**: el promedio de cada mes calendario en un periodo de referencia de 30 años (aquí 1991–2020, el vigente de la OMM). Con xarray son dos líneas: `groupby("time.month")` agrupa por mes y la resta se alinea sola, mes con mes.
""")

nb.code(r"""
clim = nino34.sel(time=slice("1991", "2020")).groupby("time.month").mean()
anom = nino34.groupby("time.month") - clim

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 3.5), gridspec_kw={"width_ratios": [1, 2.5]})
clim.plot(ax=ax1, marker="o")
ax1.set_title("Climatología Niño 3.4 (1991–2020)")
ax1.set_ylabel("°C")
anom.sel(time=slice("2010", None)).plot(ax=ax2, lw=0.8)
ax2.axhline(0, color="k", lw=0.5)
ax2.set_title("Anomalía mensual")
ax2.set_ylabel("°C")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
## 5. Media móvil: nuestro ONI

El ONI es la **media móvil de 3 meses** de la anomalía de Niño 3.4. `rolling(time=3, center=True)` asigna a cada mes el promedio con su vecino anterior y el siguiente, igual que la convención de `ungrd.cargar_oni()`, que pone cada temporada en su mes central (DJF → enero).
""")

nb.code(r"""
oni_propio = anom.rolling(time=3, center=True).mean().to_series().rename("propio")
oni_oficial = ungrd.cargar_oni().set_index("fecha")["oni"].rename("oficial")
comp = pd.concat([oni_propio, oni_oficial], axis=1).dropna()

print(f"Correlación: {comp.corr().iloc[0, 1]:.3f}")
print("Diferencia absoluta media:")
print(comp.assign(dif=(comp["propio"] - comp["oficial"]).abs())
          .groupby(pd.cut(comp.index.year, [1949, 1970, 1990, 2020, 2026]))["dif"].mean().round(2))
""")

nb.code(r"""
fig, ax = plt.subplots(figsize=(10, 3.5))
comp.loc["1980":].plot(ax=ax, lw=1)
ax.axhspan(0.5, 3, color="C3", alpha=0.07)
ax.axhspan(-3, -0.5, color="C0", alpha=0.07)
ax.set_ylim(-2.5, 2.9)
ax.set_ylabel("°C")
ax.set_title("ONI calculado con ERSST v5 frente al ONI oficial de la NOAA")
plt.show()
""")

nb.md(r"""
Coinciden casi por completo desde 1991, y se separan cada vez más hacia atrás: la diferencia media pasa de 0,1 °C a 0,4 °C antes de 1970. La razón es metodológica: la NOAA no usa una climatología fija, sino **periodos base de 30 años que se mueven cada 5 años**, para descontar el calentamiento de fondo del océano. Nosotros usamos un solo periodo, así que los años lejanos a 1991–2020 heredan esa tendencia. Es un buen recordatorio: un índice es una definición, y hay que leer la definición antes de reproducirlo.

## 6. Mapas en paneles: El Niño y La Niña

Las anomalías también se calculan **en cada celda**: el mismo `groupby` funciona con un arreglo de tres dimensiones. Con `col=` se dibuja un panel por valor de una dimensión.
""")

nb.code(r"""
clim_mapa = sst.sel(time=slice("1991", "2020")).groupby("time.month").mean()
anom_mapa = sst.groupby("time.month") - clim_mapa

casos = anom_mapa.sel(time=["1997-12-01", "2015-12-01", "2010-12-01", "2022-12-01"])
g = casos.sel(lat=slice(40, -40), lon=slice(120, 300)).plot(
    col="time", col_wrap=2, cmap="RdBu_r", vmin=-3, vmax=3, figsize=(11, 5.5),
    cbar_kwargs={"label": "Anomalía (°C)", "shrink": 0.8})
for ax, titulo in zip(g.axs.flat, ["El Niño, dic. 1997", "El Niño, dic. 2015", "La Niña, dic. 2010", "La Niña, dic. 2022"]):
    ax.set_title(titulo)
    ax.plot(360 - 74, 4.6, "k^", ms=6)           # Colombia (Bogotá)
plt.show()
""")

nb.md(r"""
El Niño calienta el Pacífico ecuatorial central y oriental, hasta la costa de Sudamérica; La Niña lo enfría. Para Colombia, El Niño suele traer menos lluvia y más incendios (cuaderno 07) y La Niña, más lluvia, inundaciones y movimientos en masa.

### Compuestos: promediar por fase

Un **compuesto** promedia todos los meses de una misma fase. El ONI oficial nos da la fase de cada mes; la agregamos como coordenada y agrupamos por ella.
""")

nb.code(r"""
fase = ungrd.cargar_oni().set_index("fecha")["fase"].astype(str)
fase = fase.reindex(anom_mapa.time.values).rename_axis("time").to_xarray()
compuesto = anom_mapa.assign_coords(fase=fase).groupby("fase").mean()

compuesto.sel(fase=["El Niño", "La Niña"], lat=slice(40, -40), lon=slice(120, 300)).plot(
    col="fase", cmap="RdBu_r", vmin=-1.5, vmax=1.5, figsize=(11, 3),
    cbar_kwargs={"label": "Anomalía media (°C)"})
plt.show()
""")

nb.md(r"""
## 7. Una operación en todas las celdas: tendencias con `polyfit`

¿Dónde se ha calentado más el mar? `polyfit` ajusta una recta en cada celda a lo largo de una dimensión: son miles de regresiones con una sola línea. Usamos la media anual 1975–2025 y expresamos la pendiente en °C por década.
""")

nb.code(r"""
anual = sst.sel(time=slice("1975", "2025")).resample(time="YS").mean()
anual = anual.assign_coords(anio=("time", anual["time.year"].values)).swap_dims({"time": "anio"})
ajuste = anual.polyfit(dim="anio", deg=1)
tendencia = ajuste["polyfit_coefficients"].sel(degree=1) * 10           # °C por década

ax = tendencia.plot(cmap="RdBu_r", vmin=-0.4, vmax=0.4, figsize=(10, 4),
                    cbar_kwargs={"label": "°C por década"})
plt.title("Tendencia de la temperatura del mar, 1975–2025 (ERSST v5)")
plt.show()

caribe = tendencia.sel(lat=slice(18, 10), lon=slice(360 - 82, 360 - 70)).mean()
pacifico_col = tendencia.sel(lat=slice(8, 0), lon=slice(360 - 82, 360 - 77)).mean()
print(f"Caribe colombiano: {float(caribe):.2f} °C/década | Pacífico colombiano: {float(pacifico_col):.2f} °C/década")
""")

nb.md(r"""
Casi todo el océano se calentó. El Pacífico oriental ecuatorial es una excepción conocida: se ha calentado menos de lo que predicen los modelos climáticos, un tema abierto de investigación (Seager *et al.*, 2019).

## 8. Guardar en NetCDF

`to_netcdf` escribe el `Dataset` con sus atributos. Con `encoding` se activa la compresión de cada variable. Agregue siempre atributos que expliquen qué hizo: el archivo debe entenderse sin el cuaderno.
""")

nb.code(r"""
salida = xr.Dataset({"anomalia": anom_mapa.sel(lat=slice(30, -30), lon=slice(240, 320)),
                     "tendencia": tendencia.sel(lat=slice(30, -30), lon=slice(240, 320))})
salida = salida.drop_vars(["month", "degree"])          # coordenadas auxiliares que ya no hacen falta
salida["anomalia"].attrs = {"units": "degC", "long_name": "Anomalía de la temperatura superficial del mar",
                            "climatologia": "1991-2020"}
salida["tendencia"].attrs = {"units": "degC/decade", "long_name": "Tendencia lineal 1975-2025"}
salida.attrs = {"fuente": "NOAA ERSST v5 vía OPeNDAP (psl.noaa.gov)", "creado_con": f"xarray {xr.__version__}"}

Path("datos").mkdir(exist_ok=True)
compresion = {v: {"zlib": True, "complevel": 4} for v in salida.data_vars}
salida.to_netcdf("datos/sst_americas.nc", encoding=compresion)

print(f"{Path('datos/sst_americas.nc').stat().st_size / 1e6:.1f} MB")
xr.open_dataset("datos/sst_americas.nc")
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Calcule el índice de la región **Niño 1+2** (0°–10° S, 90° W–80° W, frente a Ecuador y Perú) con la misma receta: promedio ponderado, anomalía respecto a 1991–2020 y media móvil de 3 meses. ¿Cómo se compara con Niño 3.4 en 1997–98, 2015–16 y 2023–24?
""")
nb.solucion(r"""
n12 = sst.sel(lat=slice(0, -10), lon=slice(270, 280)).weighted(pesos).mean(["lat", "lon"])
a12 = (n12.groupby("time.month") - n12.sel(time=slice("1991", "2020")).groupby("time.month").mean())
a12 = a12.rolling(time=3, center=True).mean()
fig, ax = plt.subplots(figsize=(10, 3))
a12.sel(time=slice("1995", None)).plot(ax=ax, label="Niño 1+2")
anom.rolling(time=3, center=True).mean().sel(time=slice("1995", None)).plot(ax=ax, label="Niño 3.4")
ax.legend()
ax.axhline(0, color="k", lw=0.5)
plt.show()
# Niño 1+2 es más variable: en 1997-98 y 2023 el calentamiento costero fue mucho mayor que en el Pacífico central.
""")

nb.ejercicio(2, r"""
¿Qué tan ligada está la temperatura del mar frente a Tumaco a El Niño? Calcule la anomalía mensual de la serie `tumaco` (sección 2, restringida a 1950–2025) y su correlación con nuestro ONI.
""")
nb.solucion(r"""
t = tumaco.sel(time=slice("1950", "2025")).load()
a_t = t.groupby("time.month") - t.sel(time=slice("1991", "2020")).groupby("time.month").mean()
d = pd.concat([a_t.to_series().rename("tumaco"), oni_propio], axis=1).dropna()
print(f"Correlación anomalía Tumaco vs ONI: {d.corr().iloc[0, 1]:.2f}")
""")

nb.ejercicio(3, r"""
Haga un mapa de la **desviación estándar** de la anomalía mensual (`anom_mapa.std("time")`) para el Pacífico tropical. ¿Dónde varía más la temperatura del mar de un año a otro?
""")
nb.solucion(r"""
anom_mapa.std("time").sel(lat=slice(30, -30), lon=slice(120, 290)).plot(cmap="viridis", figsize=(10, 3.5),
                                                                       cbar_kwargs={"label": "°C"})
plt.title("Variabilidad de la anomalía mensual, 1950–2025")
plt.show()
# El máximo está en el Pacífico ecuatorial oriental: es la huella de El Niño.
""")

nb.ejercicio(4, r"""
**Reto.** Reproduzca mejor el ONI oficial usando **periodos base móviles**: para cada año, use la climatología de los 30 años centrados en él (por ejemplo, para 1987 use 1972–2001). Simplifíquelo así: calcule climatologías para 1956–1985, 1966–1995, 1976–2005, 1986–2015 y 1991–2020, y aplique cada una a la década central. ¿Baja la diferencia con el ONI oficial?
""")
nb.solucion(r"""
partes = []
for base, decada in [((1956, 1985), (1950, 1975)), ((1966, 1995), (1976, 1985)), ((1976, 2005), (1986, 1995)),
                     ((1986, 2015), (1996, 2005)), ((1991, 2020), (2006, 2025))]:
    c = nino34.sel(time=slice(str(base[0]), str(base[1]))).groupby("time.month").mean()
    trozo = nino34.sel(time=slice(str(decada[0]), str(decada[1])))
    partes.append(trozo.groupby("time.month") - c)
anom_movil = xr.concat(partes, dim="time").rolling(time=3, center=True).mean().to_series().rename("movil")
d = pd.concat([anom_movil, oni_oficial, oni_propio], axis=1).dropna()
print("Diferencia absoluta media con el oficial:")
print(f"  climatología fija 1991–2020: {(d['propio'] - d['oficial']).abs().mean():.3f} °C")
print(f"  climatologías móviles:       {(d['movil'] - d['oficial']).abs().mean():.3f} °C")
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta |
| --- | --- |
| Abrir (local, remoto, OPeNDAP) | `xr.open_dataset(ruta_o_url)`; carga perezosa hasta `load()` |
| Seleccionar | `sel` (valores, `slice`, `method="nearest"`), `isel` (posiciones) |
| Promedios espaciales | `weighted(np.cos(np.deg2rad(lat))).mean(["lat", "lon"])` |
| Climatología y anomalías | `groupby("time.month").mean()` y resta por grupo |
| Ventanas y cambio de frecuencia | `rolling(time=3, center=True)`, `resample(time="YS")` |
| Operaciones por celda | `polyfit`, `std`, `corr`… con `dim=` |
| Mapas en paneles | `.plot(col=..., col_wrap=...)` |
| Guardar | `to_netcdf(..., encoding={var: {"zlib": True}})` |

**Anterior:** [09 Ráster con rioxarray](09-raster.ipynb) · **Siguiente:** [11 Dask y datos en la nube](11-dask-nube.ipynb).

## Para profundizar

- xarray. *User guide*. <https://docs.xarray.dev/en/stable/user-guide/>
- Project Pythia. *Pythia Foundations*, capítulos de xarray y NetCDF/CF. <https://foundations.projectpythia.org/>
- Huang, B. et al. (2017). Extended Reconstructed Sea Surface Temperature, version 5 (ERSSTv5): Upgrades, validations, and intercomparisons. *Journal of Climate*, 30(20), 8179–8205. <https://doi.org/10.1175/JCLI-D-16-0836.1>
- NOAA Climate Prediction Center. *Cold & warm episodes by season* (definición del ONI y periodos base). <https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php>
- Seager, R. et al. (2019). Strengthening tropical Pacific zonal sea surface temperature gradient consistent with rising greenhouse gases. *Nature Climate Change*, 9, 517–522. <https://doi.org/10.1038/s41558-019-0505-x>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
