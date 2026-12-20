from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/03-arboles-ensambles.ipynb", "Árboles de decisión y ensambles")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar cómo un árbol de decisión elige cada pregunta con la **entropía**, el **índice de Gini** y la **ganancia de información**;
- controlar la complejidad de un árbol con la **profundidad** y la **poda por costo-complejidad**;
- explicar por qué promediar árboles reduce la varianza: ***bagging***, *bootstrap* y error **fuera de la bolsa**;
- ajustar **bosques aleatorios** y entender el papel del **muestreo de variables**;
- distinguir la importancia de variables por **impureza** de la importancia por **permutación**, y saber cuándo desconfiar de la primera;
- situar el ***boosting*** frente al *bagging*.
:::

Un **árbol de decisión** clasifica con una secuencia de preguntas de sí o no: «¿la latitud es mayor que 8?», «¿el mes es posterior a marzo?». Tiene virtudes claras: no necesita escalar las variables, captura interacciones sin que haya que escribirlas y se puede leer. Su defecto es igual de claro: es **inestable**. Cambie unas pocas filas y el árbol puede cambiar por completo. Los **ensambles** corrigen ese defecto combinando cientos de árboles.

**El caso.** Retomamos el problema multiclase del cuaderno [02](02-clasificacion.ipynb): dado un reporte de emergencia, predecir si es un incendio forestal, un movimiento en masa, una inundación o un vendaval, a partir de **cuándo** y **dónde** ocurrió. Allí la regresión logística lineal fracasó porque la respuesta depende de combinaciones de lugar y época; k-NN llegó a una exactitud de 0,673 y la logística con polinomio a 0,689. Los árboles están hechos para este tipo de problema.
""")

nb.md(r"""
## 1. Los datos

Como los árboles no necesitan la codificación cíclica, usamos el mes como número (1 a 12): un árbol puede preguntar «¿mes ≤ 3?» y separar la temporada seca de comienzo de año. Las variables son `mes_num`, `oni` (el índice de El Niño del mismo mes), `latitud` y `longitud`.
""")

nb.code(CARGAR_UNGRD + r"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score

e = ungrd.cargar_emergencias()
e = e[e["departamento"] != "PERU"]
divipola = ungrd.cargar_divipola()
oni = ungrd.cargar_oni().set_index("fecha")["oni"]

TIPOS = ["INCENDIO FORESTAL", "MOVIMIENTO EN MASA", "INUNDACION", "VENDAVAL"]
r = e[e["evento"].isin(TIPOS)].merge(divipola[["divipola", "latitud", "longitud"]], on="divipola")
r["mes_num"] = r["fecha"].dt.month
r["oni"] = r["fecha"].dt.to_period("M").dt.to_timestamp().map(oni)
X_COLS = ["mes_num", "oni", "latitud", "longitud"]
r = r.dropna(subset=X_COLS).reset_index(drop=True)

entrena, prueba = r[r["fecha"].dt.year <= 2024], r[r["fecha"].dt.year == 2025]
X_tr, y_tr, X_te, y_te = entrena[X_COLS], entrena["evento"], prueba[X_COLS], prueba["evento"]
print(f"Entrenamiento 2019–2024: {len(entrena):,} reportes · prueba 2025: {len(prueba):,}")
print(f"Regla «siempre incendio forestal» en 2025: exactitud = {(y_te == 'INCENDIO FORESTAL').mean():.3f}")

def evaluar(modelo, X_tr=X_tr, X_te=X_te):
    pred_tr, pred_te = modelo.predict(X_tr), modelo.predict(X_te)
    return {"exactitud entrenamiento": accuracy_score(y_tr, pred_tr), "exactitud 2025": accuracy_score(y_te, pred_te),
            "exactitud balanceada 2025": balanced_accuracy_score(y_te, pred_te),
            "F1 macro 2025": f1_score(y_te, pred_te, average="macro")}
""")

nb.md(r"""
## 2. Cómo elige un árbol la pregunta

En cada nodo, el árbol prueba todas las preguntas posibles (cada variable con cada umbral) y elige la que deja los grupos resultantes más **puros**, es decir, más dominados por una sola clase. Hay dos medidas comunes de impureza para un grupo con proporciones $p_1, \dots, p_K$:

- **Entropía**: $H = -\sum_k p_k \log_2 p_k$. Vale 0 si el grupo es de una sola clase y es máxima si todas las clases tienen la misma proporción.
- **Índice de Gini**: $G = 1 - \sum_k p_k^2$. Es la probabilidad de equivocarse si se etiqueta un caso al azar según las proporciones del grupo.

La **ganancia de información** de una pregunta es cuánto baja la entropía: la del grupo padre menos el promedio de la de los hijos, ponderado por su tamaño,

$$\text{GI} = H(\text{padre}) - \frac{n_{\text{izq}}}{n} H(\text{izq}) - \frac{n_{\text{der}}}{n} H(\text{der}).$$

Hagamos la cuenta a mano con una versión binaria del problema (¿incendio forestal o no?) y la pregunta «¿el reporte es de diciembre a marzo?», la temporada seca principal en buena parte del país:
""")

nb.code(r"""
def entropia(y):
    p = pd.Series(y).value_counts(normalize=True).to_numpy()
    return -(p * np.log2(p)).sum()

def gini(y):
    p = pd.Series(y).value_counts(normalize=True).to_numpy()
    return 1 - (p**2).sum()

def ganancia(y, pregunta):
    izq, der = y[pregunta], y[~pregunta]
    return entropia(y) - len(izq) / len(y) * entropia(izq) - len(der) / len(y) * entropia(der)

incendio = (y_tr == "INCENDIO FORESTAL").to_numpy()
seca = entrena["mes_num"].isin([12, 1, 2, 3]).to_numpy()
print(f"Padre:          {incendio.mean():.1%} incendios · entropía = {entropia(incendio):.3f} · Gini = {gini(incendio):.3f}")
print(f"Dic–mar:        {incendio[seca].mean():.1%} incendios · entropía = {entropia(incendio[seca]):.3f}")
print(f"Resto del año:  {incendio[~seca].mean():.1%} incendios · entropía = {entropia(incendio[~seca]):.3f}")
print(f"Ganancia de información = {ganancia(incendio, seca):.3f} bits")
""")

nb.md(r"""
La pregunta separa bien: en temporada seca, la gran mayoría de los reportes son incendios. Pero el árbol no se limita a las preguntas que se nos ocurren. Recorre **todos** los umbrales de **todas** las variables y se queda con la mayor ganancia:
""")

nb.code(r"""
mejores = []
for var in X_COLS:
    valores = np.unique(entrena[var])
    cortes = (valores[:-1] + valores[1:]) / 2                                   # puntos medios entre valores observados
    if len(cortes) > 300:
        cortes = np.quantile(entrena[var], np.linspace(0.01, 0.99, 300))
    gi = [ganancia(incendio, (entrena[var] <= c).to_numpy()) for c in cortes]
    mejores.append({"variable": var, "mejor umbral": cortes[int(np.argmax(gi))], "ganancia": max(gi)})
pd.DataFrame(mejores).set_index("variable").sort_values("ganancia", ascending=False).round(3)
""")

nb.md(r"""
Para la versión binaria, la mejor primera pregunta es sobre el mes. El algoritmo repite la búsqueda dentro de cada hijo, y así sucesivamente: es **voraz** (*greedy*), porque elige la mejor pregunta en cada paso sin mirar adelante. Para el problema completo, de cuatro clases, este es un árbol de profundidad 2:
""")

nb.code(r"""
from sklearn.tree import DecisionTreeClassifier, plot_tree

arbol2 = DecisionTreeClassifier(max_depth=2, criterion="entropy", random_state=0).fit(X_tr, y_tr)
fig, ax = plt.subplots(figsize=(13, 5))
plot_tree(arbol2, feature_names=X_COLS, class_names=[t.capitalize() for t in arbol2.classes_], filled=True,
          impurity=True, proportion=True, precision=2, fontsize=8, ax=ax)
plt.show()
""")

nb.md(r"""
Cada caja muestra la pregunta, la entropía, la fracción de reportes que llegan ahí y las proporciones de cada clase, en orden alfabético. La primera pregunta separa enero–marzo del resto del año. Observe las del **segundo** nivel: no son sobre el lugar, sino sobre el **ONI**. Volveremos a esto en las secciones 3 y 7.

## 3. Profundidad y sobreajuste

Si se le deja crecer sin límite, un árbol sigue dividiendo hasta que cada hoja es pura o tiene un solo caso. En entrenamiento será casi perfecto; en datos nuevos, no.
""")

nb.code(r"""
filas = []
for prof in [1, 2, 3, 5, 8, 12, 20, None]:
    filas.append({"profundidad": prof if prof else "sin límite",
                  **evaluar(DecisionTreeClassifier(max_depth=prof, random_state=0).fit(X_tr, y_tr))})
profundidad = pd.DataFrame(filas).set_index("profundidad")

fig, ax = plt.subplots(figsize=(6.5, 3.8))
eje = [str(i) for i in profundidad.index]
ax.plot(eje, profundidad["exactitud entrenamiento"], "o-", label="entrenamiento")
ax.plot(eje, profundidad["exactitud 2025"], "s-", label="prueba 2025")
ax.axhline((y_te == "INCENDIO FORESTAL").mean(), color="gray", ls=":", label="siempre «incendio» (2025)")
ax.set(xlabel="profundidad máxima", ylabel="exactitud", title="Profundidad del árbol y error")
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
profundidad.round(3)
""")

nb.md(r"""
El patrón del sobreajuste aparece otra vez: la exactitud de entrenamiento sube hasta casi 0,95 y la de prueba alcanza su máximo alrededor de la profundidad 8 y luego baja.

Pero hay algo raro en el extremo izquierdo: los árboles poco profundos aciertan en 2025 **menos que la regla «siempre incendio»**. El árbol de profundidad 1 lo explica:
""")

nb.code(r"""
from sklearn.tree import export_text

print(export_text(DecisionTreeClassifier(max_depth=1, random_state=0).fit(X_tr, y_tr), feature_names=X_COLS))
print("ONI promedio por año:", entrena.groupby(entrena["fecha"].dt.year)["oni"].mean().round(2).to_dict(),
      f"· 2025: {prueba['oni'].mean():.2f}")
""")

nb.md(r"""
Con el criterio de Gini (el predeterminado), la pregunta más rentable en el entrenamiento fue «¿ONI ≤ −0,34?», es decir, «¿hay condiciones de La Niña?». Con La Niña, el árbol predice movimiento en masa, y en el resto, incendio forestal. Es una regla con sentido físico, pero en 2025 el ONI estuvo casi todo el año un poco por debajo de cero, y el árbol mandó a «movimiento en masa» muchos reportes que eran incendios. Dejemos anotada la sospecha.

## 4. Poda por costo-complejidad

Limitar la profundidad es una forma tosca de frenar un árbol: corta todas las ramas al mismo nivel. La **poda por costo-complejidad** primero deja crecer el árbol completo y luego elimina las ramas que menos aportan. Para cada valor de $\alpha \geq 0$ busca el subárbol $T$ que minimiza

$$R_\alpha(T) = R(T) + \alpha\,|T|,$$

donde $R(T)$ es la impureza total de las hojas y $|T|$ el número de hojas. Es la misma lógica de la regularización del cuaderno 01: un precio por cada hoja. $\alpha = 0$ conserva el árbol entero; un $\alpha$ grande lo reduce a la raíz. Elegimos $\alpha$ con validación cruzada temporal:
""")

nb.code(r"""
from sklearn.model_selection import cross_val_score

anios = entrena["fecha"].dt.year.to_numpy()
temporal = [(np.where(anios < t)[0], np.where(anios == t)[0]) for t in [2022, 2023, 2024]]

filas = []
for alfa in [0, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3]:
    a = DecisionTreeClassifier(ccp_alpha=alfa, random_state=0)
    cv = cross_val_score(a, X_tr, y_tr, cv=temporal, scoring="accuracy").mean()
    a.fit(X_tr, y_tr)
    filas.append({"α": alfa, "hojas": a.get_n_leaves(), "exactitud CV temporal": cv,
                  "exactitud 2025": accuracy_score(y_te, a.predict(X_te))})
poda = pd.DataFrame(filas).set_index("α")
alfa_mejor = poda["exactitud CV temporal"].idxmax()
arbol_podado = DecisionTreeClassifier(ccp_alpha=alfa_mejor, random_state=0).fit(X_tr, y_tr)
print(f"α elegido por validación: {alfa_mejor} → {arbol_podado.get_n_leaves()} hojas")
poda.round(3)
""")

nb.md(r"""
El árbol completo tiene miles de hojas; la poda elegida por validación se queda con poco más de un centenar y mejora la exactitud en 2025. Con $\alpha$ demasiado grande, el árbol se queda con unas pocas hojas y vuelve a fallar.

## 5. *Bagging*: promediar para reducir la varianza

Un árbol profundo tiene sesgo bajo y **varianza alta**: si se entrena con otra muestra, cambia mucho. La idea del ***bagging*** (*bootstrap aggregating*, Breiman, 1996) es aprovechar ese defecto:

1. sacar $B$ muestras *bootstrap* del entrenamiento (con reemplazo, como en el cuaderno 01);
2. entrenar un árbol profundo en cada una;
3. promediar sus votos (o sus probabilidades).

Si cada árbol tiene varianza $\sigma^2$ y fueran independientes, el promedio tendría varianza $\sigma^2 / B$. Medimos la inestabilidad directamente: entrenamos varios árboles sueltos y varios ensambles con muestras *bootstrap* distintas, y contamos en qué fracción de los reportes de 2025 dos modelos del mismo tipo **no coinciden** en su predicción.
""")

nb.code(r"""
from sklearn.ensemble import BaggingClassifier

rng = np.random.default_rng(0)
def desacuerdo(predicciones):
    pares = [(i, j) for i in range(len(predicciones)) for j in range(i + 1, len(predicciones))]
    return np.mean([(predicciones[i] != predicciones[j]).mean() for i, j in pares])

arboles, ensambles = [], []
for semilla in range(6):
    i = rng.integers(0, len(X_tr), len(X_tr))
    arboles.append(DecisionTreeClassifier(random_state=semilla).fit(X_tr.iloc[i], y_tr.iloc[i]).predict(X_te))
    ensambles.append(BaggingClassifier(DecisionTreeClassifier(), n_estimators=100, random_state=semilla, n_jobs=-1)
                     .fit(X_tr, y_tr).predict(X_te))
print(f"Desacuerdo entre árboles sueltos:      {desacuerdo(arboles):.1%} de los reportes de 2025")
print(f"Desacuerdo entre ensambles de 100:     {desacuerdo(ensambles):.1%}")
""")

nb.md(r"""
Dos árboles entrenados con muestras distintas discrepan en una fracción grande de los reportes; dos ensambles casi siempre coinciden. Eso es la reducción de varianza.

**El error fuera de la bolsa.** Cada muestra *bootstrap* deja fuera, en promedio, el 37 % de las filas ($(1 - 1/n)^n \approx e^{-1}$). Cada fila puede evaluarse con los árboles que no la vieron, y eso da una estimación del error **sin** separar un conjunto de validación: el error **fuera de la bolsa** (*out-of-bag*, OOB). Comparémoslo con la prueba:
""")

nb.code(r"""
bagging = BaggingClassifier(DecisionTreeClassifier(), n_estimators=300, oob_score=True, random_state=0, n_jobs=-1)
bagging.fit(X_tr, y_tr)
print(f"Exactitud fuera de la bolsa (OOB): {bagging.oob_score_:.3f}")
print(f"Exactitud en 2025:                 {accuracy_score(y_te, bagging.predict(X_te)):.3f}")
""")

nb.md(r"""
El OOB promete bastante más de lo que se obtiene en 2025. Es el mismo problema del k-fold al azar del cuaderno 01: las filas fuera de la bolsa tienen «gemelas» dentro de ella (reportes del mismo municipio y el mismo mes), así que el OOB mide qué tan bien el modelo **interpola** dentro del periodo conocido, no qué tan bien **pronostica** un año nuevo. Es útil para comparar configuraciones rápido, no para informar el desempeño.

## 6. Bosques aleatorios: árboles menos parecidos entre sí

El promedio de $B$ árboles con varianza $\sigma^2$ y correlación $\rho$ entre ellos tiene varianza

$$\rho\,\sigma^2 + \frac{1-\rho}{B}\,\sigma^2.$$

Aumentar $B$ elimina el segundo término, pero no el primero: si los árboles se parecen mucho, promediarlos sirve poco. En el *bagging*, todos los árboles tienden a hacer las mismas primeras preguntas con las variables más fuertes, y por eso se parecen. El **bosque aleatorio** (Breiman, 2001) agrega un truco: en cada división, el árbol solo puede elegir entre un **subconjunto al azar** de `max_features` variables. Los árboles se vuelven peores uno a uno, pero menos correlacionados, y el promedio mejora.
""")

nb.code(r"""
from sklearn.ensemble import RandomForestClassifier

filas = []
for mf in [1, 2, 4]:
    for hoja in [1, 5, 20]:
        bosque = RandomForestClassifier(n_estimators=400, max_features=mf, min_samples_leaf=hoja, oob_score=True,
                                        random_state=0, n_jobs=-1).fit(X_tr, y_tr)
        filas.append({"max_features": mf, "min_samples_leaf": hoja, "OOB": bosque.oob_score_,
                      **{k: v for k, v in evaluar(bosque).items() if k != "exactitud entrenamiento"}})
pd.DataFrame(filas).set_index(["max_features", "min_samples_leaf"]).round(3)
""")

nb.md(r"""
Con `max_features = 4` (todas las variables) el bosque es simplemente *bagging*. Sortear una sola variable por división mejora la prueba, y exigir al menos 5 casos por hoja (`min_samples_leaf`) también ayuda, porque suaviza las probabilidades. Note que el OOB apenas distingue entre configuraciones y sigue muy por encima de la prueba.

Un detalle tranquilizador: a diferencia de la profundidad de un árbol, **más árboles nunca producen sobreajuste**. Solo estabilizan el promedio; pasado cierto número, cuestan tiempo sin mejorar.

## 7. Importancia de variables: impureza frente a permutación

¿Qué variables usa el bosque? Hay dos formas de medirlo:

- **Por impureza** (`feature_importances_`): suma, sobre todos los árboles, cuánto bajó la impureza en las divisiones que usaron cada variable. Es gratis, pero se calcula con los datos de **entrenamiento** y favorece a las variables con muchos valores distintos, que ofrecen más umbrales para elegir.
- **Por permutación**: en datos que el modelo no vio, se desordena al azar una variable y se mide cuánto cae la exactitud. Si no cae, el modelo no necesitaba esa variable para generalizar.

Para no usar la prueba, la medimos en **validación**: entrenando hasta 2023 y evaluando en 2024, y entrenando hasta 2022 y evaluando en 2023.
""")

nb.code(r"""
from sklearn.inspection import permutation_importance

def bosque_final():
    return RandomForestClassifier(n_estimators=400, max_features=1, min_samples_leaf=5, random_state=0, n_jobs=-1)

filas = []
for anio_val in [2023, 2024]:
    a, b = entrena[entrena["fecha"].dt.year < anio_val], entrena[entrena["fecha"].dt.year == anio_val]
    m = bosque_final().fit(a[X_COLS], a["evento"])
    perm = permutation_importance(m, b[X_COLS], b["evento"], n_repeats=5, random_state=0, n_jobs=-1)
    for var, imp, pm in zip(X_COLS, m.feature_importances_, perm.importances_mean):
        filas.append({"validación": anio_val, "variable": var, "por impureza": imp, "por permutación": pm})
importancias = pd.DataFrame(filas).pivot(index="variable", columns="validación")
print(f"Valores distintos de cada variable: { {v: int(entrena[v].nunique()) for v in X_COLS} }")
importancias.round(3)
""")

nb.md(r"""
Por impureza, el ONI es tan importante como el mes o las coordenadas. Por permutación, en validación, aporta casi nada en 2024 y **resta** en 2023. ¿Cómo puede una variable ser muy usada y poco útil?

La clave está en que el ONI es un índice **mensual**: todos los reportes de un mismo mes, en todo el país, tienen el mismo valor. Hay solo 65 valores distintos en los 72 meses del entrenamiento. Para un árbol, «ONI entre 1,52 y 1,61» es casi lo mismo que «enero de 2024». El bosque usa el ONI para **reconocer meses concretos del pasado** y memorizar lo que pasó en ellos, más que para aprender un efecto climático que se repita. Eso funciona cuando el año evaluado se parece a uno conocido y falla cuando no.

Comparemos, con la validación cruzada temporal, los modelos con y sin el ONI:
""")

nb.code(r"""
from sklearn.ensemble import HistGradientBoostingClassifier

SIN_ONI = ["mes_num", "latitud", "longitud"]
modelos = {"árbol podado": lambda: DecisionTreeClassifier(ccp_alpha=alfa_mejor, random_state=0),
           "bosque aleatorio": bosque_final,
           "boosting (HistGradientBoosting)": lambda: HistGradientBoostingClassifier(random_state=0)}
filas = []
for nombre, crear in modelos.items():
    fila = {"modelo": nombre}
    for etiqueta, cols in [("con ONI", X_COLS), ("sin ONI", SIN_ONI)]:
        fila[f"CV temporal, {etiqueta}"] = cross_val_score(crear(), entrena[cols], y_tr, cv=temporal).mean()
    filas.append(fila)
cv_oni = pd.DataFrame(filas).set_index("modelo")
cv_oni.round(3)
""")

nb.md(r"""
La validación no da una respuesta limpia: el árbol podado prefiere claramente quitar el ONI, y los ensambles prefieren conservarlo, por un margen pequeño. Con solo tres años de validación y una variable cuyo efecto depende del régimen climático (tres años de La Niña, seguidos de un El Niño fuerte), cualquier decisión es incierta. Lo que sí es claro:

- la importancia por impureza **exagera** el papel del ONI;
- una variable que identifica el periodo, más que describir el caso, es una invitación a memorizar. Pasa con el ONI mensual, con un número de año o con un código de evento.

Si se quiere que el modelo aprenda el efecto de El Niño, conviene darle el ONI en una forma que no identifique el mes: la **fase** (El Niño, neutral o La Niña), o su interacción con la región. Queda como ejercicio 3.

## 8. *Boosting*: árboles en secuencia

El ***bagging*** entrena árboles independientes y profundos y los promedia para bajar la **varianza**. El ***boosting*** hace lo contrario: entrena árboles **pequeños en secuencia**, cada uno dedicado a corregir los errores que dejaron los anteriores, y así baja el **sesgo**. En el *gradient boosting*, cada árbol nuevo se ajusta al gradiente de la pérdida (en regresión, a los residuos), y su aporte se multiplica por una **tasa de aprendizaje** pequeña para no sobreajustar.

`HistGradientBoostingClassifier` de scikit-learn es una implementación rápida, que agrupa los valores de cada variable en intervalos (como LightGBM). Ya apareció en la tabla anterior. La comparación final, en 2025, de todos los modelos y de ambas versiones de las variables:
""")

nb.code(r"""
filas = []
for etiqueta, cols in [("con ONI", X_COLS), ("sin ONI", SIN_ONI)]:
    for nombre, crear in modelos.items():
        m = crear().fit(entrena[cols], y_tr)
        res = evaluar(m, entrena[cols], prueba[cols])
        filas.append({"variables": etiqueta, "modelo": nombre, **{k: v for k, v in res.items() if k != "exactitud entrenamiento"}})
referencias = pd.DataFrame([{"variables": "cuaderno 02", "modelo": "k-NN (k = 30)", "exactitud 2025": 0.673},
                            {"variables": "cuaderno 02", "modelo": "logística con polinomio", "exactitud 2025": 0.689}])
final = pd.concat([pd.DataFrame(filas), referencias]).set_index(["variables", "modelo"])
final.round(3)
""")

nb.md(r"""
Los ensambles igualan o superan a los mejores modelos del cuaderno 02, y el *boosting* es el mejor. Sin el ONI, todos los modelos mejoran en 2025. Esta comparación se hace **después** de decidir, solo para aprender: si hubiéramos elegido con la validación cruzada, habríamos conservado el ONI en los ensambles y obtenido un resultado algo peor. Es una lección incómoda pero frecuente: la validación imita el futuro con el pasado, y cuando el futuro trae un régimen distinto (2025 no se pareció a ningún año de validación), se equivoca.

**¿Árbol o ensamble?** El árbol podado se puede imprimir y explicar en una reunión; el bosque de 400 árboles, no. Pero el árbol pierde varios puntos de exactitud. Elegir entre interpretabilidad y desempeño es una decisión del uso, no del algoritmo. El mapa muestra la diferencia de forma: el árbol divide el país en **rectángulos**, porque cada pregunta corta una sola variable; el bosque, al promediar cientos de árboles con rectángulos distintos, produce regiones más detalladas que siguen mejor la geografía, aunque todavía escalonadas.
""")

nb.code(r"""
from scipy.spatial import cKDTree

lat, lon = np.meshgrid(np.linspace(-4.3, 12.5, 170), np.linspace(-79.1, -66.8, 125), indexing="ij")
malla = pd.DataFrame({"mes_num": 10, "latitud": lat.ravel(), "longitud": lon.ravel()})
cerca = cKDTree(divipola[["latitud", "longitud"]].dropna().to_numpy()).query(malla[["latitud", "longitud"]].to_numpy())[0] < 0.35
colores = {"INCENDIO FORESTAL": "#d95f02", "MOVIMIENTO EN MASA": "#7570b3", "INUNDACION": "#1b9e77", "VENDAVAL": "#e7298a"}

fig, ax = plt.subplots(1, 2, figsize=(10, 6.2))
for a, (nombre, crear) in zip(ax, [("árbol podado", modelos["árbol podado"]), ("bosque aleatorio", bosque_final)]):
    clase = crear().fit(entrena[SIN_ONI], y_tr).predict(malla[SIN_ONI])
    for tipo, color in colores.items():
        sel = cerca & (clase == tipo)
        a.scatter(malla.loc[sel, "longitud"], malla.loc[sel, "latitud"], s=7, c=color, marker="s", lw=0, label=tipo.capitalize())
    a.set(title=f"{nombre}, octubre (sin ONI)", aspect="equal", xticks=[], yticks=[])
ax[0].legend(fontsize=8, markerscale=3, loc="lower left")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
## 9. Ejercicios
""")

nb.ejercicio(1, r"""
Entrene árboles de profundidad 8 con `criterion="gini"` y con `criterion="entropy"` (sin ONI). ¿Cambia la exactitud en 2025? ¿Cambia la primera pregunta del árbol? Use `export_text(..., max_depth=1)`.
""")
nb.solucion(r"""
for criterio in ["gini", "entropy"]:
    a = DecisionTreeClassifier(max_depth=8, criterion=criterio, random_state=0).fit(entrena[SIN_ONI], y_tr)
    print(f"{criterio:8} exactitud 2025 = {accuracy_score(y_te, a.predict(prueba[SIN_ONI])):.3f}")
    print(export_text(a, feature_names=SIN_ONI, max_depth=1))
# Las dos medidas casi siempre eligen preguntas parecidas: ambas son mínimas en grupos puros y máximas en grupos
# mezclados. Gini es un poco más rápida de calcular (no usa logaritmos).
""")

nb.ejercicio(2, r"""
**Árboles para regresión.** Un árbol de regresión elige las divisiones que más reducen el error cuadrático, y cada hoja predice el promedio de sus casos. Reconstruya la tabla departamento × mes del cuaderno 01 (puede copiar su primera celda de código) y ajuste un `RandomForestRegressor(n_estimators=500, min_samples_leaf=5, max_features=0.5)`. ¿Supera a la regresión lineal (RMSE 0,609 en 2025) y al Ridge (0,586)? ¿Por qué podría no hacerlo?
""")
nb.solucion(r"""
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error as rmse

e["mes"] = e["fecha"].dt.to_period("M").dt.to_timestamp()
conteo = e.groupby(["departamento", "mes"]).size().rename("reportes")
rejilla = pd.MultiIndex.from_product([conteo.index.levels[0], pd.date_range("2019-01-01", "2025-12-01", freq="MS")],
                                     names=["departamento", "mes"])
d = conteo.reindex(rejilla, fill_value=0).reset_index().sort_values(["departamento", "mes"])
d["y"] = np.log1p(d["reportes"])
g = d.groupby("departamento")["y"]
d["y_1"], d["y_12"] = g.shift(1), g.shift(12)
d["y_m3"] = g.transform(lambda s: s.shift(1).rolling(3).mean())
d["y_m12"] = g.transform(lambda s: s.shift(1).rolling(12).mean())
d["mes_sen"], d["mes_cos"] = np.sin(2 * np.pi * d["mes"].dt.month / 12), np.cos(2 * np.pi * d["mes"].dt.month / 12)
d["oni"] = d["mes"].map(oni.shift(2))
d = d.dropna(subset=["y_12", "y_m12"])
C = ["y_1", "y_12", "y_m3", "y_m12", "mes_sen", "mes_cos", "oni"]
tr_d, te_d = d[d["mes"].dt.year <= 2024], d[d["mes"].dt.year == 2025]
rf = RandomForestRegressor(n_estimators=500, min_samples_leaf=5, max_features=0.5, random_state=0, n_jobs=-1)
print(f"RMSE 2025 del bosque: {rmse(te_d['y'], rf.fit(tr_d[C], tr_d['y']).predict(te_d[C])):.3f}")
# No mejora: la relación entre la historia y el mes siguiente es casi lineal, y una recta la describe con
# 8 parámetros. El bosque la aproxima con escalones y además no puede extrapolar más allá de lo visto.
""")

nb.ejercicio(3, r"""
Reemplace el ONI por su **fase** (La Niña si ONI ≤ −0,5, El Niño si ONI ≥ 0,5, neutral en otro caso), codificada como −1, 0 y 1. Esa variable solo tiene tres valores y no identifica meses concretos. Entrene el bosque con `mes_num`, `fase`, `latitud` y `longitud`, y compare su exactitud en validación cruzada temporal y en 2025 con las versiones con ONI y sin ONI.
""")
nb.solucion(r"""
r["fase"] = np.select([r["oni"] <= -0.5, r["oni"] >= 0.5], [-1, 1], 0)
entrena, prueba = r[r["fecha"].dt.year <= 2024], r[r["fecha"].dt.year == 2025]
CON_FASE = ["mes_num", "fase", "latitud", "longitud"]
cv = cross_val_score(bosque_final(), entrena[CON_FASE], y_tr, cv=temporal).mean()
m = bosque_final().fit(entrena[CON_FASE], y_tr)
print(f"Con fase ENSO: CV temporal = {cv:.3f} · exactitud 2025 = {accuracy_score(y_te, m.predict(prueba[CON_FASE])):.3f}")
# La fase no identifica meses concretos, pero en 2025 tampoco supera a quitar el ENSO del todo: con solo seis
# años, hay muy pocos episodios de cada fase para que el modelo aprenda su efecto separado del año en que ocurrió.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| impureza | entropía o Gini: cuán mezcladas están las clases en un grupo | `criterion="entropy"` o `"gini"` |
| ganancia de información | cuánto baja la impureza una pregunta; el árbol elige la mayor, paso a paso | búsqueda voraz |
| profundidad | árboles profundos memorizan; poco profundos no captan el patrón | `max_depth` |
| poda | un precio por hoja, elegido con validación | `ccp_alpha` |
| *bagging* | promediar árboles entrenados en muestras *bootstrap* baja la varianza | `BaggingClassifier` |
| bosque aleatorio | sortear variables en cada división decorrelaciona los árboles | `RandomForestClassifier(max_features=…)` |
| OOB | estimación gratuita, pero optimista con datos agrupados en el tiempo | `oob_score=True` |
| importancia | por impureza es sesgada; por permutación, en validación, es la que cuenta | `permutation_importance` |
| *boosting* | árboles pequeños en secuencia que corrigen errores: baja el sesgo | `HistGradientBoostingClassifier` |

En el siguiente cuaderno, [Aprendizaje no supervisado](04-no-supervisado.ipynb), desaparece la columna de respuesta: reducción de dimensión (PCA, MDS, t-SNE) y agrupamiento (k-medias, mezclas gaussianas, jerárquico, DBSCAN) para descubrir perfiles de municipios a partir de su historia de emergencias.

## Fuentes

- Breiman, L., Friedman, J., Olshen, R. y Stone, C. (1984). *Classification and Regression Trees*. Wadsworth.
- Breiman, L. (1996). Bagging predictors. *Machine Learning*, 24(2), 123–140. <https://doi.org/10.1007/BF00058655>
- Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. <https://doi.org/10.1023/A:1010933404324>
- Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics*, 29(5), 1189–1232. <https://doi.org/10.1214/aos/1013203451>
- Strobl, C., Boulesteix, A.-L., Zeileis, A. y Hothorn, T. (2007). Bias in random forest variable importance measures. *BMC Bioinformatics*, 8, 25. <https://doi.org/10.1186/1471-2105-8-25>
- James, G., Witten, D., Hastie, T., Tibshirani, R. y Taylor, J. (2023). *An Introduction to Statistical Learning with Applications in Python*. Springer. Cap. 8. <https://www.statlearning.com/>
- Hastie, T., Tibshirani, R. y Friedman, J. (2009). *The Elements of Statistical Learning* (2.ª ed.). Springer. Caps. 9, 10 y 15. <https://hastie.su.domains/ElemStatLearn/>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`). NOAA CPC. *Oceanic Niño Index*.
""")

if __name__ == "__main__":
    guardar(nb)
