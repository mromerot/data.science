from comun import Cuaderno, ayuda_colab, interactivo, guardar, CARGAR_UNGRD

nb = Cuaderno("fundamentos/07-preprocesamiento-datos.ipynb", "Preprocesamiento de datos para modelos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- separar los datos de entrenamiento y de prueba **antes** de preprocesar, y explicar por qué;
- reconocer la fuga de información (*data leakage*) y evitarla;
- imputar faltantes, escalar variables numéricas y codificar variables categóricas con scikit-learn;
- tratar clases desbalanceadas y elegir métricas que no engañen;
- encadenar todo en un `Pipeline` con `ColumnTransformer` y guardarlo para reutilizarlo.
:::

La **limpieza** (cuaderno 06) deja los datos correctos. El **preprocesamiento** los deja en la forma que un modelo puede usar: una matriz de números, sin faltantes, en escalas comparables. La diferencia importa porque el preprocesamiento **aprende** de los datos (una media para imputar, una desviación para escalar, la lista de categorías) y, si aprende de los datos equivocados, contamina la evaluación.

**El caso.** Con los reportes de la UNGRD, queremos predecir si una emergencia **afectará a 100 personas o más**, a partir de lo que se sabe al registrarla: tipo de evento, departamento, mes, área afectada y víctimas fatales. El modelo es una excusa para mostrar el preprocesamiento; no pretende ser una herramienta operativa.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Los datos

Usamos el módulo `ungrd` del libro, que une los reportes de 2019 a 2025. En el cuaderno 06 vimos que el conjunto 2019–2022 trae miles de filas duplicadas, así que nos quedamos con 2023–2025, cuyas fuentes no las tienen.
""")

nb.code(CARGAR_UNGRD + r"""
import numpy as np
import pandas as pd

e = ungrd.cargar_emergencias()
e = e[e["fecha"].dt.year >= 2023].copy()
e["mes"] = e["fecha"].dt.month
e["anio"] = e["fecha"].dt.year
e["grave"] = (e["personas"] >= 100).astype(int)          # variable objetivo

print(f"{len(e):,} reportes 2023–2025")
print(e["grave"].value_counts(normalize=True).round(3).rename({0: "menos de 100", 1: "100 o más"}))
""")

nb.md(r"""
Solo el 7 % de los reportes es «grave»: las clases están **desbalanceadas**. Lo tendremos en cuenta en la sección 6.

## 2. Primero, separar entrenamiento y prueba

El conjunto de **prueba** simula datos que el modelo nunca vio. Si se calcula la media para imputar, o la desviación para escalar, con *todos* los datos, información de la prueba se filtra al entrenamiento y la evaluación sale optimista. Regla: **se separa primero y todo lo que aprende se ajusta solo con el entrenamiento**.

Con datos en el tiempo, la separación honesta es **temporal**: se entrena con el pasado (2023–2024) y se prueba con el futuro (2025). Una separación al azar mezclaría reportes de la misma emergencia en ambos lados.
""")

nb.code(r"""
NUMERICAS = ["hectareas", "muertos", "mes"]
CATEGORICAS = ["evento", "departamento"]

entrena = e[e["anio"] <= 2024]
prueba = e[e["anio"] == 2025]
X_tr, y_tr = entrena[NUMERICAS + CATEGORICAS], entrena["grave"]
X_te, y_te = prueba[NUMERICAS + CATEGORICAS], prueba["grave"]
print(f"Entrenamiento: {len(X_tr):,} · Prueba: {len(X_te):,}")
""")

nb.md(r"""
## 3. Fuga de información: una variable demasiado buena

¿Por qué no usar también el número de **familias** afectadas? Probemos un árbol de decisión con y sin esa variable:
""")

nb.code(r"""
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import balanced_accuracy_score

def probar(columnas):
    arbol = DecisionTreeClassifier(max_depth=4, random_state=0)
    arbol.fit(entrena[columnas].fillna(0), y_tr)
    return balanced_accuracy_score(y_te, arbol.predict(prueba[columnas].fillna(0)))

print(f"Con familias:  {probar(['hectareas', 'muertos', 'mes', 'familias']):.3f}")
print(f"Sin familias:  {probar(['hectareas', 'muertos', 'mes']):.3f}")
""")

nb.md(r"""
Con `familias` el modelo parece casi perfecto, pero es una trampa: familias y personas afectadas se cuentan **al mismo tiempo** y una se deduce de la otra. En la práctica, cuando se sabe cuántas familias hay, ya se sabe cuántas personas. Eso es **fuga de información**: una variable que no estará disponible en el momento de predecir o que contiene la respuesta. La pregunta de control es siempre la misma: *¿tendría este dato en la mano cuando necesito la predicción?*

## 4. Faltantes: imputar

Los modelos de scikit-learn no aceptan `NaN`. **Imputar** es rellenar con un valor razonable aprendido del entrenamiento: la mediana para números (resiste valores extremos) o la categoría más frecuente. `add_indicator=True` agrega una columna que dice si el valor faltaba, porque a veces la ausencia misma es informativa.
""")

nb.code(r"""
from sklearn.impute import SimpleImputer

print("Faltantes en entrenamiento:", X_tr[NUMERICAS].isna().sum().to_dict())
imp = SimpleImputer(strategy="median", add_indicator=True).fit(X_tr[NUMERICAS])
print("Medianas aprendidas:", dict(zip(NUMERICAS, imp.statistics_)))
""")

nb.md(r"""
## 5. Escalar variables numéricas

Las hectáreas van de 0 a decenas de miles; los muertos, de 0 a unas decenas; el mes, de 1 a 12. Los modelos basados en distancias (k vecinos, SVM) o con regularización (regresión logística) se dejan dominar por la variable de números más grandes. **Escalar** las lleva a rangos comparables. Los árboles de decisión no lo necesitan: solo comparan cada variable consigo misma.

Compare los métodos con datos reales: reportes y personas afectadas en los 40 municipios con más emergencias de 2025.
""")

interactivo(nb, "escalado")

nb.code(r"""
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler, FunctionTransformer

h = X_tr[["hectareas"]].fillna(0)
comparacion = pd.DataFrame({
    "original": h["hectareas"],
    "estandar": StandardScaler().fit_transform(h).ravel(),
    "minmax": MinMaxScaler().fit_transform(h).ravel(),
    "robusto": RobustScaler().fit_transform(h).ravel(),
    "log1p": FunctionTransformer(np.log1p).fit_transform(h).to_numpy().ravel(),
})
comparacion.describe().loc[["mean", "std", "min", "50%", "max"]].round(2)
""")

nb.md(r"""
La mediana de hectáreas es 1 y el máximo es 30 000: una distribución muy asimétrica. Ni la estandarización ni el mín-máx cambian esa forma; el **logaritmo** sí. Por eso, con variables de conteo o de área, suele aplicarse `log1p` (el logaritmo de 1 + x, que acepta ceros) antes de escalar.

## 6. Variables categóricas: codificar

Un modelo no entiende «INUNDACION». Hay dos formas básicas de convertir categorías en números:

- **One-hot**: una columna 0/1 por categoría. No inventa un orden. Con `handle_unknown="ignore"` tolera categorías nuevas en la prueba, y con `min_frequency` agrupa las raras en una sola columna.
- **Ordinal**: un entero por categoría. Solo tiene sentido si hay un orden real (bajo < medio < alto), o con modelos de árboles.
""")

nb.code(r"""
from sklearn.preprocessing import OneHotEncoder

ohe = OneHotEncoder(handle_unknown="ignore", min_frequency=30, sparse_output=False).fit(X_tr[["evento"]])
print(f"{X_tr['evento'].nunique()} eventos → {len(ohe.get_feature_names_out())} columnas")
print(ohe.get_feature_names_out()[:6], "…")
print("Agrupados como poco frecuentes:", list(ohe.infrequent_categories_[0])[:6], "…")
""")

nb.md(r"""
## 7. Todo junto: `ColumnTransformer` y `Pipeline`

Hacer cada paso a mano es frágil: es fácil olvidar aplicar a la prueba exactamente lo aprendido en el entrenamiento. Un **`ColumnTransformer`** aplica a cada grupo de columnas su preprocesamiento, y un **`Pipeline`** lo encadena con el modelo. Al llamar `fit`, todo aprende solo del entrenamiento; al llamar `predict`, todo se aplica igual a los datos nuevos. Así la fuga es mucho más difícil.
""")

nb.code(r"""
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.linear_model import LogisticRegression

numericas = make_pipeline(SimpleImputer(strategy="median"), FunctionTransformer(np.log1p, feature_names_out="one-to-one"),
                          StandardScaler())
categoricas = make_pipeline(SimpleImputer(strategy="most_frequent"),
                            OneHotEncoder(handle_unknown="ignore", min_frequency=30))
preproceso = ColumnTransformer([("num", numericas, NUMERICAS), ("cat", categoricas, CATEGORICAS)])

modelo = Pipeline([("preproceso", preproceso),
                   ("clasificador", LogisticRegression(max_iter=2000, class_weight="balanced"))])
modelo.fit(X_tr, y_tr)
print("Matriz de entrada al modelo:", preproceso.transform(X_tr).shape)
""")

nb.md(r"""
## 8. Clases desbalanceadas y métricas que no engañen

Con más del 90 % de reportes «no graves», un modelo que siempre dice «no grave» acierta más del 90 %: la **exactitud** (*accuracy*) engaña. Mejor mirar:

- **Sensibilidad** (*recall*): de los graves reales, ¿cuántos detecta?
- **Precisión**: de los que el modelo llama graves, ¿cuántos lo son?
- **Exactitud balanceada**: el promedio de la sensibilidad de cada clase.

`class_weight="balanced"` hace que los errores en la clase rara pesen más durante el entrenamiento.
""")

nb.code(r"""
from sklearn.dummy import DummyClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

ingenuo = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
for nombre, m in [("Siempre 'no grave'", ingenuo), ("Pipeline logístico", modelo)]:
    p = m.predict(X_te)
    print(f"{nombre:20} exactitud={accuracy_score(y_te, p):.3f}  exactitud balanceada={balanced_accuracy_score(y_te, p):.3f}")

print(classification_report(y_te, modelo.predict(X_te), target_names=["no grave", "grave"], digits=3))
pd.DataFrame(confusion_matrix(y_te, modelo.predict(X_te)), index=["real: no grave", "real: grave"],
             columns=["predicho: no grave", "predicho: grave"])
""")

nb.md(r"""
## 9. ¿Cuánto aporta cada paso?

Comparemos el mismo modelo logístico con preprocesamientos distintos. Es la forma honesta de decidir: con la métrica de prueba, no con la intuición.
""")

nb.code(r"""
def con(num_pasos):
    pre = ColumnTransformer([("num", make_pipeline(SimpleImputer(strategy="median"), *num_pasos), NUMERICAS),
                             ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                                   OneHotEncoder(handle_unknown="ignore", min_frequency=30)), CATEGORICAS)])
    m = make_pipeline(pre, LogisticRegression(max_iter=2000, class_weight="balanced")).fit(X_tr, y_tr)
    return balanced_accuracy_score(y_te, m.predict(X_te))

variantes = {
    "sin escalar": [],
    "estandarizar": [StandardScaler()],
    "log + estandarizar": [FunctionTransformer(np.log1p), StandardScaler()],
    "robusto": [RobustScaler()],
}
pd.Series({k: con(v) for k, v in variantes.items()}, name="exactitud balanceada (2025)").round(3).to_frame()
""")

nb.md(r"""
Aquí el escalado apenas cambia el resultado: la información fuerte está en el tipo de evento y el departamento, que van codificados en 0/1. No siempre es así; con k vecinos o con variables numéricas de escalas muy distintas, la diferencia puede ser grande. Por eso se mide en lugar de suponer.
""")

nb.md(r"""
## 10. Guardar el preprocesamiento

El `Pipeline` completo (preprocesamiento y modelo) se guarda en un archivo con `joblib`. Al cargarlo, aplica exactamente las mismas medianas, escalas y categorías aprendidas, sin volver a entrenar.
""")

nb.code(r"""
import joblib

joblib.dump(modelo, "modelo_grave.joblib")
cargado = joblib.load("modelo_grave.joblib")
nuevo = pd.DataFrame([{"hectareas": 0, "muertos": 0, "mes": 5, "evento": "INUNDACION", "departamento": "CHOCO"},
                      {"hectareas": 3, "muertos": 0, "mes": 2, "evento": "INCENDIO FORESTAL", "departamento": "TOLIMA"}])
nuevo.assign(prob_grave=cargado.predict_proba(nuevo)[:, 1].round(2))
""")

nb.md(r"""
## 11. Ejercicios
""")

nb.ejercicio(1, r"""
Cambie el umbral de «grave» a **1 000 personas** (cree `grave1000`), vuelva a separar y a entrenar el mismo `Pipeline` (`sklearn.base.clone(modelo)`). ¿Qué proporción de reportes es grave ahora, y qué pasa con la sensibilidad?
""")
nb.solucion(r"""
from sklearn.base import clone
from sklearn.metrics import recall_score

y_tr1000 = (entrena["personas"] >= 1000).astype(int)
y_te1000 = (prueba["personas"] >= 1000).astype(int)
m1000 = clone(modelo).fit(X_tr, y_tr1000)
print(f"Graves: {y_tr1000.mean():.1%} · sensibilidad en 2025: {recall_score(y_te1000, m1000.predict(X_te)):.3f}")
""")

nb.ejercicio(2, r"""
Reemplace la regresión logística por un `RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=0)` y pruebe con y sin `StandardScaler` en las numéricas. ¿Cambia la exactitud balanceada? ¿Por qué?
""")
nb.solucion(r"""
from sklearn.ensemble import RandomForestClassifier

def bosque(escalar):
    num = make_pipeline(SimpleImputer(strategy="median"), *( [StandardScaler()] if escalar else [] ))
    pre = ColumnTransformer([("num", num, NUMERICAS),
                             ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                                   OneHotEncoder(handle_unknown="ignore", min_frequency=30)), CATEGORICAS)])
    m = make_pipeline(pre, RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=0, n_jobs=-1))
    return balanced_accuracy_score(y_te, m.fit(X_tr, y_tr).predict(X_te))

print(f"Sin escalar: {bosque(False):.3f} · Escalado: {bosque(True):.3f}")
# Prácticamente igual: los árboles comparan cada variable consigo misma, así que la escala no los afecta.
""")

nb.ejercicio(3, r"""
Agregue `municipio` a las categóricas con `OneHotEncoder(min_frequency=20)`. ¿Cuántas columnas genera? ¿Mejora la prueba de 2025? Reflexione: una variable con más de mil categorías puede memorizar el pasado en lugar de generalizar.
""")
nb.solucion(r"""
cat3 = CATEGORICAS + ["municipio"]
pre3 = ColumnTransformer([("num", numericas, NUMERICAS),
                          ("cat", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                                OneHotEncoder(handle_unknown="ignore", min_frequency=20)), cat3)])
m3 = make_pipeline(pre3, LogisticRegression(max_iter=3000, class_weight="balanced"))
m3.fit(entrena[NUMERICAS + cat3], y_tr)
print("Columnas:", pre3.transform(entrena[NUMERICAS + cat3]).shape[1])
print(f"Exactitud balanceada 2025: {balanced_accuracy_score(y_te, m3.predict(prueba[NUMERICAS + cat3])):.3f}")
""")

nb.md(r"""
## Resumen

| Paso | Herramienta | Regla de oro |
| --- | --- | --- |
| separar | división temporal o `train_test_split` | antes de cualquier otro paso |
| evitar fuga | revisar cada variable | ¿la tendría al momento de predecir? |
| imputar | `SimpleImputer(add_indicator=True)` | aprender solo del entrenamiento |
| escalar | `StandardScaler`, `RobustScaler`, `log1p` | necesario para distancias y regularización, no para árboles |
| codificar | `OneHotEncoder(handle_unknown="ignore", min_frequency=…)` | ordinal solo si hay orden |
| desbalance | `class_weight="balanced"` | evaluar con sensibilidad y exactitud balanceada |
| encadenar | `ColumnTransformer` + `Pipeline` | un solo `fit`, un solo `predict` |
| reutilizar | `joblib.dump` / `joblib.load` | guardar el pipeline completo |

En el siguiente cuaderno, **Pipelines ETL y ELT**, se automatiza el camino anterior: extraer, limpiar y cargar los datos de forma programada y repetible.

## Fuentes

- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. Guía de usuario: <https://scikit-learn.org/stable/data_transforms.html>
- Kuhn, M. y Johnson, K. (2019). *Feature Engineering and Selection: A Practical Approach for Predictive Models*. CRC Press. <https://www.feat.engineering/>
- Kaufman, S., Rosset, S., Perlich, C. y Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4). <https://doi.org/10.1145/2382577.2382579>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`rgre-6ak4`, `2343-nuqp`).
""")

if __name__ == "__main__":
    guardar(nb)
