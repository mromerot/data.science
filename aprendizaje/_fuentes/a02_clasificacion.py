from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/02-clasificacion.ipynb", "Clasificación: modelos y métricas")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- ajustar e interpretar una **regresión logística** como un modelo de máxima verosimilitud;
- usar **k vecinos más cercanos** y elegir $k$ con validación cruzada temporal;
- explicar los clasificadores **bayesianos** (análisis discriminante lineal y Bayes ingenuo) a partir del teorema de Bayes;
- evaluar un clasificador con la **matriz de confusión**, la precisión, la sensibilidad, las curvas **ROC** y de **precisión-sensibilidad**, y la **calibración**;
- elegir el **umbral de decisión** según el costo de cada tipo de error;
- extender todo a **más de dos clases** y leer las métricas macro y ponderadas.
:::

En la **clasificación**, la respuesta es una categoría: sí o no, inundación o incendio. La mayoría de los clasificadores no entregan directamente una categoría, sino una **probabilidad** o un puntaje. La decisión llega después, cuando se fija un umbral. Separar esos dos pasos, *estimar* y *decidir*, es la idea más útil de este cuaderno.

**Los casos.** Trabajamos con dos preguntas sobre los reportes de emergencias de la UNGRD:

1. **Binaria:** ¿reportará este municipio al menos una emergencia el mes siguiente? Sirve para priorizar el alistamiento en 1 122 municipios.
2. **Multiclase:** dado un reporte, ¿de qué tipo es el evento: incendio forestal, movimiento en masa, inundación o vendaval?

El cuaderno 07 de [Fundamentos](../fundamentos/07-preprocesamiento-datos.ipynb) ya usó la regresión logística como herramienta para preparar datos; aquí se estudia por dentro, junto con sus alternativas y con la forma de evaluarlas.
""")

nb.md(r"""
## 1. Los datos: municipio × mes

Contamos los reportes por municipio y mes, completamos con ceros los meses sin reportes y marcamos $y = 1$ si hubo al menos uno. Las variables explicativas usan solo el pasado, como en el cuaderno 01:

| Variable | Significado |
| --- | --- |
| `y_1`, `y_12` | ¿hubo reporte el mes anterior? ¿y el mismo mes del año anterior? |
| `frec_12`, `frec_36` | fracción de meses con reporte en los últimos 12 y 36 meses |
| `mes_sen`, `mes_cos` | el mes en un círculo |
| `oni` | índice de El Niño de dos meses antes |
| `latitud`, `longitud` | cabecera municipal (DIVIPOLA) |
""")

nb.code(CARGAR_UNGRD + r"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

e = ungrd.cargar_emergencias()
e = e[e["departamento"] != "PERU"]
e["mes"] = e["fecha"].dt.to_period("M").dt.to_timestamp()
divipola = ungrd.cargar_divipola()

conteo = e.dropna(subset=["divipola"]).groupby(["divipola", "mes"]).size().rename("reportes")
rejilla = pd.MultiIndex.from_product([divipola["divipola"].unique(), pd.date_range("2019-01-01", "2025-12-01", freq="MS")],
                                     names=["divipola", "mes"])
p = conteo.reindex(rejilla, fill_value=0).reset_index()
p["y"] = (p["reportes"] > 0).astype(int)

g = p.groupby("divipola")["y"]
p["y_1"] = g.shift(1)
p["y_12"] = g.shift(12)
p["frec_12"] = g.transform(lambda s: s.shift(1).rolling(12).mean())
p["frec_36"] = g.transform(lambda s: s.shift(1).rolling(36, min_periods=12).mean())
p["mes_sen"] = np.sin(2 * np.pi * p["mes"].dt.month / 12)
p["mes_cos"] = np.cos(2 * np.pi * p["mes"].dt.month / 12)
oni = ungrd.cargar_oni().set_index("fecha")["oni"]
p["oni"] = p["mes"].map(oni.shift(2))
p = p.merge(divipola[["divipola", "municipio_dane", "latitud", "longitud"]], on="divipola")
p = p.dropna(subset=["frec_12"]).reset_index(drop=True)

X_COLS = ["y_1", "y_12", "frec_12", "frec_36", "mes_sen", "mes_cos", "oni", "latitud", "longitud"]
entrena, prueba = p[p["mes"].dt.year <= 2024], p[p["mes"].dt.year == 2025]
X_tr, y_tr, X_te, y_te = entrena[X_COLS], entrena["y"], prueba[X_COLS], prueba["y"]
print(f"{p['divipola'].nunique():,} municipios · entrenamiento 2020–2024: {len(entrena):,} filas · prueba 2025: {len(prueba):,}")
p.groupby(p["mes"].dt.year)["y"].mean().round(3).rename("proporción de municipio-mes con reporte").to_frame().T
""")

nb.md(r"""
Entre una quinta y una tercera parte de los municipio-mes tiene algún reporte; 2024, el año de los incendios, es el más alto. Las clases están algo desbalanceadas, sin llegar al extremo.

## 2. Líneas base: decidir sin modelo

Dos reglas triviales fijan el piso:

- **Siempre «no»**: acierta en todos los municipio-mes sin reporte, que son la mayoría.
- **La frecuencia reciente** (`frec_12`) como **puntaje**: los municipios que reportaron en más meses del último año, primero.

La primera regla muestra por qué la **exactitud** (proporción de aciertos) engaña con clases desbalanceadas. La segunda nos da un puntaje para comparar ordenamientos con el **AUC**, que se explica en la sección 8: por ahora basta saber que 0,5 es azar y 1 es perfecto.
""")

nb.code(r"""
from sklearn.metrics import accuracy_score, roc_auc_score

print(f"Siempre 'no':            exactitud = {accuracy_score(y_te, np.zeros_like(y_te)):.3f}  (no detecta ni un solo caso)")
print(f"Frecuencia de 12 meses:  AUC = {roc_auc_score(y_te, prueba['frec_12']):.3f}")
""")

nb.md(r"""
Un clasificador que nunca detecta nada acierta el 75 % de las veces. Cualquier cifra de exactitud hay que leerla frente a ese número.

## 3. Regresión logística

La regresión lineal del cuaderno 01 puede dar valores fuera de $[0, 1]$, que no sirven como probabilidades. La **regresión logística** modela el **logaritmo de las chances** (*log-odds*) como una combinación lineal, y lo transforma en probabilidad con la función **sigmoide**:

$$\log\frac{P(y=1 \mid x)}{1 - P(y=1 \mid x)} = \beta_0 + x^\top\beta \quad\Longleftrightarrow\quad P(y=1 \mid x) = \sigma(\beta_0 + x^\top\beta) = \frac{1}{1 + e^{-(\beta_0 + x^\top\beta)}}.$$

Los coeficientes se estiman por **máxima verosimilitud**, como en el cuaderno 01, pero ahora con una distribución de **Bernoulli**: cada fila aporta $p_i$ si $y_i = 1$ y $1 - p_i$ si $y_i = 0$. Menos el logaritmo de esa verosimilitud, promediado, es la **pérdida logarítmica** (*log loss* o entropía cruzada), la métrica que volveremos a ver en la sección 9:

$$\text{log loss} = -\frac{1}{n}\sum_i \big[\,y_i \log p_i + (1 - y_i)\log(1 - p_i)\,\big].$$
""")

nb.code(r"""
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

logistica = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_tr, y_tr)
coef = pd.Series(logistica[-1].coef_[0], index=X_COLS)
pd.DataFrame({"coeficiente (por 1 desv. est.)": coef, "razón de chances": np.exp(coef)}).round(3)
""")

nb.md(r"""
Las variables están estandarizadas, así que cada coeficiente es el cambio en el log-odds cuando la variable sube **una desviación estándar**. Su exponencial es la **razón de chances** (*odds ratio*). Por ejemplo, una desviación estándar más de `frec_36` multiplica las chances de reporte por cerca de 1,5. La historia de largo plazo pesa más que la del mes anterior, y El Niño también suma: una desviación estándar más de ONI multiplica las chances por cerca de 1,16.

Las coordenadas apenas pesan, y no porque la geografía no importe. Una regresión logística solo puede trazar una **frontera recta**: «más al norte, más riesgo» o «más al este, menos». La geografía de las emergencias no es así, y la sección 11 lo mostrará.

## 4. k vecinos más cercanos

**k vecinos más cercanos** (k-NN) no ajusta parámetros. Para clasificar un caso nuevo, busca los $k$ casos de entrenamiento más parecidos y usa la proporción de positivos entre ellos como probabilidad. Dos decisiones lo definen:

- **La distancia**: si las variables tienen escalas distintas, la de mayor rango domina. Por eso se estandariza (ejercicio 1).
- **El valor de $k$**: con $k$ pequeño, el modelo sigue el ruido de unos pocos vecinos (varianza alta); con $k$ grande, promedia demasiado (sesgo). Es la misma compensación del cuaderno 01.

Elegimos $k$ con validación cruzada temporal: entrenar hasta el año anterior y evaluar en 2022, 2023 y 2024.
""")

nb.code(r"""
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score

anios = entrena["mes"].dt.year.to_numpy()
temporal = [(np.where(anios < t)[0], np.where(anios == t)[0]) for t in [2022, 2023, 2024]]

auc_k = {}
for k in [5, 25, 100, 200, 400]:
    auc_k[k] = cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X_tr, y_tr,
                               cv=temporal, scoring="roc_auc").mean()
k_mejor = max(auc_k, key=auc_k.get)
print({k: round(v, 3) for k, v in auc_k.items()}, "→ k =", k_mejor)
vecinos = make_pipeline(StandardScaler(), KNeighborsClassifier(k_mejor)).fit(X_tr, y_tr)
""")

nb.md(r"""
Con 5 vecinos el AUC es bajo; sube rápido hasta unos 100 vecinos y después casi no cambia. Con tantos datos (67 000 filas), un $k$ grande no alcanza a volverse rígido. El mejor valor quedó en el borde de la rejilla, pero la curva ya está plana: probar valores mayores no cambiaría la conclusión.

## 5. Clasificadores bayesianos

El **teorema de Bayes** da la probabilidad de cada clase a partir de cómo se distribuyen las variables *dentro* de ella:

$$P(y = c \mid x) = \frac{p(x \mid y = c)\,P(y = c)}{\sum_{c'} p(x \mid y = c')\,P(y = c')}.$$

$P(y = c)$ es la **previa**: la proporción de cada clase. $p(x \mid y = c)$ describe cómo son los casos de la clase $c$. Estos modelos se llaman **generativos** porque aprenden cómo se *generan* las variables en cada clase; la regresión logística, en cambio, modela directamente $P(y \mid x)$ y se llama **discriminativa**. Lo difícil es estimar $p(x \mid y)$ con muchas variables. Dos simplificaciones clásicas:

- **Análisis discriminante lineal** (LDA): supone que en cada clase las variables son normales multivariadas, con la **misma** matriz de covarianza. La frontera resultante es lineal, como la de la logística.
- **Bayes ingenuo** (*naive Bayes*): supone que, dentro de cada clase, las variables son **independientes**. Así, $p(x \mid y)$ es el producto de las densidades de cada variable, fácil de estimar aunque haya miles de variables.

¿Es creíble la independencia aquí? No: `frec_12` y `frec_36` miden casi lo mismo.
""")

nb.code(r"""
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB

lda = LinearDiscriminantAnalysis().fit(X_tr, y_tr)
ingenuo = GaussianNB().fit(X_tr, y_tr)
print(f"Correlación entre frec_12 y frec_36: {X_tr['frec_12'].corr(X_tr['frec_36']):.2f}")
""")

nb.md(r"""
Con una correlación de 0,86, Bayes ingenuo cuenta casi dos veces la misma evidencia, como un testigo que declara dos veces. Esperamos que sus probabilidades sean **demasiado extremas**. Veamos si eso afecta su desempeño.

## 6. Comparación de los modelos

Calculamos las probabilidades de 2025 con cada modelo y varias métricas a la vez. Las de **ordenamiento** (AUC, precisión promedio) miden si los casos positivos quedan arriba en la lista. Las de **probabilidad** (log loss, Brier) miden si las probabilidades son correctas. Las de **decisión** (exactitud, F1) dependen de un umbral, aquí 0,5.
""")

nb.code(r"""
from sklearn.metrics import average_precision_score, log_loss, brier_score_loss, f1_score

prob = {"frecuencia 12 meses (base)": prueba["frec_12"].to_numpy(),
        "regresión logística": logistica.predict_proba(X_te)[:, 1],
        f"k-NN (k = {k_mejor})": vecinos.predict_proba(X_te)[:, 1],
        "LDA": lda.predict_proba(X_te)[:, 1],
        "Bayes ingenuo": ingenuo.predict_proba(X_te)[:, 1]}

def metricas(y, q, umbral=0.5):
    q_lim = np.clip(q, 1e-6, 1 - 1e-6)
    return {"AUC": roc_auc_score(y, q), "precisión promedio": average_precision_score(y, q),
            "log loss": log_loss(y, q_lim), "Brier": brier_score_loss(y, q),
            "exactitud": accuracy_score(y, q >= umbral), "F1": f1_score(y, q >= umbral)}

tabla = pd.DataFrame({nombre: metricas(y_te, q) for nombre, q in prob.items()}).T
tabla.round(3)
""")

nb.md(r"""
Tres lecturas:

1. **Los cuatro modelos ordenan casi igual** (AUC cercano a 0,74) y todos superan a la base, aunque por poco. Cuando métodos tan distintos llegan al mismo techo, el límite está en la información de las variables, no en el algoritmo. Para mejorar habría que agregar datos (lluvia observada, pronósticos, exposición), no cambiar de modelo.
2. **Bayes ingenuo ordena bien pero da probabilidades malas**: su log loss y su Brier son los peores. Es el efecto de contar dos veces la misma evidencia.
3. **Las métricas con umbral cuentan otra historia**: Bayes ingenuo tiene el mejor F1 precisamente porque exagera las probabilidades y cruza más veces el 0,5. El F1 a 0,5 no dice cuál modelo es mejor; dice cuál está mejor ajustado a ese umbral.

Las secciones siguientes desarman cada métrica.

## 7. La matriz de confusión

Con un umbral, cada predicción cae en una de cuatro casillas:

| | predicho: no | predicho: sí |
| --- | --- | --- |
| **real: no** | verdadero negativo (VN) | falso positivo (FP), «falsa alarma» |
| **real: sí** | falso negativo (FN), «caso perdido» | verdadero positivo (VP) |

De ella salen las métricas de decisión:

- **Sensibilidad** (*recall*) $= \frac{VP}{VP + FN}$: de los municipios que sí reportaron, ¿cuántos se anticiparon?
- **Precisión** $= \frac{VP}{VP + FP}$: de las alertas emitidas, ¿cuántas acertaron?
- **Especificidad** $= \frac{VN}{VN + FP}$: de los que no reportaron, ¿cuántos quedaron sin alerta?
- **F1**: la media armónica de precisión y sensibilidad, que solo es alta si ambas lo son.
""")

nb.code(r"""
from sklearn.metrics import confusion_matrix, classification_report

q = prob["regresión logística"]
for umbral in [0.5, 0.25]:
    vn, fp, fn, vp = confusion_matrix(y_te, q >= umbral).ravel()
    print(f"Umbral {umbral}:  VP={vp:,}  FN={fn:,}  FP={fp:,}  VN={vn:,}  ·  sensibilidad={vp/(vp+fn):.2f}  "
          f"precisión={vp/(vp+fp):.2f}  especificidad={vn/(vn+fp):.2f}")
print()
print(classification_report(y_te, q >= 0.25, target_names=["sin reporte", "con reporte"], digits=3))
""")

nb.md(r"""
Con el umbral de 0,5, el modelo es prudente: casi no da falsas alarmas, pero anticipa una fracción pequeña de los municipios que sí reportaron. Bajando el umbral a 0,25 detecta muchos más, a cambio de más falsas alarmas. **Ningún umbral es correcto en abstracto**: depende de cuánto cuesta cada error (sección 10).

## 8. Curvas ROC y de precisión-sensibilidad

En lugar de fijar un umbral, una curva los recorre todos:

- La **curva ROC** grafica la sensibilidad contra la tasa de falsos positivos ($1 -$ especificidad). El **AUC** (área bajo la curva) tiene una lectura simple: es la probabilidad de que un municipio-mes con reporte, elegido al azar, reciba un puntaje mayor que uno sin reporte. El azar da 0,5.
- La **curva de precisión-sensibilidad** (PR) muestra cuánta precisión se sacrifica para ganar sensibilidad. Su línea de azar es la **prevalencia** (aquí 0,25), no 0,5. Con clases muy desbalanceadas, es más informativa que la ROC, porque la gran cantidad de negativos hace que la ROC se vea mejor de lo que es.
""")

nb.code(r"""
from sklearn.metrics import RocCurveDisplay, PrecisionRecallDisplay

fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
for nombre, q in prob.items():
    RocCurveDisplay.from_predictions(y_te, q, name=nombre, ax=ax[0], plot_chance_level=(nombre == "Bayes ingenuo"),
                                     chance_level_kw={"label": "azar (AUC = 0,5)"})
    PrecisionRecallDisplay.from_predictions(y_te, q, name=nombre, ax=ax[1], plot_chance_level=(nombre == "Bayes ingenuo"),
                                           chance_level_kw={"label": "azar (prevalencia)"})
ax[0].set(xlabel="tasa de falsos positivos", ylabel="sensibilidad", title="Curva ROC (2025)")
ax[1].set(xlabel="sensibilidad", ylabel="precisión", title="Curva de precisión-sensibilidad (2025)")
for a in ax:
    a.legend(fontsize=7, loc="lower right" if a is ax[0] else "upper right")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Las curvas de los cuatro modelos casi se superponen, como anticipaba el AUC. La base (la frecuencia de 12 meses) queda por debajo y toma solo unos pocos valores, por eso su curva tiene escalones.

## 9. Calibración: ¿las probabilidades significan lo que dicen?

Un modelo está **calibrado** si, de todos los casos a los que asigna una probabilidad de 30 %, cerca del 30 % resulta positivo. El **diagrama de confiabilidad** agrupa las predicciones por probabilidad y compara la probabilidad media predicha con la frecuencia observada. Un modelo calibrado queda sobre la diagonal.

La calibración importa cuando la probabilidad se usa como tal: para estimar cuántos municipios necesitarán apoyo, para combinarla con costos o para comunicar riesgo. El AUC no la mide: un modelo puede ordenar perfecto y estar mal calibrado.
""")

nb.code(r"""
from sklearn.calibration import calibration_curve

fig, ax = plt.subplots(figsize=(5.5, 5))
ax.plot([0, 1], [0, 1], "k:", label="calibración perfecta")
for nombre in ["regresión logística", f"k-NN (k = {k_mejor})", "Bayes ingenuo"]:
    obs, pred = calibration_curve(y_te, prob[nombre], n_bins=10, strategy="quantile")
    ax.plot(pred, obs, "o-", label=nombre)
ax.set(xlabel="probabilidad predicha (promedio por grupo)", ylabel="frecuencia observada",
       title="Diagrama de confiabilidad (2025)")
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
print(f"Prevalencia real en 2025: {y_te.mean():.3f}")
print({n: round(float(q.mean()), 3) for n, q in prob.items() if n != "frecuencia 12 meses (base)"})
""")

nb.md(r"""
La logística y k-NN siguen la diagonal de cerca. Bayes ingenuo se aleja en los dos extremos: cuando anuncia probabilidades cercanas a 1, la frecuencia observada no llega al 65 %, y cuando anuncia probabilidades cercanas a 0, ocurren reportes en más del 10 % de los casos. Las probabilidades exageradas son la huella de la independencia que no se cumple. Se pueden **recalibrar** con un modelo adicional, ajustado en datos de validación (ejercicio 2).

## 10. Elegir el umbral según los costos

Suponga que dejar de alistar un municipio que sí tendrá una emergencia (falso negativo) cuesta $C_{FN}$, y alistar uno que no la tendrá (falso positivo) cuesta $C_{FP}$. Si las probabilidades están bien calibradas, conviene alertar cuando el costo esperado de no hacerlo supera al de hacerlo:

$$p \cdot C_{FN} > (1 - p)\cdot C_{FP} \quad\Longleftrightarrow\quad p > \frac{C_{FP}}{C_{FP} + C_{FN}}.$$

Si perder un caso cuesta tres veces más que una falsa alarma, el umbral teórico es $1/4 = 0{,}25$, no 0,5.

Hay que comprobarlo con datos. El umbral se elige en **validación** (entrenar hasta 2023 y evaluar en 2024), nunca en la prueba:
""")

nb.code(r"""
val = entrena[entrena["mes"].dt.year == 2024]
previo = entrena[entrena["mes"].dt.year < 2024]
q_val = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(previo[X_COLS], previo["y"]).predict_proba(val[X_COLS])[:, 1]
umbrales = np.round(np.arange(0.05, 0.91, 0.01), 2)

filas = []
for c_fn in [1, 3, 5]:
    costo = [c_fn * ((q_val < u) & (val["y"] == 1)).sum() + ((q_val >= u) & (val["y"] == 0)).sum() for u in umbrales]
    u = umbrales[int(np.argmin(costo))]
    vn, fp, fn, vp = confusion_matrix(y_te, prob["regresión logística"] >= u).ravel()
    filas.append({"C_FN / C_FP": c_fn, "umbral teórico": round(1 / (1 + c_fn), 2), "umbral elegido en 2024": u,
                  "sensibilidad 2025": vp / (vp + fn), "precisión 2025": vp / (vp + fp)})
print(f"Prevalencia: entrenamiento hasta 2023 = {previo['y'].mean():.3f} · validación 2024 = {val['y'].mean():.3f}")
pd.DataFrame(filas).set_index("C_FN / C_FP").round(2)
""")

nb.md(r"""
Los umbrales elegidos con datos quedan **por debajo** de los teóricos. La razón está en la prevalencia: el modelo aprendió con años en que cerca del 20 % de los municipio-mes tenía reporte, y en 2024 fue el 30 %. Sus probabilidades se quedaron cortas, y el umbral bajó para compensar. La fórmula teórica supone probabilidades calibradas *para el periodo en que se aplica*; cuando la realidad cambia, hay que volver a validar.

## 11. Más de dos clases: el tipo de evento

Ahora la pregunta es, para cada reporte, de qué tipo de evento se trata. Nos quedamos con los cuatro más frecuentes y usamos solo **cuándo** (mes y ONI) y **dónde** (coordenadas) ocurrió.

Con $K$ clases, la regresión logística se vuelve **multinomial**: una combinación lineal por clase y la función *softmax*, $P(y = c \mid x) = e^{z_c} / \sum_{c'} e^{z_{c'}}$, que generaliza la sigmoide. k-NN no cambia: vota entre las $K$ clases de los vecinos.
""")

nb.code(r"""
from sklearn.preprocessing import PolynomialFeatures

TIPOS = ["INCENDIO FORESTAL", "MOVIMIENTO EN MASA", "INUNDACION", "VENDAVAL"]
r = e[e["evento"].isin(TIPOS)].merge(divipola[["divipola", "latitud", "longitud"]], on="divipola")
r["mes_sen"] = np.sin(2 * np.pi * r["fecha"].dt.month / 12)
r["mes_cos"] = np.cos(2 * np.pi * r["fecha"].dt.month / 12)
r["oni"] = r["mes"].map(oni)
M_COLS = ["mes_sen", "mes_cos", "oni", "latitud", "longitud"]
r = r.dropna(subset=M_COLS)
r_tr, r_te = r[r["fecha"].dt.year <= 2024], r[r["fecha"].dt.year == 2025]
print(f"Reportes: {len(r_tr):,} de entrenamiento, {len(r_te):,} de prueba (2025)")
print(r_te["evento"].value_counts(normalize=True).round(3).to_dict())

multi = {"logística lineal": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
         "logística con polinomio de grado 3": make_pipeline(StandardScaler(), PolynomialFeatures(3),
                                                            LogisticRegression(max_iter=5000)),
         "k-NN (k = 30)": make_pipeline(StandardScaler(), KNeighborsClassifier(30))}
from sklearn.metrics import balanced_accuracy_score
filas = []
for nombre, m in multi.items():
    pred = m.fit(r_tr[M_COLS], r_tr["evento"]).predict(r_te[M_COLS])
    filas.append({"modelo": nombre, "exactitud": accuracy_score(r_te["evento"], pred),
                  "exactitud balanceada": balanced_accuracy_score(r_te["evento"], pred),
                  "F1 macro": f1_score(r_te["evento"], pred, average="macro"),
                  "F1 ponderado": f1_score(r_te["evento"], pred, average="weighted")})
pd.DataFrame(filas).set_index("modelo").round(3)
""")

nb.md(r"""
Aquí sí hay diferencias grandes. La logística lineal **apenas supera a decir siempre «incendio forestal»**, que acertaría el 54 % en 2025, y su exactitud balanceada (0,30) es casi la de esa regla, que con cuatro clases da 0,25. k-NN y la logística con polinomio llegan a una exactitud de entre 0,67 y 0,69 y a una exactitud balanceada cercana a 0,50. ¿Por qué?

Porque el tipo de evento depende de **combinaciones** de lugar y época: los incendios forestales se concentran en la temporada seca y en ciertas regiones, los movimientos en masa en las laderas andinas durante las lluvias. Una frontera lineal en latitud y longitud no puede dibujar esas regiones. Hay dos salidas: un método **local** (k-NN), que decide por los vecinos, o **más variables** (el polinomio), que le permiten a la frontera curvarse. El mapa lo muestra:
""")

nb.code(r"""
lat, lon = np.meshgrid(np.linspace(-4.3, 12.5, 170), np.linspace(-79.1, -66.8, 125), indexing="ij")
malla = pd.DataFrame({"latitud": lat.ravel(), "longitud": lon.ravel(), "oni": 0.0})
cab = divipola[["latitud", "longitud"]].dropna().to_numpy()
from scipy.spatial import cKDTree
cerca = cKDTree(cab).query(malla[["latitud", "longitud"]].to_numpy())[0] < 0.35     # solo cerca de alguna cabecera

colores = {"INCENDIO FORESTAL": "#d95f02", "MOVIMIENTO EN MASA": "#7570b3", "INUNDACION": "#1b9e77", "VENDAVAL": "#e7298a"}
fig, ax = plt.subplots(2, 2, figsize=(10, 10.5))
for j, (mes, nombre_mes) in enumerate([(2, "febrero"), (10, "octubre")]):
    malla["mes_sen"], malla["mes_cos"] = np.sin(2 * np.pi * mes / 12), np.cos(2 * np.pi * mes / 12)
    for i, nombre in enumerate(["logística lineal", "k-NN (k = 30)"]):
        clase = multi[nombre].predict(malla[M_COLS])
        a = ax[i, j]
        for tipo, color in colores.items():
            sel = cerca & (clase == tipo)
            a.scatter(malla.loc[sel, "longitud"], malla.loc[sel, "latitud"], s=4, c=color, marker="s", label=tipo.capitalize())
        a.set(title=f"{nombre}, {nombre_mes}", aspect="equal", xticks=[], yticks=[])
ax[0, 0].legend(fontsize=8, markerscale=3, loc="lower left")
fig.suptitle("Tipo de evento más probable según el modelo (ONI = 0)")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
La logística lineal predice incendio forestal en todo el país, en febrero y en octubre: con fronteras rectas, ninguna otra clase alcanza a ser la más probable en ninguna región. k-NN dibuja regiones con la forma de la geografía y cambia con la temporada. En febrero, en plena temporada seca, el incendio forestal domina casi todo el país; en octubre, con las lluvias, las inundaciones ocupan buena parte del Caribe, los movimientos en masa aparecen en la zona andina y surgen manchas de vendaval.

**La matriz de confusión multiclase** muestra dónde se confunde el mejor modelo. Normalizada por filas, cada fila suma 1 y la diagonal es la sensibilidad de cada clase:
""")

nb.code(r"""
from sklearn.metrics import ConfusionMatrixDisplay

pred = multi["k-NN (k = 30)"].predict(r_te[M_COLS])
fig, ax = plt.subplots(figsize=(6.5, 5.5))
ConfusionMatrixDisplay.from_predictions(r_te["evento"], pred, labels=TIPOS, normalize="true", values_format=".2f",
                                        display_labels=[t.capitalize() for t in TIPOS], ax=ax, colorbar=False, cmap="Blues")
ax.set(xlabel="predicho", ylabel="real", title="k-NN, prueba 2025 (proporción por fila)")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
fig.tight_layout()
plt.show()
print(classification_report(r_te["evento"], pred, digits=3))
""")

nb.md(r"""
Las clases grandes (incendio forestal, movimiento en masa) se reconocen mejor que las pequeñas. Las inundaciones y, sobre todo, los vendavales se confunden con movimientos en masa: ocurren en la misma temporada de lluvias y en las mismas regiones, y con solo el lugar y la fecha el modelo no puede distinguirlos. De ahí la diferencia entre los dos promedios del informe:

- **macro**: el promedio simple de las clases; cada clase pesa igual, así que las pequeñas mal clasificadas lo bajan;
- **ponderado**: el promedio según el número de casos de cada clase; lo dominan las clases grandes.

Cuando importan las clases raras, se informa el macro.

## 12. Ejercicios
""")

nb.ejercicio(1, r"""
Entrene el k-NN binario de la sección 4 **sin** `StandardScaler`, con el mismo $k$. Compare su AUC en 2025 con la versión escalada. ¿Qué variables dominan la distancia sin escalar y qué tipo de «vecino» encuentra entonces el modelo?
""")
nb.solucion(r"""
sin_escalar = KNeighborsClassifier(k_mejor).fit(X_tr, y_tr)
print(f"AUC escalado: {roc_auc_score(y_te, prob[f'k-NN (k = {k_mejor})']):.3f} · "
      f"sin escalar: {roc_auc_score(y_te, sin_escalar.predict_proba(X_te)[:, 1]):.3f}")
print(X_tr.std().round(2).sort_values(ascending=False).to_dict())
# Latitud y longitud tienen desviaciones de varios grados; las frecuencias y los indicadores, de menos de 0,5.
# Sin escalar, los vecinos son casi solo los municipios geográficamente cercanos: se pierde la historia de cada uno.
""")

nb.ejercicio(2, r"""
Recalibre Bayes ingenuo con `CalibratedClassifierCV(GaussianNB(), cv=temporal, method="isotonic")`. Compare el log loss y el AUC en 2025 antes y después. ¿Por qué cambia una métrica y la otra casi no?
""")
nb.solucion(r"""
from sklearn.calibration import CalibratedClassifierCV

calibrado = CalibratedClassifierCV(GaussianNB(), cv=temporal, method="isotonic").fit(X_tr, y_tr)
q_cal = calibrado.predict_proba(X_te)[:, 1]
print(f"Log loss: {log_loss(y_te, np.clip(prob['Bayes ingenuo'], 1e-6, 1 - 1e-6)):.3f} → {log_loss(y_te, q_cal):.3f}")
print(f"AUC:      {roc_auc_score(y_te, prob['Bayes ingenuo']):.3f} → {roc_auc_score(y_te, q_cal):.3f}")
# La recalibración es una función creciente de la probabilidad: cambia los valores, no el orden.
# Por eso mejora el log loss (probabilidades) y deja el AUC (ordenamiento) casi igual.
""")

nb.ejercicio(3, r"""
¿Es real la ventaja de la regresión logística sobre la línea base? Calcule un intervalo de confianza del 95 % para la diferencia de AUC en 2025 con un *bootstrap* que remuestree **municipios completos** (cuaderno 01, sección 9). Use 300 remuestras.
""")
nb.solucion(r"""
rng = np.random.default_rng(0)
munis = prueba["divipola"].to_numpy()
grupos = [np.where(munis == u)[0] for u in np.unique(munis)]
yv, q_log, q_base = y_te.to_numpy(), prob["regresión logística"], prob["frecuencia 12 meses (base)"]
dif = []
for _ in range(300):
    i = np.concatenate([grupos[k] for k in rng.integers(0, len(grupos), len(grupos))])
    dif.append(roc_auc_score(yv[i], q_log[i]) - roc_auc_score(yv[i], q_base[i]))
print(f"Diferencia observada: {roc_auc_score(yv, q_log) - roc_auc_score(yv, q_base):.3f} · "
      f"IC 95 %: [{np.percentile(dif, 2.5):.3f}, {np.percentile(dif, 97.5):.3f}]")
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| estimar y decidir | el modelo da probabilidades; el umbral convierte en decisión | `predict_proba` y un umbral |
| regresión logística | log-odds lineal, ajustada por máxima verosimilitud de Bernoulli | `LogisticRegression` |
| k-NN | decide por los vecinos; escalar y elegir $k$ con validación | `KNeighborsClassifier` |
| bayesianos | teorema de Bayes con supuestos sobre $p(x \mid y)$; Bayes ingenuo exagera si hay variables redundantes | `LinearDiscriminantAnalysis`, `GaussianNB` |
| matriz de confusión | VP, FP, FN, VN; de ahí precisión, sensibilidad, especificidad y F1 | `confusion_matrix` |
| ROC y PR | todos los umbrales a la vez; la PR es más honesta con clases raras | `RocCurveDisplay`, `PrecisionRecallDisplay` |
| calibración | que el 30 % signifique 30 %; el AUC no la mide | `calibration_curve`, `CalibratedClassifierCV` |
| umbral por costos | $p > C_{FP}/(C_{FP}+C_{FN})$, validado fuera de la prueba | búsqueda en validación |
| multiclase | softmax o votación; informar macro si importan las clases raras | `classification_report` |

En el siguiente cuaderno, **Árboles y ensambles**, se construyen modelos que trazan fronteras no lineales por sí mismos: árboles de decisión, *bagging* y bosques aleatorios.

## Fuentes

- James, G., Witten, D., Hastie, T., Tibshirani, R. y Taylor, J. (2023). *An Introduction to Statistical Learning with Applications in Python*. Springer. Cap. 4 (clasificación). <https://www.statlearning.com/>
- Hastie, T., Tibshirani, R. y Friedman, J. (2009). *The Elements of Statistical Learning* (2.ª ed.). Springer. Caps. 4 y 13. <https://hastie.su.domains/ElemStatLearn/>
- Murphy, K. P. (2022). *Probabilistic Machine Learning: An Introduction*. MIT Press. Caps. 9 y 10 (modelos generativos y regresión logística). <https://probml.github.io/pml-book/book1.html>
- Fawcett, T. (2006). An introduction to ROC analysis. *Pattern Recognition Letters*, 27(8), 861–874. <https://doi.org/10.1016/j.patrec.2005.10.010>
- Saito, T. y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE*, 10(3), e0118432. <https://doi.org/10.1371/journal.pone.0118432>
- Niculescu-Mizil, A. y Caruana, R. (2005). Predicting good probabilities with supervised learning. *Proceedings of the 22nd International Conference on Machine Learning*, 625–632. <https://doi.org/10.1145/1102351.1102430>
- Elkan, C. (2001). The foundations of cost-sensitive learning. *Proceedings of IJCAI 2001*, 973–978.
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`). NOAA CPC. *Oceanic Niño Index*.
""")

if __name__ == "__main__":
    guardar(nb)
