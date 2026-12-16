from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/01-supervisado-evaluacion.ipynb", "Aprendizaje supervisado y evaluación de modelos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- plantear un problema de aprendizaje supervisado y compararlo siempre con una línea base;
- ajustar una regresión lineal, interpretar sus coeficientes y revisar sus supuestos;
- explicar la regresión como un estimador de **máxima verosimilitud** y como un estimador **bayesiano**;
- reconocer el **sobreajuste** y la compensación entre **sesgo y varianza**;
- controlar la complejidad con **regularización** (Ridge y Lasso);
- estimar el error de un modelo con **validación cruzada** que respete el tiempo, y medir su incertidumbre con ***bootstrap***.
:::

En el **aprendizaje supervisado** se tienen ejemplos con su respuesta: pares $(x_i, y_i)$. El objetivo es aprender una función $\hat f$ que prediga bien $y$ para un $x$ **nuevo**. La palabra clave es *nuevo*. Cualquier modelo flexible puede reproducir los datos con los que se entrenó; lo difícil, y lo que importa, es **generalizar**. Por eso este cuaderno dedica tanto espacio a evaluar como a ajustar.

Hay dos grandes tipos de problemas: la **regresión**, cuando $y$ es un número, y la **clasificación**, cuando $y$ es una categoría. Este cuaderno trata la regresión. Las ideas de evaluación (sobreajuste, validación cruzada, *bootstrap*) valen para los dos, y el cuaderno 02 las aplica a la clasificación.

**El caso.** Retomamos el problema del cuaderno 10 de [Fundamentos](../fundamentos/10-ingenieria-caracteristicas.ipynb): pronosticar cuántas emergencias reportará cada departamento el mes siguiente, a partir de su historia y del índice de El Niño (ONI).
""")

nb.md(r"""
## 1. Los datos, la tarea y la línea base

Construimos la tabla departamento × mes con los reportes de la UNGRD de 2019 a 2025, como en Fundamentos 10. Los conteos son muy asimétricos (la mediana es 6 reportes y el máximo pasa de 200), así que modelamos $y = \log(1 + \text{reportes})$. En esa escala, un error de 0,1 equivale a equivocarse en cerca de 10 %, sin importar si el departamento reporta 5 o 150 emergencias.

Las variables explicativas usan solo el pasado:

| Variable | Significado |
| --- | --- |
| `y_1`, `y_12` | $y$ del mes anterior y del mismo mes del año anterior |
| `y_m3`, `y_m12` | promedio de $y$ en los 3 y en los 12 meses anteriores |
| `mes_sen`, `mes_cos` | el mes en un círculo (codificación cíclica) |
| `oni` | índice ONI de El Niño con el rezago que más se correlaciona |
""")

nb.code(CARGAR_UNGRD + r"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

e = ungrd.cargar_emergencias()
e = e[e["departamento"] != "PERU"]
e["mes"] = e["fecha"].dt.to_period("M").dt.to_timestamp()

conteo = e.groupby(["departamento", "mes"]).size().rename("reportes")
rejilla = pd.MultiIndex.from_product([conteo.index.levels[0], pd.date_range("2019-01-01", "2025-12-01", freq="MS")],
                                     names=["departamento", "mes"])
d = conteo.reindex(rejilla, fill_value=0).reset_index().sort_values(["departamento", "mes"])

d["y"] = np.log1p(d["reportes"])
g = d.groupby("departamento")["y"]
d["y_1"] = g.shift(1)
d["y_12"] = g.shift(12)
d["y_m3"] = g.transform(lambda s: s.shift(1).rolling(3).mean())
d["y_m12"] = g.transform(lambda s: s.shift(1).rolling(12).mean())
d["mes_sen"] = np.sin(2 * np.pi * d["mes"].dt.month / 12)
d["mes_cos"] = np.cos(2 * np.pi * d["mes"].dt.month / 12)

# ONI con el rezago (0 a 6 meses) que más se correlaciona con y
oni = ungrd.cargar_oni().set_index("fecha")["oni"]
correl = {k: d["y"].corr(d["mes"].map(oni.shift(k))) for k in range(7)}
rezago = max(correl, key=correl.get)
d["oni"] = d["mes"].map(oni.shift(rezago))

d = d.dropna(subset=["y_12", "y_m12"]).reset_index(drop=True)      # 2019 solo sirve de historia
X_COLS = ["y_1", "y_12", "y_m3", "y_m12", "mes_sen", "mes_cos", "oni"]
print(f"Rezago del ONI: {rezago} meses · {len(d):,} filas, {d['departamento'].nunique()} departamentos, "
      f"{d['mes'].min():%Y-%m} a {d['mes'].max():%Y-%m}")
""")

nb.md(r"""
**Entrenamiento y prueba.** Con datos en el tiempo, la prueba honesta es el **futuro**. Entrenamos con 2020–2024 y guardamos 2025 como prueba: no lo tocaremos hasta el final de cada sección.

**La línea base.** Antes de cualquier modelo hay que saber cuánto se logra sin él. Si un modelo no supera una regla trivial, no sirve, por sofisticado que sea. Las reglas triviales aquí son «el mes que viene será como este mes» (`y_1`), «como el mismo mes del año pasado» (`y_12`) o «como el promedio del último año» (`y_m12`).

La métrica es la **raíz del error cuadrático medio** (RMSE, por sus siglas en inglés): $\sqrt{\tfrac{1}{n}\sum (y_i - \hat y_i)^2}$, en las mismas unidades que $y$.
""")

nb.code(r"""
from sklearn.metrics import root_mean_squared_error as rmse

entrena = d[d["mes"].dt.year <= 2024]
prueba = d[d["mes"].dt.year == 2025]
X_tr, y_tr = entrena[X_COLS], entrena["y"]
X_te, y_te = prueba[X_COLS], prueba["y"]
print(f"Entrenamiento: {len(entrena):,} filas · Prueba (2025): {len(prueba):,} filas\n")

bases = {"igual al mes anterior (y_1)": "y_1", "igual al año anterior (y_12)": "y_12",
         "promedio de 12 meses (y_m12)": "y_m12"}
resultados = {nombre: rmse(y_te, prueba[col]) for nombre, col in bases.items()}
pd.Series(resultados, name="RMSE en 2025").round(3).to_frame()
""")

nb.md(r"""
El promedio de los últimos 12 meses es la mejor regla trivial. Ese es el número que cualquier modelo debe batir.

## 2. Regresión lineal y sus supuestos

La regresión lineal supone que

$$y_i = \beta_0 + \beta_1 x_{i1} + \dots + \beta_p x_{ip} + \varepsilon_i,$$

y elige los $\beta$ que minimizan la suma de los errores al cuadrado (**mínimos cuadrados ordinarios**, MCO). `statsmodels` entrega además los errores estándar y los intervalos de confianza de cada coeficiente.
""")

nb.code(r"""
import statsmodels.formula.api as smf

mco = smf.ols("y ~ " + " + ".join(X_COLS), data=entrena).fit()
resultados["regresión lineal"] = rmse(y_te, mco.predict(prueba))
tabla = pd.DataFrame({"coeficiente": mco.params, "IC 95 % inf.": mco.conf_int()[0], "IC 95 % sup.": mco.conf_int()[1],
                      "p": mco.pvalues}).round(3)
print(f"R² = {mco.rsquared:.3f} · RMSE en 2025 = {resultados['regresión lineal']:.3f} "
      f"(línea base: {resultados['promedio de 12 meses (y_m12)']:.3f})")
tabla
""")

nb.md(r"""
**Cómo leer los coeficientes.** Cada uno es el cambio esperado en $y$ cuando su variable sube una unidad *y las demás quedan fijas*. Como $y$ es un logaritmo:

- `y_1` ≈ 0,42: si el mes pasado tuvo (aproximadamente) el doble de reportes, se esperan cerca de $2^{0,42} - 1 \approx 34\,\%$ más este mes (manteniendo fijos los promedios).
- `oni` ≈ 0,065: un grado más de anomalía en el Pacífico, dos meses antes, se asocia con $e^{0,065} - 1 \approx 7\,\%$ más reportes. Es un efecto pequeño pero con un intervalo que no incluye el cero.
- `y_m3` ≈ 0: una vez se conocen el mes anterior y el promedio anual, el promedio trimestral no agrega nada. Está **correlacionado** con las otras variables de historia.

La regresión ya supera a la línea base. Antes de confiar en sus intervalos de confianza hay que revisar los **supuestos** en los que se basan:

| Supuesto | Qué pasa si falla | Cómo se revisa |
| --- | --- | --- |
| Linealidad | predicciones sesgadas | residuos frente a valores ajustados |
| Varianza constante (homocedasticidad) | intervalos de confianza equivocados | mismo gráfico; prueba de Breusch-Pagan |
| Independencia de los errores | intervalos demasiado estrechos | autocorrelación; estadístico de Durbin-Watson |
| Normalidad de los errores | afecta los intervalos con muestras pequeñas | gráfico cuantil-cuantil |
""")

nb.code(r"""
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson

fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
ax[0].scatter(mco.fittedvalues, mco.resid, s=6, alpha=0.4)
ax[0].axhline(0, color="k", lw=0.8)
ax[0].set(xlabel="valor ajustado", ylabel="residuo", title="Residuos frente a ajustados")
stats.probplot(mco.resid, dist="norm", plot=ax[1])
ax[1].set_title("Cuantil-cuantil (normal)")
ax[1].get_lines()[0].set(markersize=2, alpha=0.5)
ax[1].set(xlabel="cuantiles teóricos", ylabel="cuantiles de los residuos")
ax[2].hist(mco.resid, bins=50)
ax[2].set(xlabel="residuo", title="Distribución de los residuos")
fig.tight_layout()
plt.show()

print(f"Breusch-Pagan p = {het_breuschpagan(mco.resid, mco.model.exog)[1]:.1e}  (p pequeño: la varianza no es constante)")
print(f"Durbin-Watson = {durbin_watson(mco.resid):.2f}  (cerca de 2: sin autocorrelación de primer orden)")
""")

nb.md(r"""
El gráfico de residuos muestra **franjas diagonales** abajo a la izquierda: son los meses con 0, 1, 2… reportes. Como $y$ solo toma esos pocos valores, cada valor forma una recta, y en esos meses el modelo tiende a predecir de más. La varianza no es constante (Breusch-Pagan lo confirma). La distribución de los residuos se acerca bastante a una normal, con pequeñas desviaciones en las colas. Durbin-Watson cerca de 2 dice que los rezagos ya capturan la memoria de la serie.

¿Qué hacer? Para **predecir**, los supuestos importan menos: lo que cuenta es el error en datos nuevos, que mediremos directamente. Para **interpretar** coeficientes e intervalos, conviene usar errores estándar robustos (`fit(cov_type="HC3")`) o, como en la sección 9, el *bootstrap*. Otra opción es un modelo hecho para conteos, como la regresión de Poisson del ejercicio 2.

## 3. Máxima verosimilitud

¿Por qué minimizar *cuadrados* y no valores absolutos u otra cosa? Una respuesta viene de la probabilidad. Si los errores son normales, $\varepsilon_i \sim \mathcal N(0, \sigma^2)$, la probabilidad de observar los datos, vista como función de los parámetros, es la **verosimilitud**:

$$L(\beta, \sigma) = \prod_{i=1}^n \frac{1}{\sqrt{2\pi}\,\sigma} \exp\!\left(-\frac{(y_i - x_i^\top\beta)^2}{2\sigma^2}\right).$$

El estimador de **máxima verosimilitud** (MV) elige los parámetros que hacen más probables los datos observados. Tomando el logaritmo, maximizar $L$ equivale a minimizar

$$-\log L = \frac{n}{2}\log(2\pi\sigma^2) + \frac{1}{2\sigma^2}\sum_i (y_i - x_i^\top\beta)^2,$$

y para cualquier $\sigma$ eso es minimizar la suma de cuadrados. **Mínimos cuadrados es máxima verosimilitud con errores normales.** Comprobémoslo minimizando $-\log L$ con un optimizador numérico, sin usar la fórmula de MCO:
""")

nb.code(r"""
from scipy.optimize import minimize

Xm = np.column_stack([np.ones(len(X_tr)), X_tr.to_numpy()])      # columna de unos para el intercepto
yv = y_tr.to_numpy()
n = len(yv)

def menos_log_verosimilitud(theta):
    beta, sigma = theta[:-1], np.exp(theta[-1])                   # log σ: así σ siempre es positivo
    r = yv - Xm @ beta
    return n / 2 * np.log(2 * np.pi * sigma**2) + r @ r / (2 * sigma**2)

opt = minimize(menos_log_verosimilitud, x0=np.zeros(Xm.shape[1] + 1), method="BFGS")
comparacion = pd.DataFrame({"MCO": mco.params.to_numpy(), "máxima verosimilitud": opt.x[:-1]}, index=mco.params.index)
print(comparacion.round(4))
print(f"\nσ por MV: {np.exp(opt.x[-1]):.4f} = √(SCR/n) = {np.sqrt(mco.ssr / n):.4f}")
print(f"σ de MCO: {np.sqrt(mco.scale):.4f} = √(SCR/(n − p − 1)), la versión sin sesgo")
""")

nb.md(r"""
Los coeficientes coinciden hasta el cuarto decimal. La única diferencia está en $\sigma$: MV divide la suma de cuadrados de los residuos (SCR) entre $n$, y MCO entre $n - p - 1$ para corregir un pequeño sesgo. Con casi 2 000 filas la diferencia es despreciable.

La ventaja de pensar en verosimilitud es que **se generaliza**. Si $y$ es un conteo, se usa una distribución de Poisson en lugar de la normal; si es sí o no, una de Bernoulli, y se obtiene la regresión logística del cuaderno 02. El procedimiento es siempre el mismo: escribir la verosimilitud y maximizarla.

## 4. Estimación bayesiana: sumar lo que ya se sabe

La máxima verosimilitud usa solo los datos. El enfoque **bayesiano** combina los datos con una **distribución previa** sobre los parámetros, que expresa lo que se sabía antes de verlos:

$$\underbrace{p(\beta \mid \text{datos})}_{\text{posterior}} \;\propto\; \underbrace{p(\text{datos} \mid \beta)}_{\text{verosimilitud}} \times \underbrace{p(\beta)}_{\text{previa}}.$$

Si la previa es normal, $\beta \sim \mathcal N(\mu_0, \tau^2 I)$, y los errores también, la posterior es normal con una fórmula cerrada:

$$\Sigma_{\text{post}} = \left(\frac{X^\top X}{\sigma^2} + \frac{I}{\tau^2}\right)^{-1}, \qquad \mu_{\text{post}} = \Sigma_{\text{post}}\left(\frac{X^\top y}{\sigma^2} + \frac{\mu_0}{\tau^2}\right).$$

La media posterior es un **promedio ponderado** entre lo que dicen los datos y lo que decía la previa. Si $\tau$ es grande (previa vaga), dominan los datos; si $\tau$ es pequeña (previa firme), domina la previa.

**Un uso práctico: departamentos con poca historia.** Suponga que en cada departamento solo tiene 24 meses de datos (2023–2024). Una regresión con 8 parámetros y 24 filas por departamento sobreajusta. Pero se sabe algo: los demás departamentos siguen una dinámica parecida. Usamos como previa el modelo ajustado con los **otros** 32 departamentos, y dejamos que los datos de cada uno lo corrijan.
""")

nb.code(r"""
def matriz(df):
    return np.column_stack([np.ones(len(df)), df[X_COLS].to_numpy()])

def posterior(X, y, mu0, tau, sigma2):
    precision = X.T @ X / sigma2 + np.eye(X.shape[1]) / tau**2
    cov = np.linalg.inv(precision)
    return cov @ (X.T @ y / sigma2 + mu0 / tau**2), cov

filas, coef_y1 = [], []
for dep in sorted(d["departamento"].unique()):
    otros = entrena[entrena["departamento"] != dep]
    local = entrena[(entrena["departamento"] == dep) & (entrena["mes"].dt.year >= 2023)]
    futuro = prueba[prueba["departamento"] == dep]

    A = matriz(otros)
    mu0 = np.linalg.lstsq(A, otros["y"], rcond=None)[0]               # previa: el modelo de los demás
    sigma2 = np.mean((otros["y"] - A @ mu0) ** 2)
    XL, yL = matriz(local), local["y"].to_numpy()
    b_local = np.linalg.lstsq(XL, yL, rcond=None)[0]                   # solo los 24 meses propios

    fila = {"departamento": dep, "solo los demás (previa)": rmse(futuro["y"], matriz(futuro) @ mu0),
            "solo sus 24 meses": rmse(futuro["y"], matriz(futuro) @ b_local)}
    for tau in [0.03, 0.1, 0.3, 1.0]:
        m, cov = posterior(XL, yL, mu0, tau, sigma2)
        fila[f"bayes τ={tau}"] = rmse(futuro["y"], matriz(futuro) @ m)
        if tau == 0.1:
            coef_y1.append((dep, mu0[1], b_local[1], m[1], np.sqrt(cov[1, 1])))
    filas.append(fila)

bayes = pd.DataFrame(filas).set_index("departamento")
bayes.agg(["mean", "median"]).round(3).rename(index={"mean": "RMSE 2025 promedio", "median": "RMSE 2025 mediana"})
""")

nb.md(r"""
Con solo 24 meses, la regresión propia de cada departamento es mala: su RMSE casi duplica la del modelo de los demás. La posterior con una previa firme ($\tau = 0{,}1$) recupera casi todo ese error, y a medida que la previa se debilita ($\tau = 1$) el resultado se acerca al de la regresión local. Note que ninguna posterior supera a la previa sola: la dinámica de las emergencias es tan parecida entre departamentos que 24 meses propios no le enseñan casi nada nuevo al modelo común. La ventaja del enfoque bayesiano es que no obliga a elegir entre los dos extremos: el peso de los datos propios crece a medida que hay más (ejercicio 3).

El gráfico muestra el efecto en un coeficiente, el de `y_1`. La estimación local salta de un departamento a otro; la posterior **encoge** cada estimación hacia el valor común y le pone un intervalo creíble:
""")

nb.code(r"""
c = pd.DataFrame(coef_y1, columns=["dep", "previa", "local", "posterior", "de"]).sort_values("local")
fig, ax = plt.subplots(figsize=(11, 4))
x = np.arange(len(c))
ax.scatter(x, c["local"], color="tab:gray", s=18, label="solo sus 24 meses (MCO)")
ax.errorbar(x, c["posterior"], yerr=1.96 * c["de"], fmt="o", color="tab:blue", ms=4, capsize=2,
            label="posterior (τ = 0,1) con intervalo del 95 %")
ax.axhline(c["previa"].mean(), color="tab:orange", ls="--", label="previa: modelo de los demás")
ax.set_xticks(x, c["dep"].str.title(), rotation=90, fontsize=7)
ax.set_ylabel("coeficiente de y_1")
ax.set_title("Encogimiento bayesiano del coeficiente del mes anterior")
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
""")

nb.md(r"""
:::{note} La regresión Ridge es una estimación bayesiana
Si la previa está centrada en cero, $\mu_0 = 0$, la media posterior es exactamente la solución de la regresión **Ridge** de la sección 7 con penalización $\alpha = \sigma^2 / \tau^2$. Regularizar es, en el fondo, declarar una previa: «creo que los coeficientes son pequeños». `sklearn.linear_model.BayesianRidge` va un paso más allá y estima $\tau$ y $\sigma$ a partir de los datos.
:::
""")

nb.code(r"""
from sklearn.linear_model import Ridge

local = entrena[(entrena["departamento"] == "TOLIMA") & (entrena["mes"].dt.year >= 2023)]
XL, yL = matriz(local), local["y"].to_numpy()
tau, sigma2 = 0.2, 0.5
m_bayes, _ = posterior(XL, yL, np.zeros(XL.shape[1]), tau, sigma2)
m_ridge = Ridge(alpha=sigma2 / tau**2, fit_intercept=False).fit(XL, yL).coef_
print("¿Media posterior = Ridge?", np.allclose(m_bayes, m_ridge))
""")

nb.md(r"""
## 5. Sobreajuste: más complejo no es mejor

Un modelo más flexible siempre se ajusta mejor a los datos de entrenamiento. ¿También predice mejor? Hagamos la regresión más flexible con **términos polinómicos**: con grado 2 se agregan los cuadrados y los productos de pares de variables ($y_1^2$, $y_1 \cdot \text{oni}$, …); con grado 3, los cubos y los productos de tríos, y así sucesivamente.
""")

nb.code(r"""
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression

filas = []
for grado in [1, 2, 3, 4]:
    m = make_pipeline(PolynomialFeatures(grado, include_bias=False), StandardScaler(), LinearRegression())
    m.fit(X_tr, y_tr)
    filas.append({"grado": grado, "variables": m[0].n_output_features_,
                  "RMSE entrenamiento": rmse(y_tr, m.predict(X_tr)), "RMSE prueba 2025": rmse(y_te, m.predict(X_te))})
complejidad = pd.DataFrame(filas).set_index("grado")
complejidad.round(3)
""")

nb.code(r"""
fig, ax = plt.subplots(figsize=(6, 3.8))
ax.plot(complejidad["variables"], complejidad["RMSE entrenamiento"], "o-", label="entrenamiento")
ax.plot(complejidad["variables"], complejidad["RMSE prueba 2025"], "s-", label="prueba (2025)")
for grado, fila in complejidad.iterrows():
    ax.annotate(f"grado {grado}", (fila["variables"], fila["RMSE prueba 2025"]), textcoords="offset points",
                xytext=(4, 6), fontsize=8)
ax.set(xscale="log", xlabel="número de variables (escala log)", ylabel="RMSE", title="Complejidad y error")
ax.legend()
fig.tight_layout()
plt.show()
""")

nb.md(r"""
El error de entrenamiento baja sin parar. El de prueba baja hasta el grado 2 y después sube: con grado 4 y más de 300 variables, el modelo ya no aprende la dinámica de las emergencias, sino el **ruido** particular de 2020–2024. Eso es el **sobreajuste**. Su contrario, el **subajuste**, es un modelo demasiado rígido para el patrón real.

Note un detalle: aquí el error de prueba es *menor* que el de entrenamiento. No es un error. El periodo de entrenamiento incluye años más difíciles de predecir que 2025; por ejemplo, 2024, cuando los reportes de incendios forestales pasaron de unos 3 300 a casi 7 800, sobre todo entre enero y marzo, con El Niño. El error depende del periodo evaluado, y la validación cruzada de la sección 8 lo hará visible.

## 6. Sesgo y varianza

¿Por qué el error de prueba tiene forma de U? El error esperado de un modelo en un punto nuevo se descompone en tres partes:

$$\mathbb E\big[(y - \hat f(x))^2\big] = \underbrace{\big(f(x) - \mathbb E[\hat f(x)]\big)^2}_{\text{sesgo}^2} + \underbrace{\operatorname{Var}\big[\hat f(x)\big]}_{\text{varianza}} + \underbrace{\sigma^2}_{\text{ruido irreducible}}.$$

- El **sesgo** es cuánto se aleja, en promedio, el modelo de la verdad. Un modelo rígido tiene sesgo alto.
- La **varianza** es cuánto cambia el modelo si se entrena con otra muestra. Un modelo flexible tiene varianza alta.
- El **ruido** no se puede reducir con ningún modelo.

Para medir el sesgo hay que conocer la función verdadera $f$, y con datos reales nunca se conoce. Por eso **simulamos**: tomamos como verdad un ciclo anual bimodal, parecido al de las lluvias en la región andina (picos en abril-mayo y octubre-noviembre). Sacamos 300 muestras de 40 observaciones con ruido y ajustamos polinomios de distintos grados a cada una.
""")

nb.code(r"""
rng = np.random.default_rng(42)

def verdad(mes):                                   # ciclo bimodal: picos hacia abril y octubre
    return 1.5 + 0.8 * np.cos(np.pi * (mes - 4.5) / 3) + 0.3 * np.cos(2 * np.pi * (mes - 10) / 12)

malla = np.linspace(0.5, 11.5, 200)                # se evalúa sin los bordes, donde un polinomio extrapola
RUIDO, N, MUESTRAS = 0.5, 40, 300
grados = range(0, 11)
curvas = {gr: [] for gr in grados}
for _ in range(MUESTRAS):
    x = rng.uniform(0, 12, N)
    y = verdad(x) + rng.normal(0, RUIDO, N)
    for gr in grados:
        curvas[gr].append(np.polynomial.Polynomial.fit(x, y, gr)(malla))

descomp = pd.DataFrame({gr: {"sesgo²": np.mean((np.mean(c, axis=0) - verdad(malla)) ** 2),
                             "varianza": np.mean(np.var(c, axis=0))} for gr, c in curvas.items()}).T
descomp["error esperado"] = descomp["sesgo²"] + descomp["varianza"] + RUIDO**2
descomp.index.name = "grado"
mejor_grado = int(descomp["error esperado"].idxmin())
print(f"Grado con menor error esperado: {mejor_grado}")
descomp.round(3).T
""")

nb.code(r"""
fig, ax = plt.subplots(1, 4, figsize=(15, 3.6), gridspec_kw={"width_ratios": [1, 1, 1, 1.3]})
for a, gr in zip(ax[:3], [1, mejor_grado, 10]):
    for c in curvas[gr][:25]:
        a.plot(malla, c, color="tab:blue", alpha=0.25, lw=0.8)
    a.plot(malla, verdad(malla), color="k", lw=2, label="verdad")
    a.set(ylim=(-0.5, 3.8), xlim=(0, 12), xlabel="mes", title=f"Grado {gr}")
ax[0].legend(fontsize=8)
ax[3].plot(descomp.index, descomp["sesgo²"], "o-", label="sesgo²")
ax[3].plot(descomp.index, descomp["varianza"], "s-", label="varianza")
ax[3].plot(descomp.index, descomp["error esperado"], "k^-", label="error esperado")
ax[3].axhline(RUIDO**2, color="gray", ls=":", label="ruido irreducible")
ax[3].set(yscale="log", xlabel="grado del polinomio", title="Descomposición del error")
ax[3].legend(fontsize=8)
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Con grado 1, las 25 rectas se parecen entre sí (varianza baja), pero ninguna capta los dos picos (sesgo alto). Con grado 10, las curvas siguen el ruido de cada muestra y se disparan cerca de los bordes, donde hay pocos datos: el sesgo es casi nulo y la varianza crece sin freno. El mejor grado está en el medio. **Esa es la compensación entre sesgo y varianza**, y es la razón de la U de la sección anterior.

Dos consecuencias prácticas:

- con **más datos**, la varianza baja y se puede usar un modelo más flexible;
- en lugar de elegir entre pocos modelos rígidos, se puede usar uno flexible y **frenar** su varianza. Eso hace la regularización.

## 7. Regularización: Ridge y Lasso

La regularización agrega a la suma de cuadrados una **penalización** por el tamaño de los coeficientes:

- **Ridge**: $\sum_i (y_i - x_i^\top\beta)^2 + \alpha \sum_j \beta_j^2$. Encoge todos los coeficientes hacia cero, sin anular ninguno.
- **Lasso**: $\sum_i (y_i - x_i^\top\beta)^2 + \alpha \sum_j |\beta_j|$. Encoge y además **anula** coeficientes: selecciona variables.

El hiperparámetro $\alpha$ fija la fuerza del freno. Como la penalización trata a todos los coeficientes por igual, las variables deben estar en la **misma escala**: por eso el `StandardScaler` va dentro del pipeline (cuaderno 07 de Fundamentos).

Probamos con el polinomio de grado 3 (119 variables), que sin freno ya sobreajustaba:
""")

nb.code(r"""
from sklearn.linear_model import Lasso
import warnings
from sklearn.exceptions import ConvergenceWarning
warnings.filterwarnings("ignore", category=ConvergenceWarning)

def polinomio(regresor, grado=3):
    return make_pipeline(PolynomialFeatures(grado, include_bias=False), StandardScaler(), regresor)

alfas_ridge = np.logspace(-2, 4, 25)
alfas_lasso = np.logspace(-4, -0.5, 25)
ridge = [polinomio(Ridge(alpha=a)).fit(X_tr, y_tr) for a in alfas_ridge]
lasso = [polinomio(Lasso(alpha=a, max_iter=20_000)).fit(X_tr, y_tr) for a in alfas_lasso]

fig, ax = plt.subplots(1, 3, figsize=(15, 3.8))
ax[0].plot(alfas_ridge, [m[-1].coef_ for m in ridge], lw=0.7)
ax[0].set(xscale="log", xlabel="α", ylabel="coeficiente", title="Ridge: todos se encogen")
ax[1].plot(alfas_lasso, [m[-1].coef_ for m in lasso], lw=0.7)
ax[1].set(xscale="log", xlabel="α", title="Lasso: muchos llegan a cero")
ax[2].plot(alfas_ridge, [rmse(y_te, m.predict(X_te)) for m in ridge], label="Ridge")
ax2 = ax[2].twiny()
ax2.plot(alfas_lasso, [rmse(y_te, m.predict(X_te)) for m in lasso], color="tab:orange", label="Lasso")
ax2.set_xscale("log")
ax[2].set(xscale="log", xlabel="α de Ridge (abajo) y de Lasso (arriba)", ylabel="RMSE prueba 2025",
          title="Error de prueba")
ax[2].axhline(complejidad.loc[3, "RMSE prueba 2025"], color="gray", ls=":", label="grado 3 sin freno")
ax[2].legend(handles=ax[2].get_lines() + ax2.get_lines(), fontsize=8)
fig.tight_layout()
plt.show()

activas = [(m[-1].coef_ != 0).sum() for m in lasso]
print(f"Lasso: de {len(lasso[0][-1].coef_)} variables quedan activas entre {min(activas)} y {max(activas)} según α")
""")

nb.md(r"""
Con un $\alpha$ moderado, los dos métodos llevan el error de prueba por debajo del polinomio de grado 3 sin freno, al nivel del mejor grado de la sección 5: el modelo conserva su flexibilidad, pero ya no persigue el ruido. Con un $\alpha$ excesivo, el error vuelve a subir porque el freno es tal que el modelo queda rígido (sesgo).

Pero hay una trampa en este gráfico: **elegimos $\alpha$ mirando el error de 2025**. Si después reportamos ese mismo error como «el desempeño del modelo», estamos haciendo trampa, porque la prueba ya influyó en el modelo. Hace falta una forma de elegir $\alpha$ *sin tocar* la prueba.

## 8. Validación cruzada

La **validación cruzada** estima el error en datos nuevos usando solo el entrenamiento. Se parte el entrenamiento en bloques (*folds*): se entrena con unos, se evalúa con el que quedó fuera y se rota. El promedio de esos errores estima el error de generalización y permite comparar modelos o elegir hiperparámetros.

La versión clásica, **k-fold**, reparte las filas **al azar**. Con series de tiempo eso es peligroso: el modelo se entrena con marzo y abril de 2024 y se evalúa con febrero de 2024. Tiene a mano el futuro y los vecinos inmediatos, algo que nunca ocurrirá en la práctica. La alternativa es una **validación temporal con origen móvil**: entrenar hasta el año $t-1$ y evaluar en el año $t$, para $t$ = 2021, 2022, 2023 y 2024.
""")

nb.code(r"""
from sklearn.model_selection import KFold, GridSearchCV, cross_val_score

anios = entrena["mes"].dt.year.to_numpy()
temporal = [(np.where(anios < t)[0], np.where(anios == t)[0]) for t in [2021, 2022, 2023, 2024]]
kfold = KFold(n_splits=5, shuffle=True, random_state=0)

modelo = polinomio(Ridge(alpha=100))
por_anio = -cross_val_score(modelo, X_tr, y_tr, cv=temporal, scoring="neg_root_mean_squared_error")
print("RMSE por año evaluado (origen móvil):", dict(zip([2021, 2022, 2023, 2024], por_anio.round(3))))
print(f"Promedio temporal: {por_anio.mean():.3f}")
print(f"Promedio k-fold al azar: {-cross_val_score(modelo, X_tr, y_tr, cv=kfold, scoring='neg_root_mean_squared_error').mean():.3f}")
""")

nb.md(r"""
La validación temporal muestra algo que el k-fold oculta: el error **cambia de un año a otro**. El peor bloque es 2021, porque el modelo solo tenía un año de historia para aprender, y ese año era 2020, el de la pandemia. El k-fold mezcla todos los años y entrega un solo número, más optimista que la experiencia de pronosticar año tras año. El promedio temporal, a su vez, es algo pesimista para el modelo final, que se entrena con cinco años y no con uno. Con datos espaciales pasa algo parecido: las filas vecinas se parecen, y conviene validar por regiones (Roberts *et al.*, 2017).

Ahora elegimos $\alpha$ con cada esquema mediante `GridSearchCV`, y **solo al final** miramos 2025:
""")

nb.code(r"""
rejilla = {"ridge__alpha": np.logspace(-2, 4, 13)}
for nombre, cv in [("k-fold al azar", kfold), ("temporal", temporal)]:
    busqueda = GridSearchCV(polinomio(Ridge()), rejilla, cv=cv, scoring="neg_root_mean_squared_error").fit(X_tr, y_tr)
    resultados[f"Ridge grado 3, α por CV {nombre}"] = rmse(y_te, busqueda.predict(X_te))
    print(f"{nombre:15} α elegido = {busqueda.best_params_['ridge__alpha']:>7.1f} · "
          f"RMSE estimado por CV = {-busqueda.best_score_:.3f} · RMSE real en 2025 = {resultados[f'Ridge grado 3, α por CV {nombre}']:.3f}")
""")

nb.md(r"""
Los dos esquemas eligen un $\alpha$ distinto. La validación temporal, castigada por los bloques con poca historia, prefiere un modelo más frenado. En 2025, un año más tranquilo, el modelo de k-fold acierta un poco más, pero la diferencia es pequeña frente al salto de error entre años. La lección no es que un esquema «gane», sino que **la estimación debe imitar el uso real**: si el modelo va a pronosticar el año siguiente, se valida pronosticando años siguientes.

:::{warning} Tres conjuntos, tres papeles
- **Entrenamiento**: para ajustar los coeficientes.
- **Validación** (o validación cruzada dentro del entrenamiento): para elegir el modelo y sus hiperparámetros.
- **Prueba**: se usa **una sola vez**, al final, para informar el desempeño. Si se vuelve a ella para ajustar algo, deja de ser prueba.
:::

Resumen de lo probado hasta aquí, todo evaluado en 2025:
""")

nb.code(r"""
pd.Series(resultados, name="RMSE en 2025").sort_values().round(3).to_frame()
""")

nb.md(r"""
## 9. *Bootstrap*: ¿cuánto confiar en una cifra?

La regresión baja el RMSE de la línea base de 0,69 a 0,61 en 2025. ¿Es una mejora real o pudo salir por azar con estos 396 meses-departamento? El ***bootstrap*** responde sin fórmulas: se **remuestrea con reemplazo** el conjunto de datos muchas veces, se recalcula la cifra en cada remuestra, y la dispersión de los resultados mide su incertidumbre.

Hay que decidir *qué* se remuestrea. Las filas de un mismo departamento no son independientes: comparten geografía, capacidad de reporte y, en la práctica, sus errores se parecen. Remuestrear filas sueltas finge que hay más información independiente de la que hay. El ***bootstrap* por conglomerados** remuestrea **departamentos completos**.
""")

nb.code(r"""
err_modelo = ((y_te - mco.predict(prueba)) ** 2).to_numpy()
err_base = ((y_te - prueba["y_m12"]) ** 2).to_numpy()
deps = prueba["departamento"].to_numpy()
grupos = [np.where(deps == u)[0] for u in np.unique(deps)]

def mejora(i):
    return np.sqrt(err_base[i].mean()) - np.sqrt(err_modelo[i].mean())

rng = np.random.default_rng(0)
B = 2000
por_filas = [mejora(rng.integers(0, len(deps), len(deps))) for _ in range(B)]
por_deptos = [mejora(np.concatenate([grupos[k] for k in rng.integers(0, len(grupos), len(grupos))])) for _ in range(B)]

print(f"Mejora observada (RMSE base − RMSE regresión): {mejora(np.arange(len(deps))):.3f}")
for nombre, valores in [("remuestreando filas", por_filas), ("remuestreando departamentos", por_deptos)]:
    inf, sup = np.percentile(valores, [2.5, 97.5])
    print(f"IC 95 % {nombre:28}: [{inf:.3f}, {sup:.3f}]  ancho {sup - inf:.3f}")

fig, ax = plt.subplots(figsize=(7, 3.2))
ax.hist(por_filas, bins=50, alpha=0.6, label="filas")
ax.hist(por_deptos, bins=50, alpha=0.6, label="departamentos")
ax.axvline(0, color="k", lw=0.8)
ax.set(xlabel="mejora del RMSE frente a la línea base", ylabel="remuestras", title="Distribución bootstrap de la mejora")
ax.legend()
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Los dos intervalos excluyen el cero: la mejora es real. Pero el intervalo por departamentos es más ancho y su extremo inferior queda cerca de cero. Es la respuesta honesta: la regresión mejora a la línea base, aunque la mejora podría ser bastante más pequeña de lo que sugiere la cifra puntual.

El *bootstrap* también sirve para los coeficientes. Comparemos el intervalo del efecto del ONI calculado con la fórmula de MCO (que supone errores independientes y de varianza constante) con el de un *bootstrap* por departamentos:
""")

nb.code(r"""
deps_tr = entrena["departamento"].to_numpy()
grupos_tr = [np.where(deps_tr == u)[0] for u in np.unique(deps_tr)]
j_oni = list(mco.params.index).index("oni")
coef = []
for _ in range(1000):
    i = np.concatenate([grupos_tr[k] for k in rng.integers(0, len(grupos_tr), len(grupos_tr))])
    coef.append(np.linalg.lstsq(Xm[i], yv[i], rcond=None)[0][j_oni])

robusto = smf.ols("y ~ " + " + ".join(X_COLS), data=entrena).fit(cov_type="HC3")
pd.DataFrame({"inferior": [mco.conf_int().loc["oni", 0], robusto.conf_int().loc["oni", 0], np.percentile(coef, 2.5)],
              "superior": [mco.conf_int().loc["oni", 1], robusto.conf_int().loc["oni", 1], np.percentile(coef, 97.5)]},
             index=["fórmula de MCO", "errores robustos HC3", "bootstrap por departamentos"]).round(3)
""")

nb.md(r"""
Los tres intervalos se parecen y ninguno incluye el cero. Que coincidan es una buena noticia: los rezagos absorben la mayor parte de la dependencia dentro de cada departamento, y la conclusión sobre El Niño no depende del método. Cuando no coinciden, el *bootstrap* adecuado a la estructura de los datos es el que merece más confianza.

## 10. Ejercicios
""")

nb.ejercicio(1, r"""
Use `LassoCV` con la validación temporal (`cv=temporal`) dentro del pipeline de grado 3 (`polinomio(LassoCV(cv=temporal, max_iter=20_000))`). ¿Qué $\alpha$ elige, cuántas de las 119 variables quedan activas y cuáles son las cinco de mayor coeficiente en valor absoluto? Use `m[0].get_feature_names_out(X_COLS)` para los nombres.
""")
nb.solucion(r"""
from sklearn.linear_model import LassoCV

m = polinomio(LassoCV(cv=temporal, max_iter=20_000)).fit(X_tr, y_tr)
nombres = m[0].get_feature_names_out(X_COLS)
coefs = pd.Series(m[-1].coef_, index=nombres)
print(f"α = {m[-1].alpha_:.4f} · activas: {(coefs != 0).sum()} de {len(coefs)} · RMSE 2025 = {rmse(y_te, m.predict(X_te)):.3f}")
coefs[coefs != 0].abs().sort_values(ascending=False).head(5).round(3)
""")

nb.ejercicio(2, r"""
**Máxima verosimilitud con otra distribución.** Los reportes son conteos. Ajuste un `PoissonRegressor` (de `sklearn.linear_model`) que prediga `reportes` (no su logaritmo) con las mismas variables, escaladas. Compare su error absoluto medio en **número de reportes** en 2025 con el de la regresión lineal en logaritmos, devuelta a conteos con `np.expm1`. ¿Cuál se equivoca menos?
""")
nb.solucion(r"""
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_absolute_error as mae

poisson = make_pipeline(StandardScaler(), PoissonRegressor(alpha=1e-4, max_iter=1000)).fit(X_tr, entrena["reportes"])
print(f"Poisson:                 MAE = {mae(prueba['reportes'], poisson.predict(X_te)):.2f} reportes")
print(f"Lineal en log (expm1):   MAE = {mae(prueba['reportes'], np.expm1(mco.predict(prueba))):.2f} reportes")
print(f"Total 2025 — real: {prueba['reportes'].sum():,} · Poisson: {poisson.predict(X_te).sum():,.0f} · "
      f"lineal en log: {np.expm1(mco.predict(prueba)).sum():,.0f}")
# Aquí gana la lineal en logaritmos. Poisson estima la MEDIA de los conteos y se deja arrastrar por los meses
# extremos de 2024: sobrestima el total de 2025. La lineal en log, devuelta a conteos, se parece más a una
# mediana, y el MAE premia justamente la mediana. La distribución correcta depende de la pregunta y de la métrica.
""")

nb.ejercicio(3, r"""
Repita la comparación bayesiana de la sección 4 dando a cada departamento **toda** su historia de entrenamiento (2020–2024, 60 meses) en lugar de 24 meses. ¿Cuánto mejora la regresión local? ¿Qué valor de $\tau$ funciona mejor ahora? Explique el cambio con la idea de sesgo y varianza.
""")
nb.solucion(r"""
filas = []
for dep in sorted(d["departamento"].unique()):
    otros = entrena[entrena["departamento"] != dep]
    local = entrena[entrena["departamento"] == dep]                         # 60 meses
    futuro = prueba[prueba["departamento"] == dep]
    A = matriz(otros)
    mu0 = np.linalg.lstsq(A, otros["y"], rcond=None)[0]
    sigma2 = np.mean((otros["y"] - A @ mu0) ** 2)
    XL, yL = matriz(local), local["y"].to_numpy()
    fila = {"solo los demás": rmse(futuro["y"], matriz(futuro) @ mu0),
            "solo sus 60 meses": rmse(futuro["y"], matriz(futuro) @ np.linalg.lstsq(XL, yL, rcond=None)[0])}
    for tau in [0.03, 0.1, 0.3, 1.0]:
        fila[f"bayes τ={tau}"] = rmse(futuro["y"], matriz(futuro) @ posterior(XL, yL, mu0, tau, sigma2)[0])
    filas.append(fila)
pd.DataFrame(filas).mean().round(3).rename("RMSE 2025 promedio").to_frame()
# Con 60 meses, la regresión local mejora mucho (de 1,05 a cerca de 0,66): más datos, menos varianza.
# Las previas débiles (τ = 0,3 o 1) ya casi no pierden frente a la previa. Aun así, la previa sola sigue
# siendo tan buena como la mejor posterior: los departamentos se parecen tanto que el modelo común casi no tiene sesgo.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| línea base | ningún modelo vale si no supera una regla trivial | `y_m12`, `DummyRegressor` |
| regresión lineal | coeficientes interpretables; revisar los supuestos antes de creer en los intervalos | `statsmodels.ols` |
| máxima verosimilitud | MCO = MV con errores normales; otra distribución, otro modelo | `scipy.optimize.minimize`, `PoissonRegressor` |
| enfoque bayesiano | previa × verosimilitud; encoge hacia lo que ya se sabe | fórmula conjugada, `BayesianRidge` |
| sobreajuste | el error de entrenamiento siempre baja; el de prueba no | curva de complejidad |
| sesgo y varianza | rígido = sesgo, flexible = varianza; el óptimo está en medio | simulación |
| regularización | flexibilidad con freno; Lasso además selecciona | `Ridge`, `Lasso`, `StandardScaler` |
| validación cruzada | estimar el error sin tocar la prueba, imitando el uso real | `GridSearchCV` con bloques temporales |
| *bootstrap* | incertidumbre de cualquier cifra, remuestreando la unidad independiente | remuestreo por conglomerados |

En el siguiente cuaderno, **Clasificación**, la respuesta deja de ser un número: regresión logística, k vecinos más cercanos y Bayes ingenuo, con las métricas propias de la clasificación (matriz de confusión, curvas ROC y de precisión-sensibilidad).

## Fuentes

- James, G., Witten, D., Hastie, T., Tibshirani, R. y Taylor, J. (2023). *An Introduction to Statistical Learning with Applications in Python*. Springer. Caps. 2, 3, 5 y 6. <https://www.statlearning.com/>
- Hastie, T., Tibshirani, R. y Friedman, J. (2009). *The Elements of Statistical Learning* (2.ª ed.). Springer. Caps. 3 y 7. <https://hastie.su.domains/ElemStatLearn/>
- Murphy, K. P. (2022). *Probabilistic Machine Learning: An Introduction*. MIT Press. Caps. 4 y 11 (máxima verosimilitud y regresión bayesiana). <https://probml.github.io/pml-book/book1.html>
- Efron, B. y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
- Hyndman, R. J. y Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.). OTexts. Sec. 5.10, validación cruzada de series de tiempo. <https://otexts.com/fpp3/>
- Bergmeir, C. y Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences*, 191, 192–213. <https://doi.org/10.1016/j.ins.2011.12.028>
- Roberts, D. R. *et al.* (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*, 40(8), 913–929. <https://doi.org/10.1111/ecog.02881>
- Pedregosa, F. *et al.* (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). NOAA CPC. *Oceanic Niño Index*.
""")

if __name__ == "__main__":
    guardar(nb)
