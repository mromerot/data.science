from nb import Cuaderno

nb = Cuaderno("python/12-xclim-extremos.ipynb", "Índices de extremos climáticos con xclim")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- consultar una API de datos diarios, respetar sus límites y organizar las series en un `Dataset` con metadatos CF;
- revisar la homogeneidad de una serie antes de buscar tendencias;
- calcular índices de extremos de temperatura y precipitación con **xclim** (umbrales fijos y percentiles);
- calcular el índice estandarizado de precipitación (SPI) y relacionarlo con El Niño;
- estimar tendencias de los índices con Mann-Kendall y la pendiente de Sen;
- guardar los índices con sus metadatos.
:::

Los cuadernos 07 a 11 trabajaron con promedios. Pero el riesgo de desastres viene de los **extremos**: el día más caluroso, la racha más larga sin lluvia, el aguacero de cinco días. La pregunta del cuaderno: **¿se han vuelto más frecuentes los extremos de calor y de lluvia en cuatro ciudades colombianas desde 1981?** Elegimos ciudades con climas muy distintos: Montería (Caribe húmedo), Riohacha (Caribe seco), Bogotá (altiplano) y Mocoa (piedemonte amazónico).

Los índices siguen las definiciones del **ETCCDI** (*Expert Team on Climate Change Detection and Indices*), las mismas que usa el IPCC. [xclim](https://xclim.readthedocs.io/), del consorcio Ouranos, las implementa sobre xarray con control de unidades y de datos faltantes.
""")

nb.code(r"""
import sys
from pathlib import Path
import json
import urllib.request
import urllib.parse

if "google.colab" in sys.modules:
    %pip install -q xclim

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="xclim")   # avisos de metadatos CF

import ungrd
import numpy as np
import pandas as pd
import xarray as xr
import matplotlib.pyplot as plt
from scipy import stats
import xclim
from xclim import atmos
from xclim.core.calendar import percentile_doy
print("xclim", xclim.__version__)
""")

nb.md(r"""
## 1. Datos diarios desde una API

[Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) ofrece series diarias desde 1940 para cualquier punto del planeta, sin registro, a partir de reanálisis como ERA5 (cuaderno 11). Es gratuito para uso no comercial y sus datos tienen licencia CC BY 4.0.

Una solicitud es una URL con parámetros; la respuesta es JSON. Pidamos un año de Montería:
""")

nb.code(r"""
CIUDADES = {"Montería": (8.75, -75.88), "Riohacha": (11.54, -72.91),
            "Bogotá": (4.61, -74.08), "Mocoa": (1.15, -76.65)}

def open_meteo(lats, lons, inicio, fin, modelo="era5"):
    params = {"latitude": ",".join(map(str, lats)), "longitude": ",".join(map(str, lons)),
              "start_date": inicio, "end_date": fin, "timezone": "America/Bogota", "models": modelo,
              "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum"}
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            datos = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Open-Meteo respondió {e.code}: {e.read().decode()[:200]}") from None
    return datos if isinstance(datos, list) else [datos]

prueba = open_meteo([8.75], [-75.88], "2024-01-01", "2024-12-31")[0]
print("Claves:", list(prueba))
print("Celda:", prueba["latitude"], prueba["longitude"], "| elevación:", prueba["elevation"], "m")
print("Unidades:", prueba["daily_units"])
pd.DataFrame(prueba["daily"]).head(3)
""")

nb.md(r"""
:::{warning} Los límites de una API gratuita
Open-Meteo permite 600 llamadas por minuto, 5000 por hora y 10 000 por día, pero **una solicitud larga cuenta como muchas llamadas**: el peso crece con los días, las variables y los puntos pedidos. 45 años de cuatro ciudades pesan cientos de llamadas, y repetir la descarga unas pocas veces agota el límite de la hora (error HTTP 429). Por eso, para series largas:

1. descargue una sola vez,
2. guarde una copia local,
3. cite la fuente y la fecha de descarga.
:::

Este libro hizo esa descarga con el script [`descargar_open_meteo.py`](https://github.com/mromerot/data.science/blob/main/python/_fuentes/descargar_open_meteo.py) (diciembre de 2026) y publica la copia en el repositorio. La leemos y la pasamos a un `Dataset` con dimensiones `ciudad` y `time`.
""")

nb.code(r"""
ruta = Path("datos/open_meteo_diario.csv.gz")
if not ruta.exists():
    ruta.parent.mkdir(exist_ok=True)
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/datos/open_meteo_diario.csv.gz", ruta)
diario = pd.read_csv(ruta, parse_dates=["time"])
print(diario.groupby(["modelo", "ciudad"]).size())

def a_dataset(tabla):
    orden = [c for c in CIUDADES if c in set(tabla["ciudad"])] + sorted(set(tabla["ciudad"]) - set(CIUDADES))
    ds = tabla.set_index(["ciudad", "time"])[["tasmax", "tasmin", "pr"]].to_xarray().reindex(ciudad=orden)
    ds["elevacion"] = tabla.groupby("ciudad")["elevacion"].first().to_xarray()
    # Metadatos CF: xclim los usa para verificar unidades y tipo de variable
    ds["tasmax"].attrs = {"units": "degC", "standard_name": "air_temperature", "cell_methods": "time: maximum"}
    ds["tasmin"].attrs = {"units": "degC", "standard_name": "air_temperature", "cell_methods": "time: minimum"}
    ds["pr"].attrs = {"units": "mm/d", "standard_name": "precipitation_flux"}
    return ds

ds = a_dataset(diario[diario["modelo"] == "era5"])
print(ds.sizes, "| faltantes:", int(ds[["tasmax", "tasmin", "pr"]].to_dataarray().isnull().sum()))
ds["elevacion"].to_pandas()
""")

nb.md(r"""
La elevación es la de la celda del reanálisis (unos 25 km), no la de la ciudad. En Bogotá coincide bien; en ciudades de ladera puede diferir cientos de metros.

## 2. Antes de buscar tendencias: ¿la serie es homogénea?

Una tendencia solo es creíble si la serie se midió siempre de la misma forma. Un cambio de instrumento, de lugar o de modelo crea un **salto artificial** que parece una tendencia.

En la descarga pedimos `models=era5`. Si no se especifica, Open-Meteo usa `best_match`, que combina en cada fecha el modelo disponible de mejor resolución. La copia incluye también esa versión para Riohacha. Comparemos:
""")

nb.code(r"""
mejor = a_dataset(diario[diario["modelo"] == "best_match"])

anual = pd.DataFrame({
    "ERA5": ds["tasmax"].sel(ciudad="Riohacha").resample(time="YS").mean().to_series(),
    "best_match": mejor["tasmax"].sel(ciudad="Riohacha").resample(time="YS").mean().to_series()})
ax = anual.set_axis(anual.index.year).plot(marker=".", figsize=(9, 3.2))
ax.axvline(2017, color="0.5", ls="--")
ax.set_ylabel("Tmáx media anual (°C)")
ax.set_title("Riohacha: la misma variable con dos fuentes")
plt.show()
print((anual.loc["2017":].mean() - anual.loc[:"2016"].mean()).round(2).rename("cambio 2017–2025 menos 1981–2016 (°C)"))
""")

nb.md(r"""
Con `best_match`, la Tmáx media de 2017–2025 supera en 2,3 °C a la de 1981–2016; con ERA5, en 0,7 °C. La diferencia aparece de golpe en 2017, cuando Open-Meteo empieza a usar otro modelo de mayor resolución: ese salto no es clima. ERA5 usa un solo sistema de asimilación para todo el periodo. **Use siempre series construidas de forma homogénea** y, si combina fuentes, verifique los empalmes.

## 3. Cómo funciona xclim

xclim ofrece **indicadores** (`xclim.atmos`, `xclim.land`…) que:

- verifican las **unidades** y las convierten: un umbral se escribe `"35 degC"` o `"308.15 K"` y da lo mismo;
- revisan los **datos faltantes**: si un año tiene días sin dato, el índice de ese año queda vacío en lugar de salir sesgado;
- devuelven el resultado con **metadatos CF** completos (nombre, descripción, unidades, historia).

Desde la versión 1.0, cada indicador devuelve un `Dataset` con una variable que lleva su nombre.
""")

nb.code(r"""
txx = atmos.tx_max(ds["tasmax"], freq="YS")["tx_max"]
print({k: txx.attrs[k] for k in ["long_name", "description", "units"]})
txx.to_pandas().T.describe().loc[["mean", "min", "max"]].round(1)
""")

nb.md(r"""
xclim devolvió kelvin (la unidad canónica de temperatura). Para presentarla basta convertir con `xclim.core.units.convert_units_to`. Lo haremos en una función que además saca la variable del `Dataset`:
""")

nb.code(r"""
from xclim.core.units import convert_units_to

def indice(indicador, unidades=None, **kwargs):
    salida = indicador(**kwargs)
    da = salida[list(salida.data_vars)[0]]
    return convert_units_to(da, unidades) if unidades else da

txx = indice(atmos.tx_max, "degC", tasmax=ds["tasmax"], freq="YS")
dias35 = indice(atmos.tx_days_above, tasmax=ds["tasmax"], thresh="35 degC", freq="YS")
print("Días con máxima > 35 °C en Montería, por década:")
dias35.sel(ciudad="Montería").to_series().groupby(lambda f: f.year // 10 * 10).mean().round(1)
""")

nb.md(r"""
## 4. Extremos de temperatura relativos: percentiles

Un umbral fijo como 35 °C sirve en Montería, pero en Bogotá no se alcanza nunca. Los índices **relativos** comparan cada lugar consigo mismo: **TX90p** cuenta los días del año en que la máxima supera el percentil 90 de ese día del año en el periodo de referencia 1981–2010. Por construcción, en el periodo de referencia vale cerca de 36 días (el 10 % del año).

`percentile_doy` calcula el percentil de cada día del año con una ventana de 5 días alrededor.
""")

nb.code(r"""
ref = slice("1981", "2010")
p90_tx = percentile_doy(ds["tasmax"].sel(time=ref), per=90).sel(percentiles=90, drop=True)
p90_tn = percentile_doy(ds["tasmin"].sel(time=ref), per=90).sel(percentiles=90, drop=True)

ind = xr.Dataset({
    "TXx": txx,
    "TX90p": indice(atmos.tx90p, tasmax=ds["tasmax"], tasmax_per=p90_tx, freq="YS"),
    "TN90p": indice(atmos.tn90p, tasmin=ds["tasmin"], tasmin_per=p90_tn, freq="YS"),
    "WSDI": indice(atmos.warm_spell_duration_index, tasmax=ds["tasmax"], tasmax_per=p90_tx, window=6, freq="YS"),
})
ind["time"] = ind["time.year"]
ind = ind.rename(time="anio")

fig, axs = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
for ax, v, titulo in zip(axs, ["TX90p", "TN90p"], ["Días cálidos (TX90p)", "Noches cálidas (TN90p)"]):
    ind[v].to_pandas().T.plot(ax=ax, lw=1)
    ax.axhline(36.5, color="k", lw=0.6, ls=":")       # 10 % del año: valor esperado en la referencia
    ax.set_title(titulo)
    ax.set_ylabel("Días por año")
    ax.set_xlabel("")
plt.show()
""")

nb.md(r"""
- **TX90p** y **TN90p**: días o noches del año más cálidos que el percentil 90 del periodo de referencia.
- **WSDI** (*warm spell duration index*): días del año que forman parte de rachas de al menos 6 días seguidos por encima del percentil 90.

En Montería, Riohacha y Mocoa los días cálidos pasan de unos 36 al año a varias veces eso en los últimos años, con picos en los años de El Niño (1998, 2010, 2015–2016, 2023–2024). Bogotá es la excepción en las máximas, pero no en las noches: sus noches cálidas también aumentan.

## 5. Extremos de precipitación
""")

nb.code(r"""
humedos = ds["pr"].where(ds["pr"] >= 1).sel(time=ref)
p95_pr = percentile_doy(humedos, per=95, window=29).sel(percentiles=95, drop=True)   # ventana amplia: la lluvia es irregular

prec = xr.Dataset({
    "PRCPTOT": indice(atmos.precip_accumulation, pr=ds["pr"], freq="YS"),
    "Rx1day": indice(atmos.max_1day_precipitation_amount, pr=ds["pr"], freq="YS"),
    "Rx5day": indice(atmos.max_n_day_precipitation_amount, pr=ds["pr"], window=5, freq="YS"),
    "R95p_dias": indice(atmos.days_over_precip_thresh, pr=ds["pr"], pr_per=p95_pr, thresh="1 mm/d", freq="YS"),
    "CDD": indice(atmos.dry_spell_max_length, pr=ds["pr"], thresh="1 mm", window=1, freq="YS"),
})
prec["time"] = prec["time.year"]
prec = prec.rename(time="anio")
ind = ind.merge(prec)
prec.mean("anio").to_dataframe().T.round(0)
""")

nb.md(r"""
| Índice | Qué mide |
| --- | --- |
| PRCPTOT | Lluvia total del año en días húmedos (mm) |
| Rx1day, Rx5day | Mayor lluvia en 1 día y en 5 días seguidos (mm): detonantes de crecientes y deslizamientos |
| R95p_dias | Días con lluvia por encima del percentil 95 de los días húmedos |
| CDD | Racha más larga de días secos (< 1 mm): sequía meteorológica |

Mocoa duplica la lluvia extrema de Bogotá; Riohacha tiene las rachas secas más largas.

:::{warning} El reanálisis subestima los aguaceros
Una celda de 25 km promedia la lluvia: un aguacero convectivo de 150 mm en un punto puede aparecer como 40 mm en la celda. Los índices de lluvia extrema de un reanálisis sirven para comparar años y tendencias, no para diseñar obras; para eso se usan estaciones (IDEAM) y análisis de frecuencia.
:::

## 6. Sequía: el índice estandarizado de precipitación (SPI)

El **SPI** expresa la lluvia acumulada en *k* meses como desviaciones estándar respecto a lo normal para esa época del año: −1 es seco, −1,5 muy seco, −2 extremadamente seco. Se ajusta una distribución gamma a cada mes calendario en el periodo de calibración. El SPI-3 (tres meses) refleja la sequía agrícola.
""")

nb.code(r"""
pr_mes = ds["pr"].resample(time="MS").sum()
pr_mes.attrs["units"] = "mm/month"
spi3 = indice(atmos.standardized_precipitation_index, pr=pr_mes, freq="MS", window=3, dist="gamma",
              method="ML", cal_start="1981-01-01", cal_end="2010-12-31")

oni = ungrd.cargar_oni().set_index("fecha")["oni"]
tabla = spi3.to_pandas().T.join(oni).dropna()
print("Correlación entre SPI-3 y ONI (negativa: El Niño → más seco):")
print(tabla.corr()["oni"].drop("oni").round(2))

fig, ax = plt.subplots(figsize=(10, 3.2))
s = spi3.sel(ciudad="Riohacha").to_series().loc["2000":].clip(-3, 3)   # ver la nota sobre los valores extremos
ax.bar(s.index, s.where(s < 0), width=25, color="#a6611a", label="Seco")
ax.bar(s.index, s.where(s >= 0), width=25, color="#018571", label="Húmedo")
ax2 = ax.twinx()
ax2.plot(oni.loc["2000":"2025"], color="k", lw=0.8, label="ONI")
ax2.set_ylabel("ONI (°C)")
ax.set_ylabel("SPI-3")
ax.set_title("Riohacha: SPI-3 y El Niño")
ax.legend(loc="lower left", fontsize=8)
plt.show()
""")

nb.md(r"""
En Riohacha hay temporadas de tres meses sin una gota de lluvia. Con lluvia cero el SPI no está bien definido y xclim lo lleva a su límite (−8,2): por eso en el gráfico lo recortamos en −3. En zonas áridas conviene complementar el SPI con índices que incluyan la evaporación, como el SPEI (`atmos.standardized_precipitation_evapotranspiration_index`).

La correlación negativa en el Caribe y los Andes confirma lo que vimos con los incendios en el cuaderno 07: El Niño seca buena parte de Colombia. En Mocoa, del lado amazónico, la relación es más débil: la influencia de El Niño cambia de una región a otra.

## 7. Tendencias de todos los índices

Aplicamos Mann-Kendall y la pendiente de Sen (cuaderno 07) a cada índice y cada ciudad, y mostramos el cambio por década con un asterisco cuando la tendencia es significativa (p < 0,05).
""")

nb.code(r"""
def tendencia(serie):
    s = serie.dropna()
    tau, p = stats.kendalltau(s.index, s.values)
    pendiente = stats.theilslopes(s.values, s.index).slope
    return pendiente * 10, p

filas = []
for v in ind.data_vars:
    for c in ind.ciudad.values:
        pend, p = tendencia(ind[v].sel(ciudad=c).to_series())
        filas.append({"indice": v, "ciudad": c, "por_decada": pend, "p": p})
tend = pd.DataFrame(filas)

tabla = tend.pivot(index="indice", columns="ciudad", values="por_decada")
signif = tend.pivot(index="indice", columns="ciudad", values="p") < 0.05
(tabla.round(1).astype(str) + signif.map(lambda x: " *" if x else "")).loc[list(ind.data_vars), list(CIUDADES)]
""")

nb.md(r"""
Los índices de **calor** aumentan de forma significativa en Montería, Riohacha y Mocoa: más días y noches cálidos y rachas cálidas más largas. En Bogotá las máximas de ERA5 no muestran tendencia, pero las noches cálidas sí aumentan. Los índices de **lluvia** no siguen un patrón común: Montería pierde lluvia anual y gana días secos seguidos, mientras Bogotá gana lluvia y aguaceros más fuertes. Es coherente con lo que reporta el IPCC para el norte de Sudamérica: confianza alta en el aumento de los extremos cálidos y confianza baja en los cambios observados de la lluvia extrema.

Recuerde los límites: la serie anual tiene autocorrelación por El Niño (cuaderno 07), y un reanálisis de 25 km no es una estación.

## 8. Guardar los índices con sus metadatos
""")

nb.code(r"""
ind.attrs = {"fuente": "Open-Meteo, modelo ERA5 (CC BY 4.0)", "periodo_referencia": "1981-2010",
             "calculado_con": f"xclim {xclim.__version__}"}
ind.to_netcdf("datos/indices_extremos_4ciudades.nc")
reabierto = xr.open_dataset("datos/indices_extremos_4ciudades.nc")
print({k: reabierto["TX90p"].attrs[k] for k in ["long_name", "units"]})
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Calcule la **frecuencia de olas de calor** con `atmos.heat_wave_frequency` para Montería: eventos de al menos 3 días seguidos con mínima > 24 °C y máxima > 34 °C. Compare las décadas 1981–1990 y 2016–2025.
""")
nb.solucion(r"""
olas = indice(atmos.heat_wave_frequency, tasmin=ds["tasmin"].sel(ciudad="Montería"),
              tasmax=ds["tasmax"].sel(ciudad="Montería"), thresh_tasmin="24 degC",
              thresh_tasmax="34 degC", window=3, freq="YS").to_series()
olas.index = olas.index.year
print(f"1981–1990: {olas.loc[1981:1990].mean():.1f} olas por año | 2016–2025: {olas.loc[2016:2025].mean():.1f}")
""")

nb.ejercicio(2, r"""
¿Cuánto llueve en el día más lluvioso de **cada 25 años** en Mocoa? Ajuste una distribución de valores extremos generalizada (`stats.genextreme`) a la serie anual de Rx1day y calcule el valor con periodo de retorno de 25 años (`isf(1/25)`). Recuerde la advertencia de la sección 5.
""")
nb.solucion(r"""
rx1 = ind["Rx1day"].sel(ciudad="Mocoa").to_series().dropna()
c, loc, scale = stats.genextreme.fit(rx1)
print(f"Rx1day de 25 años en la celda de Mocoa: {stats.genextreme.isf(1 / 25, c, loc, scale):.0f} mm "
      f"(máximo observado 1981–2025: {rx1.max():.0f} mm)")
# En la noche del 31 de marzo de 2017 se reportaron unos 130 mm en pocas horas en la cuenca.
# Un valor de celda de 25 km es menor: sirve para comparar, no para diseñar.
""")

nb.ejercicio(3, r"""
El periodo de referencia cambia los índices relativos. Calcule TX90p de Bogotá con referencia **1996–2025** y compárelo con el de 1981–2010. ¿Por qué se reduce la tendencia aparente?
""")
nb.solucion(r"""
p90_nuevo = percentile_doy(ds["tasmax"].sel(time=slice("1996", "2025")), per=90).sel(percentiles=90, drop=True)
tx90_nuevo = indice(atmos.tx90p, tasmax=ds["tasmax"], tasmax_per=p90_nuevo, freq="YS").sel(ciudad="Bogotá")
comp = pd.DataFrame({"ref_1981_2010": ind["TX90p"].sel(ciudad="Bogotá").to_series().values,
                     "ref_1996_2025": tx90_nuevo.to_series().values}, index=ind.anio.values)
comp.plot(figsize=(8, 3))
plt.ylabel("% de días")
plt.show()
# Con un periodo de referencia más reciente (y más cálido) el percentil 90 sube: menos días lo superan.
""")

nb.ejercicio(4, r"""
**Reto.** Descargue **Cali** (3,45° N, 76,53° W) con la función `open_meteo` de la sección 1 para 1981–2025 (es una sola solicitud, de peso moderado), calcule TX90p, Rx5day y CDD, y obtenga sus tendencias como en la sección 7. Guarde la respuesta en un archivo para no repetir la descarga.
""")
nb.solucion(r"""
ruta_cali = Path("datos/open_meteo_cali.json")
if not ruta_cali.exists():
    ruta_cali.write_text(json.dumps(open_meteo([3.45], [-76.53], "1981-01-01", "2025-12-31")))
r = json.loads(ruta_cali.read_text())[0]
cali = a_dataset(pd.DataFrame(r["daily"]).rename(columns={
    "temperature_2m_max": "tasmax", "temperature_2m_min": "tasmin", "precipitation_sum": "pr"})
    .assign(ciudad="Cali", elevacion=r["elevation"], time=lambda d: pd.to_datetime(d["time"])))
p90_c = percentile_doy(cali["tasmax"].sel(time=ref), per=90).sel(percentiles=90, drop=True)
nuevos = {"TX90p": indice(atmos.tx90p, tasmax=cali["tasmax"], tasmax_per=p90_c, freq="YS"),
          "Rx5day": indice(atmos.max_n_day_precipitation_amount, pr=cali["pr"], window=5, freq="YS"),
          "CDD": indice(atmos.dry_spell_max_length, pr=cali["pr"], thresh="1 mm", window=1, freq="YS")}
for nombre, da in nuevos.items():
    s = da.sel(ciudad="Cali").to_series()
    s.index = s.index.year
    pend, p = tendencia(s)
    print(f"{nombre:7s} Cali: {pend:+.1f} por década (p = {p:.3f})")
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta |
| --- | --- |
| Series diarias por API | Solicitud con parámetros → JSON → `Dataset`; respetar límites y guardar copia |
| Homogeneidad | Fijar la fuente (`models=era5`) y buscar saltos antes de las tendencias |
| Índices de umbral fijo | `atmos.tx_days_above(thresh="35 degC")`, `dry_spell_max_length` |
| Índices relativos | `percentile_doy` + `atmos.tx90p`, `tn90p`, `warm_spell_duration_index`, `days_over_precip_thresh` |
| Máximos de lluvia | `max_1day_precipitation_amount`, `max_n_day_precipitation_amount` |
| Sequía | `standardized_precipitation_index` (SPI) |
| Unidades | Umbrales con unidades; `convert_units_to` |
| Tendencias | Mann-Kendall y Sen por índice y ciudad |

**Anterior:** [11 Dask y datos en la nube](11-dask-nube.ipynb) · **Siguiente:** [13 Proyecto reproducible](13-proyecto-reproducible.ipynb).

## Para profundizar

- xclim. *Climate indicators* (lista completa). <https://xclim.readthedocs.io/en/stable/indicators.html>
- Zhang, X. et al. (2011). Indices for monitoring changes in extremes based on daily temperature and precipitation data. *WIREs Climate Change*, 2(6), 851–870. <https://doi.org/10.1002/wcc.147>
- Bourgault, P. et al. (2023). xclim: xarray-based climate data analytics. *Journal of Open Source Software*, 8(85), 5415. <https://doi.org/10.21105/joss.05415>
- Seneviratne, S. I. et al. (2021). Weather and climate extreme events in a changing climate. En *Climate Change 2021: The Physical Science Basis* (cap. 11). IPCC. <https://doi.org/10.1017/9781009157896.013>
- McKee, T. B., Doesken, N. J. y Kleist, J. (1993). The relationship of drought frequency and duration to time scales. *8th Conference on Applied Climatology*, AMS, 179–184.
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
