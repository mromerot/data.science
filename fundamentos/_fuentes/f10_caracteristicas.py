from comun import Cuaderno, ayuda_colab, interactivo, guardar, CARGAR_UNGRD

nb = Cuaderno("fundamentos/10-ingenieria-caracteristicas.ipynb", "Ingeniería de características")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- crear variables a partir de fechas, incluida la codificación cíclica con seno y coseno;
- construir rezagos y promedios móviles sin mirar el futuro;
- incorporar variables externas (el índice ONI de El Niño) con el rezago adecuado;
- crear razones, intervalos, codificación por objetivo y variables espaciales;
- medir el aporte de las nuevas variables frente a un modelo base, con una validación temporal honesta.
:::

Un modelo solo aprende de las columnas que recibe. La **ingeniería de características** (*feature engineering*) es el arte de transformar los datos en variables que expresen lo que uno sabe del problema: que los incendios llegan en temporada seca, que un mes lluvioso suele seguir a otro, que El Niño reduce las lluvias en buena parte de Colombia unos meses después de empezar. Con frecuencia, una buena variable mejora un modelo más que cambiar de algoritmo.

**El caso.** Pronosticar cuántas emergencias reportará cada departamento el mes siguiente. Es un problema útil para planear la preparación (personal, suministros) y tiene todos los ingredientes: tiempo, estacionalidad, memoria, clima y espacio.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. De reportes a una tabla departamento × mes

Partimos de los reportes 2019–2025. Primero quitamos los duplicados exactos del conjunto 2019–2022 (cuaderno 06). Luego contamos los reportes por departamento y mes, y **completamos con ceros** los meses sin reportes: un mes sin emergencias también es un dato, y los rezagos de la sección 3 necesitan una serie sin huecos.
""")

nb.code(CARGAR_UNGRD + r"""
import numpy as np
import pandas as pd

e = ungrd.cargar_emergencias()
e = e[~(e.duplicated() & (e["fuente"] == "wwkg-r6te"))]           # duplicados de 2019–2022
e = e[e["departamento"] != "PERU"]
e["mes"] = e["fecha"].dt.to_period("M").dt.to_timestamp()

conteo = e.groupby(["departamento", "mes"]).size().rename("reportes")
rejilla = pd.MultiIndex.from_product([conteo.index.levels[0], pd.date_range("2019-01-01", "2025-12-01", freq="MS")],
                                     names=["departamento", "mes"])
panel = conteo.reindex(rejilla, fill_value=0).reset_index()
print(f"{panel['departamento'].nunique()} departamentos × {panel['mes'].nunique()} meses = {len(panel):,} filas")
panel.head()
""")

nb.md(r"""
## 2. Variables de fecha y codificación cíclica

De una fecha salen varias variables: año, mes, trimestre, día de la semana. Pero cuidado con el **mes como número**: para el modelo, diciembre (12) queda lejísimos de enero (1), aunque en el clima son vecinos. La solución es ubicar los meses en un círculo con **seno y coseno**:
""")

interactivo(nb, "ciclico")

nb.code(r"""
panel["anio"] = panel["mes"].dt.year
panel["mes_num"] = panel["mes"].dt.month
panel["mes_sen"] = np.sin(2 * np.pi * panel["mes_num"] / 12)
panel["mes_cos"] = np.cos(2 * np.pi * panel["mes_num"] / 12)

def distancia(a, b):
    fa, fb = panel[panel["mes_num"] == a].iloc[0], panel[panel["mes_num"] == b].iloc[0]
    return np.hypot(fa["mes_sen"] - fb["mes_sen"], fa["mes_cos"] - fb["mes_cos"])

print(f"Dic–ene: número {abs(12 - 1)}, círculo {distancia(12, 1):.2f}")
print(f"Jun–ene: número {abs(6 - 1)}, círculo {distancia(6, 1):.2f}")
""")

nb.md(r"""
## 3. Rezagos y promedios móviles: la memoria de la serie

Un departamento con muchas emergencias el mes pasado probablemente tendrá muchas este mes. Un **rezago** (*lag*) trae el valor de *k* meses atrás; un **promedio móvil** resume los últimos meses. La regla sagrada: **solo pueden usar el pasado**. El `shift(1)` antes del `rolling` garantiza que el promedio de marzo use enero y febrero, nunca marzo.
""")

nb.code(r"""
panel = panel.sort_values(["departamento", "mes"])
g = panel.groupby("departamento")["reportes"]
panel["rezago_1"] = g.shift(1)
panel["rezago_12"] = g.shift(12)                                   # el mismo mes del año anterior
panel["media_3"] = g.transform(lambda s: s.shift(1).rolling(3).mean())
panel["media_12"] = g.transform(lambda s: s.shift(1).rolling(12).mean())
panel["tendencia"] = panel["media_3"] - panel["media_12"]           # ¿los últimos meses están por encima de lo normal?

panel[panel["departamento"] == "TOLIMA"][["mes", "reportes", "rezago_1", "rezago_12", "media_3", "tendencia"]].iloc[12:18]
""")

nb.md(r"""
:::{warning} La fuga más común en series de tiempo
Si escribe `rolling(3).mean()` sin el `shift(1)`, el promedio incluye el mes que quiere predecir y el modelo «adivina» con la respuesta en la mano. En validación saldrá brillante y en la práctica fallará. Revise siempre que cada variable de la fila *t* use información disponible antes de *t*.
:::

## 4. Una variable externa: El Niño con rezago

El índice ONI mide la anomalía de temperatura del Pacífico ecuatorial. Su efecto en Colombia (menos lluvia y más incendios con El Niño, más inundaciones con La Niña) no es inmediato. ¿Qué rezago correlaciona más con los incendios del país? Probemos:
""")

nb.code(r"""
oni = ungrd.cargar_oni()[["fecha", "oni"]].rename(columns={"fecha": "mes"})
incendios = (e[e["evento"].str.contains("INCENDIO FORESTAL", na=False)].groupby("mes").size()
             .reindex(pd.date_range("2019-01-01", "2025-12-01", freq="MS"), fill_value=0).rename("incendios"))
serie = oni.set_index("mes")["oni"]
correl = {k: incendios.corr(serie.shift(k).reindex(incendios.index)) for k in range(0, 7)}
pd.Series(correl, name="correlación con incendios").rename_axis("rezago del ONI (meses)").round(3).to_frame().T
""")

nb.code(r"""
mejor = max(correl, key=lambda k: correl[k])
oni_rez = oni.assign(mes=oni["mes"] + pd.DateOffset(months=mejor)).rename(columns={"oni": f"oni_rez{mejor}"})
panel = panel.merge(oni_rez, on="mes", how="left")
print(f"Se usa el ONI con {mejor} meses de rezago: el de {mejor} meses antes, que ya se conoce al pronosticar.")
""")

nb.md(r"""
## 5. Razones, intervalos y variables del dominio

- Una **razón** convierte dos cantidades en algo comparable. Las personas por reporte miden la *intensidad* típica de las emergencias del departamento, no solo su frecuencia.
- Un **intervalo** (*binning*) agrupa un número continuo en categorías con significado: aquí, la fase de El Niño según los umbrales oficiales de ±0,5 °C.
- Las variables de **dominio** vienen del conocimiento experto: en Colombia, las temporadas secas principales son diciembre–marzo y junio–agosto.
""")

nb.code(r"""
personas = e.groupby(["departamento", "mes"])["personas"].sum()
panel = panel.merge(personas.rename("personas").reset_index(), on=["departamento", "mes"], how="left").fillna({"personas": 0})
gp = panel.groupby("departamento")
panel["personas_por_reporte_12"] = (gp["personas"].transform(lambda s: s.shift(1).rolling(12).sum()) /
                                    gp["reportes"].transform(lambda s: s.shift(1).rolling(12).sum()).replace(0, np.nan))

panel["fase_enso"] = pd.cut(panel[f"oni_rez{mejor}"], bins=[-np.inf, -0.5, 0.5, np.inf], labels=["La Niña", "Neutral", "El Niño"])
panel["temporada_seca"] = panel["mes_num"].isin([12, 1, 2, 3, 6, 7, 8]).astype(int)
panel.groupby("fase_enso", observed=True)["reportes"].mean().round(2).rename("reportes promedio por departamento-mes").to_frame().T
""")

nb.md(r"""
## 6. Variables espaciales

La ubicación también es información: el norte del país es más seco que el Pacífico, la región andina concentra los movimientos en masa. Una forma sencilla de darle al modelo la geografía es el **centroide** de cada departamento (promedio de las coordenadas de sus municipios, del DIVIPOLA).
""")

nb.code(r"""
divipola = ungrd.cargar_divipola()
divipola["departamento"] = divipola["departamento_dane"].map(ungrd.normalizar)
divipola.loc[divipola["departamento"].str.startswith("ARCHIPIELAGO"), "departamento"] = "SAN ANDRES"
centroides = divipola.groupby("departamento")[["latitud", "longitud"]].mean()
centroides = centroides.add_prefix("centro_")
faltan = set(panel["departamento"]) - set(centroides.index)
print("Departamentos sin centroide:", faltan or "ninguno")
panel = panel.merge(centroides, left_on="departamento", right_index=True, how="left")
""")

nb.md(r"""
## 7. Codificación por objetivo (y su trampa)

Con muchas categorías, el one-hot crea muchas columnas. La **codificación por objetivo** (*target encoding*) reemplaza cada categoría por el promedio de la variable objetivo en esa categoría: «Antioquia» se vuelve «45 reportes al mes en promedio». Es compacta y potente, pero **filtra la respuesta** si el promedio se calcula con los mismos datos que se evalúan. Por eso se calcula **solo con el periodo de entrenamiento**.
""")

nb.code(r"""
CORTE = pd.Timestamp("2025-01-01")             # entrenar con 2019–2024, probar con 2025
entrena_mask = panel["mes"] < CORTE

media_dep = panel[entrena_mask].groupby("departamento")["reportes"].mean()
panel["dep_media_objetivo"] = panel["departamento"].map(media_dep)
media_dep.sort_values(ascending=False).head(5).round(1).rename("reportes/mes (2019–2024)").to_frame().T
""")

nb.md(r"""
## 8. ¿Sirvió? Modelo base frente a modelo con características

Ahora la prueba de verdad. Entrenamos el mismo algoritmo (un *gradient boosting* de scikit-learn) con dos conjuntos de variables y evaluamos en 2025, un año que el modelo nunca vio:

- **Base:** departamento (como código) y mes (como número). Es lo que uno usaría sin pensar.
- **Con características:** todo lo construido arriba.

También comparamos con dos pronósticos ingenuos, la vara mínima que todo modelo debe superar: «igual que el mes pasado» e «igual que el mismo mes del año pasado».
""")

nb.code(r"""
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

panel["dep_codigo"] = panel["departamento"].astype("category").cat.codes
BASE = ["dep_codigo", "mes_num"]
COMPLETAS = ["dep_codigo", "mes_sen", "mes_cos", "rezago_1", "rezago_12", "media_3", "media_12", "tendencia",
             f"oni_rez{mejor}", "personas_por_reporte_12", "temporada_seca", "centro_latitud", "centro_longitud",
             "dep_media_objetivo"]

datos = panel[panel["anio"] >= 2020].copy()          # 2019 sirve solo para calcular rezagos
tr, te = datos[datos["mes"] < CORTE], datos[datos["mes"] >= CORTE]

def evaluar(columnas):
    m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0,
                                      categorical_features=[columnas.index("dep_codigo")])
    m.fit(tr[columnas], tr["reportes"])
    return m, mean_absolute_error(te["reportes"], m.predict(te[columnas]).clip(0))

modelo_base, mae_base = evaluar(BASE)
modelo_comp, mae_comp = evaluar(COMPLETAS)
resultados = pd.Series({
    "ingenuo: mes pasado": mean_absolute_error(te["reportes"], te["rezago_1"]),
    "ingenuo: mismo mes, año anterior": mean_absolute_error(te["reportes"], te["rezago_12"]),
    "modelo base": mae_base,
    "modelo con características": mae_comp,
}, name="error absoluto medio (reportes por departamento-mes, 2025)")
resultados.round(2).to_frame()
""")

nb.md(r"""
El error absoluto medio dice, en promedio, por cuántos reportes se equivoca el pronóstico de cada departamento en cada mes de 2025. El modelo con características es el mejor de los cuatro, pero la ganancia sobre «igual que el mes pasado» es modesta: los reportes de emergencia tienen mucho de azar mes a mes. Es un resultado típico y honesto; desconfíe de cualquier mejora espectacular sin revisar antes si hay fuga (ejercicio 2).

¿Qué variables usa más? La **importancia por permutación** desordena una variable a la vez y mide cuánto empeora el error: si empeora mucho, la variable importaba.
""")

nb.code(r"""
from sklearn.inspection import permutation_importance

imp = permutation_importance(modelo_comp, te[COMPLETAS], te["reportes"], scoring="neg_mean_absolute_error",
                            n_repeats=10, random_state=0)
pd.Series(imp.importances_mean, index=COMPLETAS).sort_values(ascending=False).round(2).rename(
    "aumento del error al desordenarla").to_frame()
""")

nb.code(r"""
import matplotlib.pyplot as plt

dep = "ANTIOQUIA"
d = te[te["departamento"] == dep]
fig, ax = plt.subplots(figsize=(9, 3.5))
ax.plot(d["mes"], d["reportes"], "o-", color="#1a6fa3", label="real")
ax.plot(d["mes"], modelo_comp.predict(d[COMPLETAS]).clip(0), "s--", color="#c8811a", label="con características")
ax.plot(d["mes"], modelo_base.predict(d[BASE]).clip(0), ":", color="#888", label="base")
ax.set(title=f"{dep}: reportes de emergencia por mes, 2025", ylabel="reportes")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
""")

nb.md(r"""
:::{note} Un pronóstico a un mes
Este modelo usa el rezago de un mes, así que pronostica **solo el mes siguiente**: para predecir marzo necesita conocer febrero. Para pronosticar más lejos habría que usar rezagos mayores (por ejemplo, solo `rezago_12` y el ONI) o encadenar pronósticos. Defina siempre el horizonte antes de construir las variables.
:::

## 9. Ejercicios
""")

nb.ejercicio(1, r"""
Quite las variables cíclicas `mes_sen` y `mes_cos` y ponga en su lugar `mes_num`. ¿Cambia el error en 2025? Los árboles pueden cortar el mes en varios tramos, así que la diferencia puede ser pequeña; con un modelo lineal sería mucho mayor.
""")
nb.solucion(r"""
sin_ciclo = [c for c in COMPLETAS if c not in ("mes_sen", "mes_cos")] + ["mes_num"]
print(f"Con sen/cos: {mae_comp:.2f} · Con mes_num: {evaluar(sin_ciclo)[1]:.2f}")
""")

nb.ejercicio(2, r"""
Provoque a propósito una fuga: cree `media_3_fuga` con `rolling(3).mean()` **sin** `shift(1)`, agréguela a las variables y evalúe. ¿Qué pasa con el error? ¿Por qué ese resultado no sería real?
""")
nb.solucion(r"""
fuga = panel.groupby("departamento")["reportes"].transform(lambda s: s.rolling(3).mean())
tr = tr.assign(media_3_fuga=fuga.loc[tr.index]); te = te.assign(media_3_fuga=fuga.loc[te.index])
print(f"Sin fuga: {mae_comp:.2f} · Con fuga: {evaluar(COMPLETAS + ['media_3_fuga'])[1]:.2f}")
# El error baja porque la variable contiene el valor que se quiere predecir: en la práctica no estaría disponible.
""")

nb.ejercicio(3, r"""
Agregue una variable `rezago_2` (dos meses atrás) y otra `max_12` (el máximo de los 12 meses anteriores). ¿Mejoran el modelo?
""")
nb.solucion(r"""
g = panel.groupby("departamento")["reportes"]
panel["rezago_2"] = g.shift(2)
panel["max_12"] = g.transform(lambda s: s.shift(1).rolling(12).max())
datos = panel[panel["anio"] >= 2020]
tr, te = datos[datos["mes"] < CORTE], datos[datos["mes"] >= CORTE]
print(f"Antes: {mae_comp:.2f} · Con rezago_2 y max_12: {evaluar(COMPLETAS + ['rezago_2', 'max_12'])[1]:.2f}")
""")

nb.md(r"""
## Resumen

| Tipo de característica | Ejemplo | Cuidado |
| --- | --- | --- |
| partes de la fecha | año, mes, trimestre | el mes como número rompe el ciclo |
| cíclica | `sin`/`cos` de 2π·mes/12 | usar siempre el par, no solo una |
| rezagos y ventanas | `shift(1)`, `shift(12)`, `rolling` | `shift` antes de `rolling`: solo el pasado |
| externa | ONI con rezago | usar el rezago que ya se conoce al predecir |
| razones | personas por reporte | proteger divisiones por cero |
| intervalos | fases ENSO por umbrales | umbrales con sentido, no arbitrarios |
| dominio | temporada seca | el conocimiento experto es una variable |
| espaciales | centroides | coordenadas o distancias, según el problema |
| codificación por objetivo | media histórica del departamento | calcularla solo con entrenamiento |

Con este cuaderno termina la sección: del terminal y las estructuras de datos, pasando por SQL, la recopilación, la limpieza, el preprocesamiento, los pipelines y el almacenamiento, hasta las variables que alimentan un modelo. El siguiente paso natural es la sección de modelos del libro.

## Fuentes

- Zheng, A. y Casari, A. (2018). *Feature Engineering for Machine Learning*. O'Reilly.
- Kuhn, M. y Johnson, K. (2019). *Feature Engineering and Selection: A Practical Approach for Predictive Models*. CRC Press. <https://www.feat.engineering/>
- Hyndman, R. J. y Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.). OTexts. <https://otexts.com/fpp3/>
- NOAA Climate Prediction Center. *Oceanic Niño Index (ONI)*. <https://origin.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php>
- Poveda, G., Waylen, P. R. y Pulwarty, R. S. (2006). Annual and inter-annual variability of the present climate in northern South America and southern Mesoamerica. *Palaeogeography, Palaeoclimatology, Palaeoecology*, 234(1), 3–27. <https://doi.org/10.1016/j.palaeo.2005.10.031>
- UNGRD. *Emergencias UNGRD*. datos.gov.co. DANE. *DIVIPOLA*.
""")

if __name__ == "__main__":
    guardar(nb)
