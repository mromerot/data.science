from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/06-series-tiempo.ipynb", "Series de tiempo")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- descomponer una serie en **tendencia**, **estacionalidad** y **residuo**;
- explicar qué es la **estacionariedad**, comprobarla con las pruebas ADF y KPSS y lograrla con transformaciones y diferencias;
- leer las funciones de **autocorrelación** (ACF) y **autocorrelación parcial** (PACF);
- ajustar modelos **AR**, **ARMA** y **SARIMA**, y revisar sus residuos;
- pronosticar con **intervalos** y comprobar si esos intervalos cumplen lo que prometen;
- evaluar un pronóstico con **origen móvil** frente a líneas base sencillas.
:::

En una serie de tiempo el orden importa: lo que pasó en marzo dice algo sobre abril. Esa dependencia arruina las herramientas que suponen observaciones independientes, pero también es una oportunidad, porque el pasado de la propia serie sirve para pronosticarla.

**El caso.** ¿Cuántas emergencias se reportarán en el país el próximo mes, y en los próximos seis? En el cuaderno [01](01-supervisado-evaluacion.ipynb) predijimos por departamento con variables rezagadas que escogimos a mano. Aquí tomamos la serie nacional y usamos los modelos diseñados para este problema.
""")

nb.md(r"""
## 1. La serie

Son 84 meses, de enero de 2019 a diciembre de 2025. Trabajamos con el **logaritmo** del conteo: la serie varía más cuando es más alta, y en logaritmo los cambios se leen como cambios relativos.
""")

nb.code(CARGAR_UNGRD + r"""
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

warnings.filterwarnings("ignore")            # statsmodels avisa en cada ajuste con series cortas
e = ungrd.cargar_emergencias()
meses = pd.date_range("2019-01-01", "2025-12-01", freq="MS")
n = e.groupby(e["fecha"].dt.to_period("M").dt.to_timestamp()).size().reindex(meses, fill_value=0).asfreq("MS")
y = np.log(n).rename("log(reportes)")

fig, ax = plt.subplots(2, 1, figsize=(9, 4.6), sharex=True)
ax[0].plot(n, color="#08519c")
ax[0].set(ylabel="reportes", title="Emergencias reportadas por mes en Colombia")
ax[1].plot(y, color="#08519c")
ax[1].set(ylabel="log(reportes)")
fig.tight_layout()
plt.show()
print("Total por año:", n.groupby(n.index.year).sum().to_dict())
""")

nb.md(r"""
2024 es un año atípico, con casi el doble de reportes que el anterior por los incendios forestales asociados a El Niño. Téngalo presente: aparecerá en cada resultado.

## 2. Tendencia, estacionalidad y residuo

Una serie se puede pensar como una suma:

$$y_t = T_t + S_t + R_t,$$

con una **tendencia** $T_t$ que cambia despacio, una **estacionalidad** $S_t$ que se repite cada 12 meses y un **residuo** $R_t$. En logaritmo, la suma equivale a un producto en la escala original. El método **STL** los separa con suavizados locales:
""")

nb.code(r"""
from statsmodels.tsa.seasonal import STL

stl = STL(y, period=12, robust=True).fit()
fig, ax = plt.subplots(3, 1, figsize=(9, 5), sharex=True)
for a, (nombre, s) in zip(ax, [("tendencia", stl.trend), ("estacionalidad", stl.seasonal), ("residuo", stl.resid)]):
    a.plot(s, color="#08519c")
    a.set_ylabel(nombre)
ax[2].axhline(0, color="gray", lw=0.8)
fig.suptitle("Descomposición STL del logaritmo de los reportes")
fig.tight_layout()
plt.show()

def fuerza(componente):                                     # Hyndman y Athanasopoulos, sección 4.3
    return max(0, 1 - stl.resid.var() / (componente + stl.resid).var())
print(f"Fuerza de la tendencia: {fuerza(stl.trend):.2f} · de la estacionalidad: {fuerza(stl.seasonal):.2f}  (0 = nula, 1 = total)")
por_mes = np.exp(stl.seasonal.groupby(stl.seasonal.index.month).mean())
print("Factor estacional por mes:", por_mes.round(2).to_dict())
""")

nb.md(r"""
La estacionalidad tiene dos temporadas altas: febrero, con 1,7 veces el nivel medio, y agosto-septiembre, más suave. Coinciden con las dos temporadas de incendios que separaron los grupos 1 y 3 en el cuaderno [04](04-no-supervisado.ipynb). La tendencia sube desde 2020. Puede deberse a más emergencias, a mejor reporte o a ambas cosas; la serie sola no lo puede decir. El residuo más grande es enero de 2024.

## 3. Estacionariedad

Una serie es (débilmente) **estacionaria** si su media, su varianza y su autocorrelación no cambian con el tiempo. Importa porque un modelo solo puede aprender del pasado lo que seguirá valiendo en el futuro. Tres series simuladas muestran la diferencia:

- **ruido blanco**: $y_t = \varepsilon_t$. Estacionaria y sin memoria;
- **AR(1)** con $\phi = 0{,}8$: $y_t = \phi\, y_{t-1} + \varepsilon_t$. Estacionaria y con memoria: se aleja de la media, pero vuelve;
- **caminata aleatoria**, $\phi = 1$: $y_t = y_{t-1} + \varepsilon_t$. **No** estacionaria: nada la hace volver.
""")

nb.code(r"""
from statsmodels.tsa.stattools import adfuller, kpss

rng = np.random.default_rng(3)
eps = rng.normal(size=300)
def ar1(phi):
    s = np.zeros(300)
    for t in range(1, 300):
        s[t] = phi * s[t - 1] + eps[t]
    return s

simuladas = {"ruido blanco (φ = 0)": ar1(0), "AR(1), φ = 0,8": ar1(0.8), "caminata aleatoria (φ = 1)": ar1(1)}
fig, ax = plt.subplots(1, 3, figsize=(12, 2.6))
for a, (nombre, s) in zip(ax, simuladas.items()):
    a.plot(s, lw=0.9, color="#08519c")
    a.axhline(0, color="gray", lw=0.8)
    a.set_title(nombre, fontsize=10)
fig.tight_layout()
plt.show()

def pruebas(s):
    return {"ADF: p": adfuller(s)[1], "KPSS: p": kpss(s, nlags="auto")[1]}
casos = {**simuladas, "log(reportes)": y, "log(reportes), diferencia de 1 mes": y.diff().dropna(),
         "log(reportes), diferencia de 12 meses": y.diff(12).dropna()}
pd.DataFrame({k: pruebas(v) for k, v in casos.items()}).T.round(3)
""")

nb.md(r"""
Las dos pruebas se leen **al revés** una de la otra:

- **ADF**: la hipótesis nula es que la serie **no** es estacionaria (tiene una raíz unitaria). Un $p$ pequeño favorece la estacionariedad.
- **KPSS**: la hipótesis nula es que **sí** lo es. Un $p$ pequeño favorece la no estacionariedad. (La función solo informa valores entre 0,01 y 0,10.)

Las series simuladas se comportan como se espera. La de emergencias, en cambio, **no parece estacionaria** según ninguna de las dos pruebas, y deja de ser un problema al diferenciarla. Con solo siete años, la tendencia creciente y el salto de 2024 se confunden fácilmente con una caminata aleatoria, así que tome el resultado como una alerta y no como un veredicto.

Cuando una serie no es estacionaria, se **diferencia**: en lugar de $y_t$ se modela el cambio $\Delta y_t = y_t - y_{t-1}$, o el cambio respecto al mismo mes del año anterior, $y_t - y_{t-12}$.

## 4. Autocorrelación: ACF y PACF

La **autocorrelación** de rezago $k$ es la correlación entre la serie y ella misma $k$ meses antes. La **autocorrelación parcial** es la que queda después de descontar los rezagos intermedios: si enero influye en febrero y febrero en marzo, enero y marzo estarán correlacionados, pero su autocorrelación parcial puede ser nula. Juntas sugieren el modelo:

| | ACF | PACF |
| --- | --- | --- |
| AR($p$) | decae poco a poco | se corta después del rezago $p$ |
| MA($q$) | se corta después del rezago $q$ | decae poco a poco |
| ARMA($p, q$) | decae | decae |
""")

nb.code(r"""
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf

fig, ax = plt.subplots(2, 2, figsize=(11, 5))
for fila, (nombre, s) in zip(ax, [("AR(1) simulada, φ = 0,8", simuladas["AR(1), φ = 0,8"]), ("log(reportes)", y)]):
    plot_acf(s, lags=26, ax=fila[0], title=f"ACF: {nombre}", auto_ylims=True)
    plot_pacf(s, lags=26, ax=fila[1], title=f"PACF: {nombre}", auto_ylims=True)
for a in ax[1]:
    a.axvline(12, color="#d95f02", ls=":", lw=1)
    a.set_xlabel("rezago (meses)")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
La serie simulada sigue el libreto: ACF que decae y PACF con un solo valor alto. La de emergencias muestra dos cosas: una correlación fuerte con el mes anterior y otra hacia el rezago 12 (línea punteada), la firma de la estacionalidad. La franja azul marca lo que produciría el azar; con 84 meses es ancha.

## 5. Modelos AR y ARMA

Un modelo **autorregresivo** AR($p$) es una regresión de la serie contra su propio pasado; uno de **medias móviles** MA($q$), contra los errores recientes. El **ARMA** los combina:

$$y_t = c + \underbrace{\phi_1 y_{t-1} + \dots + \phi_p y_{t-p}}_{\text{AR}} + \varepsilon_t + \underbrace{\theta_1 \varepsilon_{t-1} + \dots + \theta_q \varepsilon_{t-q}}_{\text{MA}}.$$

Un AR(1) se puede ajustar con mínimos cuadrados, como cualquier regresión. `SARIMAX`, de statsmodels, usa máxima verosimilitud y sirve para todos:
""")

nb.code(r"""
from statsmodels.tsa.statespace.sarimax import SARIMAX

a_mano = np.polyfit(y.shift(1).dropna(), y.iloc[1:], 1)
print(f"AR(1) por mínimos cuadrados:  φ = {a_mano[0]:.3f}")
print(f"AR(1) por máxima verosimilitud: φ = {SARIMAX(y, order=(1, 0, 0), trend='c').fit(disp=0).params['ar.L1']:.3f}")

filas = []
for p in range(4):
    for q in range(3):
        m = SARIMAX(y, order=(p, 0, q), trend="c").fit(disp=0)
        filas.append({"p": p, "q": q, "AIC": m.aic})
pd.DataFrame(filas).pivot(index="p", columns="q", values="AIC").round(1)
""")

nb.md(r"""
El **AIC** penaliza la verosimilitud por el número de parámetros; menor es mejor, y diferencias de menos de 2 no distinguen entre modelos. Aquí casi cualquier modelo con memoria queda alrededor de 90, muy por debajo del que no la tiene (127,5); entre ellos no hay un ganador claro.

### Estacionalidad: SARIMA

Un ARMA no sabe que junio se parece a junio. El **SARIMA** agrega términos en el rezago estacional. La notación $(p, d, q) \times (P, D, Q)_{12}$ indica los órdenes ordinarios, los estacionales y el número de diferencias ($d$ de un mes y $D$ de doce). Por ejemplo, $(1,0,0)\times(1,0,0)_{12}$ usa el mes anterior, el mismo mes del año anterior y su producto.
""")

nb.code(r"""
candidatos = {"ARMA(1,1)": ((1, 0, 1), (0, 0, 0, 0)), "SARIMA (1,0,0)×(1,0,0)₁₂": ((1, 0, 0), (1, 0, 0, 12)),
              "SARIMA (1,0,1)×(1,0,0)₁₂": ((1, 0, 1), (1, 0, 0, 12)), "SARIMA (2,0,0)×(1,0,0)₁₂": ((2, 0, 0), (1, 0, 0, 12))}
ajustes = {k: SARIMAX(y, order=o, seasonal_order=s, trend="c").fit(disp=0) for k, (o, s) in candidatos.items()}
for k, m in ajustes.items():
    lb = sm.stats.acorr_ljungbox(m.resid[13:], lags=[12], model_df=0)["lb_pvalue"].iloc[0]
    print(f"{k:28} AIC = {m.aic:6.1f} · Ljung-Box (12 rezagos): p = {lb:.2f}")

m = ajustes["SARIMA (1,0,0)×(1,0,0)₁₂"]
print(m.params.round(3).to_dict())
fig, ax = plt.subplots(1, 2, figsize=(11, 2.8))
ax[0].plot(m.resid[13:], color="#08519c")
ax[0].axhline(0, color="gray", lw=0.8)
ax[0].set_title("Residuos del SARIMA (1,0,0)×(1,0,0)₁₂")
plot_acf(m.resid[13:], lags=24, ax=ax[1], title="ACF de los residuos", auto_ylims=True)
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Si el modelo capturó toda la dependencia, los **residuos** deben parecer ruido blanco: sin autocorrelación. La prueba de **Ljung-Box** lo revisa para varios rezagos a la vez; un $p$ alto es buena señal. El ARMA(1,1) no la pasa: le falta la estacionalidad. Los tres SARIMA sí, con un AIC casi 20 puntos menor y diferencias mínimas entre ellos. Nos quedamos con el más simple. Sus coeficientes se leen directamente: 0,58 para el mes anterior y 0,50 para el mismo mes del año pasado.

Que los residuos no tengan autocorrelación no significa que todo esté bien: enero de 2024 sigue siendo un residuo enorme, que el modelo no explica.

:::{note} ¿Y la no estacionariedad?
Dejamos $d = 0$ aunque las pruebas sugerían diferenciar. Un AR sin diferenciar supone que la serie **vuelve** a su media, lo que es razonable para un conteo de emergencias. En la sección 7 compararemos con una versión diferenciada: lo decide la evaluación, no la prueba.
:::

## 6. Pronosticar con intervalos

Un pronóstico sin incertidumbre está incompleto. El modelo entrega un intervalo, que se ensancha con el horizonte. Ajustamos hasta diciembre de 2024 y pronosticamos todo 2025:
""")

nb.code(r"""
def ajustar(serie, orden=(1, 0, 0), estacional=(1, 0, 0, 12), exog=None):
    return SARIMAX(serie, order=orden, seasonal_order=estacional, trend="c", exog=exog).fit(disp=0)

pron = ajustar(y[:"2024"]).get_forecast(12)
ic = np.exp(pron.conf_int(alpha=0.2))
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.plot(n["2022":], color="#333", label="observado")
ax.plot(np.exp(pron.predicted_mean), color="#d95f02", label="pronóstico hecho en diciembre de 2024")
ax.fill_between(ic.index, ic.iloc[:, 0], ic.iloc[:, 1], color="#d95f02", alpha=0.2, label="intervalo del 80 %")
ax.set(ylabel="reportes por mes", title="Pronóstico de 2025")
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
dentro = ((n["2025"] >= ic.iloc[:, 0]) & (n["2025"] <= ic.iloc[:, 1])).sum()
print(f"Total de 2025: pronosticado {np.exp(pron.predicted_mean).sum():,.0f} · observado {n['2025'].sum():,} · meses dentro del intervalo: {dentro} de 12")
""")

nb.md(r"""
Un resultado excelente: el total anual queda a un 2 % del observado y los doce meses caen dentro del intervalo. Demasiado bueno para un intervalo del 80 %, del que se esperaría que fallara en dos o tres meses. ¿Suerte o mérito? (El exponencial del pronóstico en logaritmo es la **mediana** pronosticada, no la media; por eso la suma es solo aproximada.)

## 7. Evaluar con origen móvil

Un solo pronóstico no permite juzgar un modelo. Con **origen móvil** repetimos el ejercicio desde cada mes: con los datos hasta el mes $t$, ajustar y pronosticar de 1 a 6 meses; luego avanzar un mes. Empezamos con cuatro años de historia. Las líneas base son tres:

- **ingenua**: el próximo mes será igual a este;
- **ingenua estacional**: será igual al mismo mes del año pasado;
- **promedio del mes**: la media histórica de ese mes del calendario.
""")

nb.code(r"""
H, INICIO = 6, 48

def base_ingenua(s):      return np.repeat(s.iloc[-1], H)
def base_estacional(s):   return s.iloc[-12:].to_numpy()[:H]
def base_mes(s):
    futuros = pd.date_range(s.index[-1], periods=H + 1, freq="MS")[1:]
    return np.array([s[s.index.month == f.month].mean() for f in futuros])
def sarima(orden, est):   return lambda s: ajustar(s, orden, est).forecast(H).to_numpy()

metodos = {"ingenua": base_ingenua, "ingenua estacional": base_estacional, "promedio del mes": base_mes,
           "AR(1)": sarima((1, 0, 0), (0, 0, 0, 0)), "ARMA(1,1)": sarima((1, 0, 1), (0, 0, 0, 0)),
           "SARIMA (1,0,0)×(1,0,0)₁₂": sarima((1, 0, 0), (1, 0, 0, 12)),
           "SARIMA (1,0,0)×(0,1,1)₁₂": lambda s: SARIMAX(s, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12)).fit(disp=0).forecast(H).to_numpy()}
errores = []
for nombre, f in metodos.items():
    for t in range(INICIO, len(y) - H + 1):
        for h, (real, p) in enumerate(zip(y.iloc[t:t + H], f(y.iloc[:t])), 1):
            errores.append({"método": nombre, "h": h, "anio": y.index[t + h - 1].year, "error": real - p})
errores = pd.DataFrame(errores)

def rmse(s):
    return np.sqrt((s**2).mean())
tabla = errores.groupby(["método", "h"])["error"].apply(rmse).unstack().loc[list(metodos)]
tabla.columns = [f"{h} mes" + ("es" if h > 1 else "") for h in tabla.columns]
print("RMSE en log(reportes), por horizonte")
tabla.round(3)
""")

nb.md(r"""
El SARIMA sin diferenciar es el mejor en todos los horizontes, pero la ventaja depende del plazo: a un mes mejora un 17 % a la ingenua, y a seis meses apenas un 8 % a la **ingenua estacional**, que es una resta de una línea. Los modelos sin estacionalidad, AR(1) y ARMA(1,1), pierden frente a ella a partir del segundo mes.

¿Y por año?
""")

nb.code(r"""
anual = errores[errores["h"] == 1].groupby(["método", "anio"])["error"].apply(rmse).unstack().loc[list(metodos)]
print("RMSE a 1 mes, por año evaluado")
anual.round(3)
""")

nb.md(r"""
Aquí está la respuesta a la pregunta anterior. El error de 2025 (0,135) es menos de la cuarta parte del de 2024 (0,599): 2025 fue un año **fácil**. Si hubiéramos evaluado solo con 2025, habríamos anunciado un modelo excelente; solo con 2024, uno mediocre. Un único año de prueba, por honesto que sea, es una sola muestra del futuro.

### ¿Cumplen los intervalos?

Un intervalo del 80 % debería contener el valor observado cerca del 80 % de las veces. Es fácil de comprobar y casi nadie lo hace:
""")

nb.code(r"""
filas = []
for t in range(INICIO, len(y) - H + 1):
    f = ajustar(y.iloc[:t]).get_forecast(H)
    for nivel in [0.5, 0.8, 0.95]:
        c = f.conf_int(alpha=1 - nivel).to_numpy()
        real = y.iloc[t:t + H].to_numpy()
        filas += [{"nivel": f"{nivel:.0%}", "anio": a.year, "dentro": d} for a, d in zip(y.index[t:t + H], (real >= c[:, 0]) & (real <= c[:, 1]))]
cob = pd.DataFrame(filas)
tabla_c = cob.pivot_table(index="nivel", columns="anio", values="dentro").assign(total=cob.groupby("nivel")["dentro"].mean())
print("Cobertura observada de los intervalos")
tabla_c.round(2)
""")

nb.md(r"""
En total, la cobertura parece razonable: 77 % para el intervalo del 80 %. Pero el total esconde dos fallas opuestas. En 2024, el intervalo del 95 % contuvo la realidad solo el 65 % de las veces; en 2025, el del 50 % la contuvo el 93 %. Los intervalos suponen que la variabilidad es constante, y no lo es. El momento en que más se necesita un buen intervalo, una temporada extrema, es justo cuando este falla.

:::{warning} Consecuencia práctica
Un intervalo calculado con años normales no sirve para planear el peor caso. Para decisiones de preparación conviene complementar el pronóstico con **escenarios**: ¿qué pasaría si se repite enero de 2024?
:::

## 8. Variables externas: ¿ayuda El Niño?

La «X» de SARIMA**X** permite agregar variables externas. Probamos el ONI con **dos meses de rezago**, como en el cuaderno 01. Para pronosticar a un mes ese valor ya es casi conocido. Para pronosticar a seis, no: habría que **pronosticar también el ONI**. Usar el valor observado sería fuga de información. Por eso evaluamos solo a un mes:
""")

nb.code(r"""
oni = ungrd.cargar_oni().set_index("fecha")["oni"]
x = oni.shift(2).reindex(meses).rename("oni_2").to_frame()
con, sin = [], []
for t in range(INICIO, len(y)):
    real = y.iloc[t]
    con.append(real - ajustar(y.iloc[:t], exog=x.iloc[:t]).forecast(1, exog=x.iloc[[t]]).iloc[0])
    sin.append(real - ajustar(y.iloc[:t]).forecast(1).iloc[0])
d = pd.DataFrame({"sin ONI": sin, "con ONI": con}, index=y.index[INICIO:])
print((d**2).groupby(d.index.year).mean().pow(0.5).round(3))
print("Todo el periodo:", d.apply(rmse).round(3).to_dict())
mx = ajustar(y, exog=x)
print(f"Coeficiente del ONI (toda la serie): {mx.params['oni_2']:.3f} ± {mx.bse['oni_2']:.3f}")

dif = d["sin ONI"]**2 - d["con ONI"]**2
boot = [dif.sample(len(dif), replace=True, random_state=s).mean() for s in range(2000)]
print(f"Mejora media del error cuadrático: {dif.mean():.3f}, intervalo bootstrap del 95 %: [{np.quantile(boot, 0.025):.3f}, {np.quantile(boot, 0.975):.3f}]")
""")

nb.md(r"""
El ONI ayuda en 2024, el año de El Niño fuerte, y estorba un poco en los demás. En promedio el error baja de 0,420 a 0,386, pero el intervalo *bootstrap* de la mejora **incluye el cero**: con 36 meses de evaluación y un solo episodio fuerte, no podemos asegurar que la mejora se repita. Es una hipótesis razonable, con sentido físico y evidencia insuficiente. Hay que decirlo así, y volver a medir con el próximo El Niño.

## 9. Ejercicios
""")

nb.ejercicio(1, r"""
Repita la evaluación de origen móvil a 1 mes con los **incendios forestales** (use `np.log1p`). Compare la ingenua estacional, la ingenua y el SARIMA $(1,0,0)\times(1,0,0)_{12}$.
""")
nb.solucion(r"""
f = e[e["evento"] == "INCENDIO FORESTAL"]
yf = np.log1p(f.groupby(f["fecha"].dt.to_period("M").dt.to_timestamp()).size().reindex(meses, fill_value=0)).asfreq("MS")
for nombre in ["ingenua", "ingenua estacional", "SARIMA (1,0,0)×(1,0,0)₁₂"]:
    err = pd.Series([yf.iloc[t] - metodos[nombre](yf.iloc[:t])[0] for t in range(INICIO, len(yf) - 1)])
    print(f"{nombre:26} RMSE = {rmse(err):.3f}")
# Los incendios son mucho más variables que el total: el error es mayor con cualquier método. El SARIMA sigue
# siendo el mejor, y la ingenua estacional es la peor porque un año de muchos incendios no anuncia otro igual.
""")

nb.ejercicio(2, r"""
¿Cuánto mejora el promedio simple de los pronósticos del SARIMA y de la ingenua estacional? Combinar pronósticos suele ser difícil de superar. Calcule el RMSE por horizonte con la tabla `errores` (el error del promedio es el promedio de los errores).
""")
nb.solucion(r"""
ancho = errores.assign(i=errores.groupby(["método", "h"]).cumcount()).pivot(index=["h", "i"], columns="método", values="error")
ancho["combinación"] = ancho[["SARIMA (1,0,0)×(1,0,0)₁₂", "ingenua estacional"]].mean(axis=1)
print(ancho[["SARIMA (1,0,0)×(1,0,0)₁₂", "ingenua estacional", "combinación"]].groupby("h").agg(rmse).round(3))
# De dos meses en adelante, el promedio iguala al SARIMA; a un mes lo empeora. Combinar protege contra elegir
# mal el método, pero no mejora cuando uno de los dos es claramente superior.
""")

nb.ejercicio(3, r"""
Simule 500 series **independientes** de caminata aleatoria, de dos en dos, con 84 meses cada una, y calcule la correlación de cada par. ¿En qué fracción de los pares la correlación supera 0,5 en valor absoluto? Repita con ruido blanco. ¿Qué dice esto de correlacionar dos series con tendencia?
""")
nb.solucion(r"""
ruido = rng.normal(size=(250, 2, 84))
for nombre, s in [("caminata aleatoria", ruido.cumsum(axis=2)), ("ruido blanco", ruido)]:
    r = np.array([np.corrcoef(a, b)[0, 1] for a, b in s])
    print(f"{nombre:20} |r| > 0,5 en {(np.abs(r) > 0.5).mean():.0%} de los pares")
# Dos series no estacionarias sin ninguna relación aparecen muy correlacionadas con frecuencia: es la regresión
# espuria. Antes de correlacionar series, conviene diferenciarlas o quitarles la tendencia.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| descomposición | tendencia + estacionalidad + residuo | `STL` |
| estacionariedad | las propiedades de la serie no cambian con el tiempo | `adfuller`, `kpss`, `.diff()` |
| ACF y PACF | memoria total y memoria directa | `plot_acf`, `plot_pacf` |
| AR, MA, ARMA | regresión contra el pasado y contra los errores | `SARIMAX(order=(p, d, q))` |
| SARIMA | agrega el mismo mes de años anteriores | `seasonal_order=(P, D, Q, 12)` |
| diagnóstico | los residuos deben parecer ruido blanco | `acorr_ljungbox` |
| origen móvil | imitar el uso real, mes a mes, frente a líneas base | bucle sobre $t$ |
| cobertura | ¿el intervalo del 80 % contiene el 80 %? | `get_forecast().conf_int()` |
| variables externas | solo sirven si se conocen al pronosticar | `exog=` |

En el siguiente cuaderno, [Redes neuronales y visión](07-redes-neuronales-vision.ipynb), el modelo aprende sus propias variables, y los datos pasan de tablas a imágenes de satélite.

## Fuentes

- Hyndman, R. J. y Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.). OTexts. <https://otexts.com/fpp3/>
- Box, G. E. P., Jenkins, G. M., Reinsel, G. C. y Ljung, G. M. (2015). *Time Series Analysis: Forecasting and Control* (5.ª ed.). Wiley.
- Cleveland, R. B., Cleveland, W. S., McRae, J. E. y Terpenning, I. (1990). STL: A seasonal-trend decomposition procedure based on loess. *Journal of Official Statistics*, 6(1), 3–73.
- Kwiatkowski, D., Phillips, P. C. B., Schmidt, P. y Shin, Y. (1992). Testing the null hypothesis of stationarity against the alternative of a unit root. *Journal of Econometrics*, 54, 159–178. <https://doi.org/10.1016/0304-4076(92)90104-Y>
- Granger, C. W. J. y Newbold, P. (1974). Spurious regressions in econometrics. *Journal of Econometrics*, 2(2), 111–120. <https://doi.org/10.1016/0304-4076(74)90034-7>
- Seabold, S. y Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. *SciPy 2010*. <https://www.statsmodels.org/>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). NOAA CPC. *Oceanic Niño Index*.
""")

if __name__ == "__main__":
    guardar(nb)
