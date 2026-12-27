from nb import Cuaderno

nb = Cuaderno("python/07-estadistica-modelos.ipynb", "Estadística y modelos: scipy y statsmodels")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- ajustar una distribución de probabilidad a datos sesgados y calcular probabilidades de excedencia;
- elegir y aplicar pruebas de hipótesis paramétricas y no paramétricas;
- medir la correlación y obtener intervalos de confianza por *bootstrap*;
- ajustar regresiones con `statsmodels` (lineal, con variables de control y de conteo) e interpretar sus resultados;
- detectar tendencias con Mann-Kendall y estimar su magnitud con la pendiente de Sen.
:::

Equivale a [Estadística descriptiva e inferencial](https://mromerot.github.io/curso-de-r/04-estadistica-basica.html) y [Modelos lineales](https://mromerot.github.io/curso-de-r/05-modelos-lineales.html) del Curso de R. La pregunta que guía el cuaderno sale del 05 y el 06: **¿El Niño aumenta los incendios forestales en Colombia? ¿Cuánto?**
""")

nb.code(r"""
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
import statsmodels.api as sm
import statsmodels.formula.api as smf

e = ungrd.cargar_emergencias()
oni = ungrd.cargar_oni().set_index("fecha")

m = (e[e["evento"] == "INCENDIO FORESTAL"].set_index("fecha")
       .resample("MS").size().rename("incendios").to_frame()
       .join(oni))
m["mes"] = m.index.month
print(f"{len(m)} meses, de {m.index.min():%Y-%m} a {m.index.max():%Y-%m}")
m.groupby("fase", observed=True)["incendios"].agg(["size", "mean", "median"]).round(1)
""")

nb.md(r"""
La media de incendios en meses de El Niño (388) es 1,7 veces la de los meses neutrales (233) y más de cuatro veces la de La Niña (85). ¿Puede ser azar? Para responder, primero hay que conocer la forma de los datos.

## 1. Distribuciones

`scipy.stats` tiene más de cien distribuciones con la misma interfaz: `pdf` o `pmf` (densidad), `cdf` (acumulada), `sf` (excedencia, 1 − cdf), `ppf` (cuantil), `rvs` (muestras aleatorias) y `fit` (ajuste).

Las familias afectadas por emergencia son positivas y muy sesgadas, como vimos en el cuaderno 06. Un candidato natural es la **lognormal**: el logaritmo de los datos sigue una normal.
""")

nb.code(r"""
familias = e.loc[e["familias"] > 0, "familias"].to_numpy()

forma, loc, escala = stats.lognorm.fit(familias, floc=0)
ajuste = stats.lognorm(forma, loc, escala)
print(f"Mediana del ajuste: {ajuste.median():.1f} familias (mediana observada: {np.median(familias):.0f})")

for umbral in [100, 1000, 10000]:
    print(f"P(familias > {umbral:>6,}) = ajuste {ajuste.sf(umbral):.4f} | observada {(familias > umbral).mean():.4f}")
""")

nb.code(r"""
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
x = np.logspace(0, 4.6, 200)
ordenadas = np.sort(familias)
excedencia = 1 - np.arange(len(ordenadas)) / len(ordenadas)     # proporción de datos ≥ cada valor
ax1.loglog(ordenadas, excedencia, ".", ms=3, label="Datos")
ax1.loglog(x, ajuste.sf(x), color="C3", label="Lognormal ajustada")
ax1.set_xlabel("Familias afectadas")
ax1.set_ylabel("P(X ≥ x)")
ax1.set_title("Curva de excedencia")
ax1.legend()

stats.probplot(np.log(familias), dist="norm", plot=ax2)
ax2.set_title("Gráfico Q-Q de log(familias)")
fig.tight_layout()
""")

nb.md(r"""
La curva de excedencia muestra que el ajuste reproduce bien el centro, pero **subestima la cola**: predice que el 1 % de las emergencias supera las 1000 familias, cuando en realidad lo hace cerca del 2,5 %. El gráfico Q-Q compara los cuantiles de los datos con los de la distribución teórica. Si los puntos siguieran la recta, la lognormal sería perfecta. Aquí se ve la escalera de los valores enteros (1, 2, 3 familias) y colas que se apartan: el ajuste es **útil para ordenar magnitudes**, pero no para extrapolar eventos extremos. Para extremos se usa la teoría de valores extremos (`stats.genextreme`, `stats.genpareto`).

## 2. Pruebas de hipótesis

Toda prueba sigue la misma lógica:

1. Plantee la **hipótesis nula** (H₀): no hay diferencia, no hay relación.
2. Calcule qué tan raro sería el resultado observado si H₀ fuera cierta: ese es el **valor *p***.
3. Un *p* pequeño (por convención, menor que 0,05) indica que los datos son poco compatibles con H₀.

| Pregunta | Paramétrica (supone normalidad) | No paramétrica |
| --- | --- | --- |
| ¿Difieren dos grupos? | `ttest_ind(equal_var=False)` (Welch) | `mannwhitneyu` |
| ¿Difieren tres o más grupos? | `f_oneway` (ANOVA) | `kruskal` |
| ¿Se relacionan dos variables? | `pearsonr` | `spearmanr`, `kendalltau` |
| ¿Dos variables categóricas son independientes? | — | `chi2_contingency` |
| ¿Los datos son normales? | — | `shapiro`, `normaltest` |
""")

nb.code(r"""
print("Normalidad de incendios mensuales:", stats.shapiro(m["incendios"]))

grupos = [g["incendios"].to_numpy() for _, g in m.groupby("fase", observed=True)]
print("Kruskal-Wallis (3 fases):", stats.kruskal(*grupos))

nino = m.loc[m["fase"] == "El Niño", "incendios"]
resto = m.loc[m["fase"] != "El Niño", "incendios"]
print("Mann-Whitney (El Niño contra el resto):", stats.mannwhitneyu(nino, resto, alternative="greater"))
print("Welch (El Niño contra el resto):", stats.ttest_ind(nino, resto, equal_var=False, alternative="greater"))
""")

nb.md(r"""
Los datos no son normales (Shapiro: *p* muy pequeño), así que confiamos más en las pruebas no paramétricas. Kruskal-Wallis da *p* ≈ 0,006 y Mann-Whitney, de El Niño contra el resto, *p* ≈ 0,01: los datos son poco compatibles con «no hay diferencia». Pero estas pruebas simples dejan dos cosas por fuera. La primera es la **estacionalidad**: un mes de El Niño en mayo puede tener menos incendios que un mes neutral en febrero, así que parte de la diferencia (o de su ocultamiento) depende de en qué meses cayó cada fase. La segunda es la dependencia entre meses consecutivos, que se trata en el recuadro siguiente. Los modelos de la sección 4 controlan ambas.

:::{warning} Error frecuente: «*p* > 0,05, entonces no hay efecto»
Un valor *p* alto no prueba que no haya efecto: puede faltar información (pocos meses) o sobrar ruido (estacionalidad). Informe siempre el **tamaño del efecto** con su intervalo de confianza, no solo el *p*. Además, los meses consecutivos se parecen entre sí (**autocorrelación**). Eso hace que los valores *p* de pruebas que suponen independencia salgan más optimistas de lo debido.
:::

## 3. Correlación e intervalos por *bootstrap*
""")

nb.code(r"""
print("Pearson: ", stats.pearsonr(m["oni"], m["incendios"]))
print("Spearman:", stats.spearmanr(m["oni"], m["incendios"]))
""")

nb.md(r"""
El *bootstrap* calcula un intervalo de confianza sin suponer ninguna distribución: remuestrea los datos con reemplazo miles de veces y observa cuánto varía el estadístico. `scipy.stats.bootstrap` lo hace directamente.
""")

nb.code(r"""
def rho_spearman(x, y):
    return stats.spearmanr(x, y).statistic

ic = stats.bootstrap((m["oni"].to_numpy(), m["incendios"].to_numpy()), rho_spearman, paired=True,
                     n_resamples=5000, method="percentile", random_state=42)
print(f"rho de Spearman = {rho_spearman(m['oni'], m['incendios']):.2f}, "
      f"IC 95 %: [{ic.confidence_interval.low:.2f}, {ic.confidence_interval.high:.2f}]")

ic_dif = stats.bootstrap((nino.to_numpy(), resto.to_numpy()), lambda a, b: np.median(a) - np.median(b),
                         n_resamples=5000, method="percentile", random_state=42)
print(f"Diferencia de medianas (El Niño − resto) = {np.median(nino) - np.median(resto):.0f} incendios/mes, "
      f"IC 95 %: [{ic_dif.confidence_interval.low:.0f}, {ic_dif.confidence_interval.high:.0f}]")
""")

nb.md(r"""
## 4. Modelos de regresión con `statsmodels`

La interfaz de **fórmulas** de `statsmodels` es la misma de R: `y ~ x1 + x2`. `C(mes)` trata el mes como categoría, con un efecto propio para cada mes. Así se controla la estacionalidad.

### Regresión lineal sobre el logaritmo
""")

nb.code(r"""
simple = smf.ols("np.log1p(incendios) ~ oni", data=m).fit()
control = smf.ols("np.log1p(incendios) ~ oni + C(mes)", data=m).fit()

print(f"Solo ONI:           coef = {simple.params['oni']:.3f}, p = {simple.pvalues['oni']:.4f}, R² = {simple.rsquared:.2f}")
print(f"ONI + mes del año:  coef = {control.params['oni']:.3f}, p = {control.pvalues['oni']:.6f}, R² = {control.rsquared:.2f}")
""")

nb.md(r"""
Al controlar por el mes, el modelo explica mucho más (R² de 0,71) y la evidencia del ONI se vuelve fuerte. Como la variable respuesta está en logaritmo, el coeficiente se lee como un cambio porcentual: cada grado de ONI multiplica los incendios por `exp(coef)`.
""")

nb.code(r"""
coef = control.params["oni"]
lo, hi = control.conf_int().loc["oni"]
print(f"Cada +1 °C de ONI multiplica los incendios por {np.exp(coef):.2f} (IC 95 %: {np.exp(lo):.2f}–{np.exp(hi):.2f})")
control.summary2().tables[1].loc[["Intercept", "oni"]].round(3)
""")

nb.md(r"""
### Diagnóstico de residuos

Un modelo solo es confiable si sus residuos no muestran patrones.
""")

nb.code(r"""
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.5))
ax1.scatter(control.fittedvalues, control.resid, s=15)
ax1.axhline(0, color="gray")
ax1.set_xlabel("Valor ajustado")
ax1.set_ylabel("Residuo")
ax1.set_title("Residuos contra ajustados")
sm.graphics.tsa.plot_acf(control.resid, lags=12, ax=ax2, title="Autocorrelación de residuos")
fig.tight_layout()

from statsmodels.stats.stattools import durbin_watson
print(f"Durbin-Watson = {durbin_watson(control.resid):.2f} (≈ 2 sin autocorrelación; < 1,5 indica autocorrelación positiva)")
""")

nb.md(r"""
La autocorrelación de los residuos con el mes anterior es apreciable. Una corrección estándar son los **errores robustos de Newey-West (HAC)**: no cambian el coeficiente, pero ensanchan su intervalo de confianza para reflejar la dependencia.
""")

nb.code(r"""
robusto = smf.ols("np.log1p(incendios) ~ oni + C(mes)", data=m).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
lo, hi = robusto.conf_int().loc["oni"]
print(f"Con errores HAC: factor {np.exp(robusto.params['oni']):.2f} (IC 95 %: {np.exp(lo):.2f}–{np.exp(hi):.2f}), p = {robusto.pvalues['oni']:.1e}")
""")

nb.md(r"""
### Modelo de conteos

Los incendios por mes son **conteos**: enteros no negativos con varianza mucho mayor que la media. El modelo natural es un GLM **binomial negativo**, que no requiere transformar la respuesta.
""")

nb.code(r"""
print(f"Media = {m['incendios'].mean():.0f}, varianza = {m['incendios'].var():,.0f} (sobredispersión)")

nb_mod = smf.negativebinomial("incendios ~ oni + C(mes)", data=m).fit(disp=False)
razon = np.exp(nb_mod.params["oni"])
lo, hi = np.exp(nb_mod.conf_int().loc["oni"])
print(f"Binomial negativa: cada +1 °C de ONI multiplica los incendios esperados por {razon:.2f} (IC 95 %: {lo:.2f}–{hi:.2f})")
""")

nb.md(r"""
Tres modelos distintos coinciden: **cada grado de ONI se asocia con unas 2 veces más incendios forestales reportados** (entre 1,99 y 2,03 según el modelo), después de quitar la estacionalidad. Es una asociación estadística en 84 meses, con un solo El Niño fuerte (2023–2024). Para hablar de causa hacen falta el mecanismo físico (menos lluvia y más temperatura), más años de datos y variables de confusión como los cambios en el registro de reportes.

## 5. Tendencias: Mann-Kendall y pendiente de Sen

La prueba de **Mann-Kendall** pregunta si una serie tiende a subir o a bajar, sin suponer que la tendencia sea lineal ni que los datos sean normales. Es la tau de Kendall entre el tiempo y la variable. La **pendiente de Sen** (Theil-Sen) estima la magnitud como la mediana de todas las pendientes entre pares de puntos, y es robusta a valores atípicos. Son el estándar en hidrología y clima.
""")

nb.code(r"""
t = ungrd.cargar_temperatura_global()

def tendencia(x, y):
    tau, p = stats.kendalltau(x, y)
    pendiente, intercepto, bajo, alto = stats.theilslopes(y, x)
    return pd.Series({"tau": tau, "p": p, "pendiente_decada": 10 * pendiente,
                      "ic_bajo": 10 * bajo, "ic_alto": 10 * alto})

periodos = {"1850–2025": t, "1975–2025": t[t["anio"] >= 1975]}
pd.DataFrame({k: tendencia(d["anio"], d["anomalia"]) for k, d in periodos.items()}).T.round(3)
""")

nb.code(r"""
d = t[t["anio"] >= 1975]
pend, inter, _, _ = stats.theilslopes(d["anomalia"], d["anio"])

fig, ax = plt.subplots(figsize=(8, 3.5))
ax.bar(t["anio"], t["anomalia"], color=np.where(t["anomalia"] >= 0, "#C44E52", "#4C72B0"), width=0.9)
ax.plot(d["anio"], inter + pend * d["anio"], color="black", lw=2, label=f"Sen 1975–2025: +{10 * pend:.2f} °C por década")
ax.set_ylabel("Anomalía (°C, respecto a 1901–2000)")
ax.set_title("Temperatura media global, NOAA")
ax.legend(loc="upper left")
fig.tight_layout()
""")

nb.md(r"""
El calentamiento desde 1975 es de unos **0,2 °C por década**, casi cuatro veces el promedio desde 1850.

:::{tip} Consejo: la librería `pymannkendall`
Para series con autocorrelación o estacionalidad existen variantes de Mann-Kendall (Hamed-Rao, estacional, regional), reunidas en el paquete [`pymannkendall`](https://github.com/mmhs013/pyMannKendall) (`pip install pymannkendall`). Aquí usamos `scipy` para no agregar dependencias, y en el cuaderno 12 aplicaremos estas pruebas a índices climáticos.
:::
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Con la lognormal ajustada en la sección 1, calcule el **periodo de retorno en número de emergencias**: ¿una de cada cuántas emergencias con familias afectadas supera las 5000 familias? Compárelo con la proporción observada.
""")
nb.solucion(r"""
p = ajuste.sf(5000)
print(f"Ajuste: 1 de cada {1 / p:,.0f} emergencias | Observado: 1 de cada {1 / (familias > 5000).mean():,.0f}")
""")

nb.ejercicio(2, r"""
Repita el análisis de la sección 2 para las **inundaciones**: ¿hay más inundaciones mensuales en La Niña que en el resto de fases? Use Mann-Whitney con la hipótesis alternativa adecuada.
""")
nb.solucion(r"""
inu = (e[e["evento"] == "INUNDACION"].set_index("fecha").resample("MS").size().rename("n").to_frame().join(oni))
nina = inu.loc[inu["fase"] == "La Niña", "n"]
otros = inu.loc[inu["fase"] != "La Niña", "n"]
print(f"Mediana La Niña = {nina.median():.0f}, resto = {otros.median():.0f}")
print(stats.mannwhitneyu(nina, otros, alternative="greater"))
""")

nb.ejercicio(3, r"""
Ajuste el modelo binomial negativo `inundaciones ~ oni + C(mes)` y exprese el efecto como factor multiplicativo **por cada grado de ONI hacia La Niña** (es decir, use `exp(-coef)`).
""")
nb.solucion(r"""
inu["mes"] = inu.index.month
mod = smf.negativebinomial("n ~ oni + C(mes)", data=inu).fit(disp=False)
lo, hi = np.exp(-mod.conf_int().loc["oni"])
print(f"Cada −1 °C de ONI multiplica las inundaciones por {np.exp(-mod.params['oni']):.2f} (IC 95 %: {hi:.2f}–{lo:.2f})")
""")

nb.ejercicio(4, r"""
**Reto.** Aplique Mann-Kendall y Sen a la serie **anual** de incendios forestales reportados (2019–2025). ¿Hay una tendencia significativa? ¿Qué limita la conclusión? Discuta el número de años y el cambio de nombre del evento en 2023.
""")
nb.solucion(r"""
anual = e[e["evento"] == "INCENDIO FORESTAL"].groupby(e["fecha"].dt.year).size()
print(anual.to_dict())
print(tendencia(anual.index.to_numpy(), anual.to_numpy()).round(3))
# Con 7 años, Mann-Kendall casi nunca es significativo: se necesitan series largas (> 20-30 años).
# Además, el cambio de categoría (cobertura vegetal → forestal) y de sistema de reporte puede crear saltos artificiales.
""")

nb.md(r"""
## Resumen

| Pregunta | Herramienta |
| --- | --- |
| ¿Qué forma tienen los datos? | `stats.<dist>.fit`, `sf`, `ppf`, gráfico Q-Q |
| ¿Difieren los grupos? | Mann-Whitney y Kruskal-Wallis (o Welch y ANOVA si hay normalidad) |
| ¿Se relacionan? | Spearman o Kendall + intervalo por `stats.bootstrap` |
| ¿Cuánto, controlando otras variables? | `smf.ols("y ~ x + C(mes)")`, errores HAC, `smf.negativebinomial` para conteos |
| ¿Hay tendencia? | Mann-Kendall (`kendalltau`) y pendiente de Sen (`theilslopes`) |

Informe siempre el tamaño del efecto con su intervalo, revise los residuos y no confunda asociación con causalidad.

**Anterior:** [06 Visualización](06-visualizacion.ipynb) · **Siguiente:** [07.1 Límite central e intervalos de confianza](07-1-inferencia.ipynb).

## Para profundizar

- Wilks, D. S. (2019). *Statistical Methods in the Atmospheric Sciences* (4.ª ed.). Elsevier.
- Helsel, D. R. et al. (2020). *Statistical Methods in Water Resources*. USGS Techniques and Methods 4-A3. <https://pubs.usgs.gov/publication/tm4A3>
- statsmodels. *Getting started*. <https://www.statsmodels.org/stable/gettingstarted.html>
- SciPy. *Statistics tutorial*. <https://docs.scipy.org/doc/scipy/tutorial/stats.html>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
