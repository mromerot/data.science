from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/10-etica-ia.ipynb", "Ética de la IA")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- ubicar en qué etapa del **ciclo de vida** de un modelo se origina un daño;
- medir si un modelo falla más con unos grupos que con otros, y explicar por qué las definiciones de **equidad** entran en conflicto;
- mostrar cómo el **subregistro** y los **ciclos de retroalimentación** convierten una desigualdad en un dato «objetivo»;
- distinguir **asociación de causalidad** y corregir una confusión sencilla;
- aplicar dos ideas de **privacidad**: el k-anonimato y la privacidad diferencial;
- escribir la **ficha de un modelo** y usar una lista de verificación antes de ponerlo en uso.
:::

Los modelos de los cuadernos anteriores ordenan municipios, anticipan reportes y recomiendan para qué prepararse. Si alguien los usa para repartir recursos, sus errores caen sobre personas concretas. La ética de la IA no es un capítulo aparte: son **preguntas técnicas** que se responden con los mismos datos y las mismas herramientas.

:::{note} Qué es real y qué es simulado
Las secciones 1 y 2 usan los datos de la UNGRD. Las secciones 3 a 5 usan **simulaciones**: para demostrar que un método engaña hay que conocer la verdad, y solo la conocemos cuando la fabricamos. Ninguna persona de este cuaderno existe.
:::
""")

nb.md(r"""
## 1. ¿Con quién falla el modelo?

Los daños entran en cualquier etapa (Suresh y Guttag, 2021): al **medir** (qué se registra y qué no), al **muestrear** (quién está en los datos), al **modelar** (qué error se minimiza), al **evaluar** (con qué promedio) y al **usar** (para qué decisión). Empecemos por la evaluación.

Rehacemos el modelo del cuaderno [02](02-clasificacion.ipynb): la probabilidad de que un municipio reporte al menos una emergencia en el mes. Su AUC era buena. Pero ¿es igual de bueno en todas partes? Dividimos los municipios en cuatro grupos según su **aislamiento**, medido como la distancia media a los diez municipios más cercanos:
""")

nb.code(CARGAR_UNGRD + r"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

e = ungrd.cargar_emergencias()
divipola = ungrd.cargar_divipola()
e = e[e["divipola"].isin(divipola["divipola"])]
e["mes"] = e["fecha"].dt.to_period("M").dt.to_timestamp()
rejilla = pd.MultiIndex.from_product([divipola["divipola"], pd.date_range("2019-01-01", "2025-12-01", freq="MS")], names=["divipola", "mes"])
p = e.groupby(["divipola", "mes"]).size().reindex(rejilla, fill_value=0).rename("reportes").reset_index()
p["y"] = (p["reportes"] > 0).astype(int)
g = p.groupby("divipola")["y"]
p["y_1"], p["y_12"] = g.shift(1), g.shift(12)
p["frec_12"] = g.transform(lambda s: s.shift(1).rolling(12).mean())
p["frec_36"] = g.transform(lambda s: s.shift(1).rolling(36, min_periods=12).mean())
p["mes_sen"], p["mes_cos"] = np.sin(2 * np.pi * p["mes"].dt.month / 12), np.cos(2 * np.pi * p["mes"].dt.month / 12)
p["oni"] = p["mes"].map(ungrd.cargar_oni().set_index("fecha")["oni"].shift(2))

lat, lon = divipola["latitud"].to_numpy(), divipola["longitud"].to_numpy()
km = np.c_[lat * 111, lon * 111 * np.cos(np.radians(lat.mean()))]            # aproximación suficiente para comparar
divipola["aislamiento"] = cKDTree(km).query(km, 11)[0][:, 1:].mean(axis=1)
GRUPOS = ["1 (más cercanos)", "2", "3", "4 (más aislados)"]
divipola["grupo"] = pd.qcut(divipola["aislamiento"], 4, labels=GRUPOS)
p = p.merge(divipola[["divipola", "latitud", "longitud", "aislamiento", "grupo"]], on="divipola").dropna(subset=["frec_12"])

X_COLS = ["y_1", "y_12", "frec_12", "frec_36", "mes_sen", "mes_cos", "oni", "latitud", "longitud"]
entrena, prueba = p[p["mes"].dt.year <= 2024], p[p["mes"].dt.year == 2025].copy()
modelo = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(entrena[X_COLS], entrena["y"])
prueba["q"] = modelo.predict_proba(prueba[X_COLS])[:, 1]
UMBRAL = 0.25

def auditar(d, columna="alerta"):
    si, no = d[d["y"] == 1], d[d["y"] == 0]
    return pd.Series({"municipios": d["divipola"].nunique(), "con reporte": d["y"].mean(), "prob. media": d["q"].mean(), "AUC": roc_auc_score(d["y"], d["q"]),
                      "sensibilidad": si[columna].mean(), "falsas alarmas": no[columna].mean(), "precisión": d.loc[d[columna], "y"].mean()})

prueba["alerta"] = prueba["q"] >= UMBRAL
auditoria = prueba.groupby("grupo", observed=True).apply(auditar, include_groups=False)
auditoria.loc["todos"] = auditar(prueba)
auditoria.round(2)
""")

nb.md(r"""
Esperábamos que el modelo fallara con los municipios **aislados**. Los datos dicen otra cosa: el peor servido es el grupo de los municipios más **cercanos** entre sí, como los del altiplano de Boyacá. De cada 100 meses con reporte, el modelo avisa en 56, frente a 71 en el grupo 3.

El AUC no lo delata, porque es casi igual en los cuatro grupos (de 0,72 a 0,74). La diferencia nace de usar **un solo umbral** para grupos con distinta prevalencia: donde los reportes son menos frecuentes, las probabilidades son más bajas y pocas pasan de 0,25. Por eso se audita con datos y no con intuiciones, y por eso el promedio (0,65) no basta.

## 2. Tres definiciones de equidad que no caben juntas

¿Qué sería un modelo justo con los cuatro grupos? Hay al menos tres respuestas razonables:

- **igual oportunidad**: la misma sensibilidad en todos los grupos (a todos se les avisa en la misma proporción de las emergencias que ocurren);
- **igual tasa de alerta**: la misma proporción de alertas en todos los grupos;
- **calibración por grupo**: que una probabilidad de 30 % signifique 30 % en todas partes.

Cuando los grupos tienen prevalencias distintas y el modelo no es perfecto, **no es posible** cumplirlas todas a la vez (Kleinberg et al., 2016; Chouldechova, 2017). Veámoslo ajustando un umbral por grupo para igualar la sensibilidad. Elegimos los umbrales con 2024, no con la prueba:
""")

nb.code(r"""
previo, val = entrena[entrena["mes"].dt.year <= 2023], entrena[entrena["mes"].dt.year == 2024].copy()
val["q"] = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(previo[X_COLS], previo["y"]).predict_proba(val[X_COLS])[:, 1]
objetivo = (val.loc[val["y"] == 1, "q"] >= UMBRAL).mean()
umbrales = val[val["y"] == 1].groupby("grupo", observed=True)["q"].quantile(1 - objetivo)
prueba["alerta_igual"] = prueba["q"] >= prueba["grupo"].map(umbrales).astype(float)

b = prueba.groupby("grupo", observed=True).apply(auditar, columna="alerta_igual", include_groups=False)
fig, ax = plt.subplots(1, 3, figsize=(12, 3.6), sharex=True)
for a, col in zip(ax, ["sensibilidad", "falsas alarmas", "precisión"]):
    x = np.arange(4)
    a.bar(x - 0.2, auditoria.loc[GRUPOS, col], 0.4, label="un solo umbral", color="#9ecae1")
    a.bar(x + 0.2, b[col], 0.4, label="un umbral por grupo", color="#e6550d")
    a.set_xticks(x, ["1\ncercanos", "2", "3", "4\naislados"])
    a.set(title=col, ylim=(0, 1))
ax[0].legend(fontsize=8)
fig.tight_layout()
plt.show()
print("Umbral de cada grupo:", umbrales.round(2).to_dict())
pd.DataFrame({"sensibilidad": b["sensibilidad"], "falsas alarmas": b["falsas alarmas"], "precisión": b["precisión"]}).round(2)
""")

nb.md(r"""
Con un umbral por grupo, la sensibilidad queda entre 0,62 y 0,67: la brecha de 15 puntos se reduce a 5. No desaparece, porque los umbrales se eligieron con otro año. El costo está a la vista: en el grupo 1 las falsas alarmas suben de 0,20 a 0,28 y la precisión baja de 0,35 a 0,32.

¿Es más justo? Depende de qué cuesta más, un aviso perdido o uno de sobra, y **para quién**. Es una decisión pública, no estadística. El papel del analista es mostrar las opciones con sus números y dejar por escrito cuál se eligió.

Una idea común es «quitar la variable sensible». Nuestro modelo **nunca vio** el aislamiento. Quitemos también la latitud y la longitud:
""")

nb.code(r"""
sin_lugar = [c for c in X_COLS if c not in ("latitud", "longitud")]
m2 = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(entrena[sin_lugar], entrena["y"])
d = prueba.assign(q=m2.predict_proba(prueba[sin_lugar])[:, 1])
d["alerta"] = d["q"] >= UMBRAL
pd.DataFrame({"con latitud y longitud": auditoria.loc[GRUPOS, "sensibilidad"],
              "sin ellas": d.groupby("grupo", observed=True).apply(auditar, include_groups=False)["sensibilidad"]}).round(2)
""")

nb.md(r"""
La brecha sigue igual. La historia de reportes (`frec_12`, `frec_36`) ya contiene la información del lugar: son **variables sustitutas** (*proxies*). Eliminar la variable sensible no elimina la diferencia, y además quita la posibilidad de medirla. Para auditar hay que **conservar** el dato del grupo, aunque el modelo no lo use.

## 3. Lo que no se registra

Todo lo anterior supone que $y$ es la verdad, y $y$ no es «hubo una emergencia», sino «**se reportó** una emergencia». Si un municipio aislado reporta menos de lo que ocurre, la auditoría no lo ve: cuenta como acierto no avisarle.

Simulemos dos zonas con **la misma** cantidad real de emergencias. La zona A registra el 80 % y la B, el 40 %. Cada año se reparten 100 puntos de presupuesto en proporción a los reportes del año anterior, y la zona que recibe más mejora su capacidad de registrar:
""")

nb.code(r"""
rng = np.random.default_rng(0)

def simular(corregir, anios=12, casos=200):
    capacidad, presupuesto, historia = np.array([0.8, 0.4]), np.array([50.0, 50.0]), []
    for t in range(anios):
        reales = rng.poisson(casos, 2)                                     # iguales en las dos zonas
        reportes = rng.binomial(reales, capacidad)
        historia.append([*reportes, *presupuesto])
        base = reportes / capacidad if corregir else reportes              # corregir exige conocer la capacidad de registro
        presupuesto = 100 * base / base.sum()
        capacidad = np.clip(capacidad + 0.004 * (presupuesto - 50), 0.1, 0.95)
    return pd.DataFrame(historia, columns=["reportes A", "reportes B", "presupuesto A", "presupuesto B"])

fig, ax = plt.subplots(1, 3, figsize=(13, 3.5))
ciclo, corregido = simular(False), simular(True)
for a, d, cols, titulo in [(ax[0], ciclo, "reportes", "Reportes (la realidad es igual en A y B)"), (ax[1], ciclo, "presupuesto", "Presupuesto según reportes"),
                           (ax[2], corregido, "presupuesto", "Presupuesto corrigiendo el subregistro")]:
    for zona, color in [("A", "#1f77b4"), ("B", "#d62728")]:
        a.plot(d[f"{cols} {zona}"], "o-", ms=4, color=color, label=f"zona {zona}")
    a.set(xlabel="año", title=titulo)
    a.set_ylim(0, 240 if cols == "reportes" else 100)
    a.legend(fontsize=8)
fig.tight_layout()
plt.show()
print(f"Presupuesto de la zona B: año 2 = {ciclo['presupuesto B'].iloc[1]:.0f} · último año = {ciclo['presupuesto B'].iloc[-1]:.0f} · corrigiendo, último año = {corregido['presupuesto B'].iloc[-1]:.0f}")
""")

nb.md(r"""
Las dos zonas sufren lo mismo, pero la B termina con el 11 % del presupuesto. Nadie actuó de mala fe: la regla «según los datos» **amplificó** una diferencia de registro hasta volverla enorme, y cada año los datos parecieron confirmarla. Es un **ciclo de retroalimentación**, documentado en la asignación de patrullas policiales (Ensign et al., 2018). Un caso real con la misma raíz: un algoritmo de salud de Estados Unidos usaba el **gasto** médico como sustituto de la **enfermedad**, y subestimaba a los pacientes negros, en quienes se gastaba menos (Obermeyer et al., 2019).

La corrección funciona aquí porque conocemos la capacidad de registro. En la práctica hay que estimarla con otra fuente: imágenes de satélite, encuestas, prensa local, registros de salud.

¿Pasa esto en los datos reales? No podemos saberlo solo con ellos, pero sí buscar señales:
""")

nb.code(r"""
n = e.groupby("divipola").size().reindex(divipola["divipola"], fill_value=0).to_numpy()
s = divipola.assign(reportes=n).groupby("grupo", observed=True).agg(
    municipios=("reportes", "size"), mediana_reportes=("reportes", "median"), sin_ningun_reporte=("reportes", lambda x: (x == 0).sum()),
    cinco_o_menos=("reportes", lambda x: (x <= 5).mean()))
print("Reportes por municipio, 2019–2025")
s.round(2)
""")

nb.md(r"""
Los 12 municipios sin un solo reporte en siete años están **todos** en el grupo más aislado. En general, ese grupo no reporta poco (su mediana es 27, igual a la del grupo 3), así que el problema no es el aislamiento por sí solo, sino unos cuantos casos extremos. Doce territorios donde no pasó nada en siete años son posibles, pero poco creíbles. Para un modelo entrenado con estos datos son los lugares más seguros del país.

## 4. Asociación no es causalidad

Todos los modelos del curso **predicen**. Ninguno dice qué pasaría si **actuamos**. Confundir las dos cosas lleva a decisiones equivocadas.

Simulemos 1 000 municipios con un programa de capacitación que **sí funciona**: reduce las emergencias en 2 por año. El programa se ofreció sobre todo donde había más amenaza, que es lo sensato:
""")

nb.code(r"""
rng = np.random.default_rng(1)
amenaza = rng.normal(0, 1, 1000)
capacita = rng.random(1000) < 1 / (1 + np.exp(-2 * amenaza))                # más probable donde hay más amenaza
emergencias = 10 + 3 * amenaza - 2 * capacita + rng.normal(0, 1.5, 1000)    # efecto verdadero: −2

def efecto(columnas):
    X = np.column_stack([np.ones(1000), *columnas])
    return np.linalg.lstsq(X, emergencias, rcond=None)[0][1]

al_azar = rng.random(1000) < 0.5                                             # el mismo programa, asignado por sorteo
em_azar = 10 + 3 * amenaza - 2 * al_azar + rng.normal(0, 1.5, 1000)

print("Efecto verdadero:                          −2.00")
print(f"Diferencia simple entre los dos grupos:    {emergencias[capacita].mean() - emergencias[~capacita].mean():+.2f}")
print(f"Ajustando por la amenaza:                  {efecto([capacita, amenaza]):+.2f}")
print(f"Diferencia simple si se asigna por sorteo: {em_azar[al_azar].mean() - em_azar[~al_azar].mean():+.2f}")

fig, ax = plt.subplots(figsize=(6.5, 3.8))
for v, color, et in [(False, "#7f7f7f", "sin programa"), (True, "#2ca02c", "con programa")]:
    ax.scatter(amenaza[capacita == v], emergencias[capacita == v], s=8, alpha=0.5, color=color, label=et)
ax.set(xlabel="amenaza (la variable de confusión)", ylabel="emergencias por año", title="A igual amenaza, los puntos verdes están más abajo")
ax.legend()
fig.tight_layout()
plt.show()
""")

nb.md(r"""
La comparación simple dice que el programa **aumenta** las emergencias en 1,5 por año. Un informe apresurado recomendaría cancelarlo. Ocurre que la **amenaza** causa las dos cosas: que llegue el programa y que haya emergencias. Es una **variable de confusión**. Al compararlo con municipios de igual amenaza aparece el efecto verdadero, cercano a −2.

El ajuste funcionó porque medimos la variable correcta. El sorteo funciona aunque no sepamos cuál es, y por eso los experimentos aleatorios son la mejor evidencia cuando son posibles y éticos. El ejercicio 3 muestra lo que pasa cuando falta una variable.

## 5. Privacidad

Quitar los nombres **no** anonimiza. La combinación de edad, sexo y lugar suele bastar para señalar a una persona. Un registro cumple **k-anonimato** si cada combinación de esos datos la comparten al menos $k$ personas. Generamos un registro ficticio de 2 000 damnificados y medimos cuántas personas quedan expuestas según el detalle publicado:
""")

nb.code(r"""
rng = np.random.default_rng(2)
personas = pd.DataFrame({"municipio": rng.choice([f"M{i:02d}" for i in range(20)], 2000, p=(w := 1 / np.arange(1, 21)) / w.sum()),
                         "sexo": rng.choice(["F", "M"], 2000), "edad": rng.integers(0, 90, 2000)})
personas["grupo de edad"] = pd.cut(personas["edad"], [0, 18, 60, 120], right=False).astype(str)
filas = {}
for nombre, cols in {"municipio, sexo y edad": ["municipio", "sexo", "edad"], "municipio, sexo y grupo de edad": ["municipio", "sexo", "grupo de edad"],
                     "municipio y grupo de edad": ["municipio", "grupo de edad"], "solo municipio": ["municipio"]}.items():
    k = personas.groupby(cols)["sexo"].transform("size")
    filas[nombre] = {"personas únicas (k = 1)": (k == 1).mean(), "en grupos de menos de 5": (k < 5).mean(), "k mínimo": k.min()}
t = pd.DataFrame(filas).T
t.iloc[:, :2] = (t.iloc[:, :2] * 100).round(1)
print("Porcentaje de personas expuestas según lo que se publica")
t
""")

nb.md(r"""
Con la edad exacta, el 39 % de las personas es **único**: quien conozca a alguien de ese municipio, sexo y edad lo identifica. Al agrupar la edad, la cifra cae al 0,2 %. Pero el $k$ mínimo sigue siendo 1 incluso con dos columnas: en los municipios pequeños siempre queda alguien expuesto. Se publica entonces solo el total municipal, o se suprimen las celdas pequeñas.

El k-anonimato tampoco es una garantía completa. Si todas las personas de un grupo comparten el mismo dato sensible, se revela sin identificar a nadie, y siempre puede aparecer otra base de datos para cruzar.

La **privacidad diferencial** da una garantía más fuerte: el resultado publicado debe ser casi igual esté o no una persona en los datos. Para un conteo se logra sumando **ruido de Laplace** con escala $1/\varepsilon$. Un $\varepsilon$ pequeño protege más y ensucia más:
""")

nb.code(r"""
reales = personas["municipio"].value_counts()
rng = np.random.default_rng(3)
fig, ax = plt.subplots(1, 2, figsize=(12, 3.6), width_ratios=[1.6, 1])
x = np.arange(len(reales))
ax[0].bar(x - 0.3, reales, 0.3, label="real", color="#7f7f7f")
for j, (eps, color) in enumerate([(1, "#1f77b4"), (0.1, "#d62728")]):
    ax[0].bar(x + 0.3 * j, reales + rng.laplace(0, 1 / eps, len(reales)), 0.3, label=f"ε = {eps}", color=color)
ax[0].set(xlabel="municipio", ylabel="damnificados", title="Conteos publicados con ruido")
ax[0].set_xticks([])
ax[0].legend(fontsize=8)

consultas = np.arange(1, 1001)
respuestas = reales.iloc[-1] + rng.laplace(0, 1 / 0.1, 1000)
ax[1].plot(consultas, np.cumsum(respuestas) / consultas, color="#d62728")
ax[1].axhline(reales.iloc[-1], color="black", ls="--", label="valor real")
ax[1].set(xscale="log", xlabel="veces que se repite la consulta", title="Promediar respuestas deshace el ruido (ε = 0,1)")
ax[1].legend(fontsize=8)
fig.tight_layout()
plt.show()
for eps in [1, 0.1]:
    err = np.abs(rng.laplace(0, 1 / eps, (5000, len(reales)))) / reales.to_numpy()
    print(f"ε = {eps}: error relativo típico = {np.median(err[:, 0]):.1%} en el municipio más grande ({reales.iloc[0]}) y {np.median(err[:, -1]):.0%} en el más pequeño ({reales.iloc[-1]})")
""")

nb.md(r"""
Con $\varepsilon = 1$ el error es pequeño en todas partes. Con $\varepsilon = 0{,}1$ sigue siendo del 1 % en el municipio grande, pero llega al 24 % en el más pequeño. Es otra vez un problema de equidad: **la protección les cuesta más precisión a los pequeños**. La figura de la derecha muestra por qué existe un «presupuesto de privacidad»: cada consulta gasta un poco, y quien pueda repetirla sin límite recupera el valor real.

En Colombia, los datos personales están protegidos por la **Ley 1581 de 2012**. Exige autorización y una finalidad informada, y trata como sensibles los datos de salud, el origen étnico y los datos biométricos, entre otros. Enviar un registro de damnificados a un servicio externo de IA también es un tratamiento de datos.

## 6. La ficha del modelo

Una **ficha de modelo** (*model card*; Mitchell et al., 2019) es una página que acompaña al modelo y dice para qué sirve, para qué no y con quién falla. La del nuestro:

| Campo | Contenido |
| --- | --- |
| **Modelo** | Regresión logística, 9 variables, entrenada con 2020–2024 |
| **Qué predice** | La probabilidad de que un municipio **reporte** al menos una emergencia en el mes |
| **Uso previsto** | Docencia; como mucho, apoyo para priorizar llamadas de seguimiento |
| **Usos no previstos** | Asignar presupuesto, declarar calamidades, concluir que un municipio está a salvo |
| **Datos** | Reportes de la UNGRD 2019–2025, incompletos por subregistro |
| **Desempeño** | AUC de 0,74 en 2025; con umbral de 0,25, sensibilidad de 0,65 y precisión de 0,42 |
| **Grupos** | Avisa menos en los municipios muy cercanos entre sí (sensibilidad de 0,56); los 12 municipios sin reportes son los más inciertos, no los más seguros |
| **Caduca** | Reentrenar cada año; cambió el nivel general de reportes en 2024 |
| **Responsable** | Una persona con nombre y un canal para reclamar |

:::{tip} Antes de poner un modelo en uso
1. **Problema.** ¿Qué decisión cambia? ¿Qué pasa si no se usa ningún modelo?
2. **Datos.** ¿Quién falta? ¿La variable objetivo mide lo que importa o un sustituto?
3. **Modelo.** ¿Le gana a una regla sencilla? ¿Hubo fuga de información?
4. **Evaluación.** ¿Cómo le va en cada grupo, en el peor año y con datos de otro lugar?
5. **Uso.** ¿Quién puede corregir al modelo? ¿Puede un afectado reclamar y entender la razón?
6. **Después.** ¿Quién vigila que siga funcionando? ¿Cuándo se apaga?
:::

## 7. Ejercicios
""")

nb.ejercicio(1, r"""
Repita la auditoría de la sección 1 por **departamento**. ¿En cuáles la sensibilidad es menor de 0,5? Incluya solo los departamentos con al menos 30 meses-municipio con reporte en 2025. ¿Por qué hace falta ese mínimo?
""")
nb.solucion(r"""
d = prueba.merge(divipola[["divipola", "departamento_dane"]], on="divipola")
pos = d[d["y"] == 1].groupby("departamento_dane")["alerta"].agg(casos="size", sensibilidad="mean")
pos = pos[pos["casos"] >= 30].sort_values("sensibilidad")
print(pos[pos["sensibilidad"] < 0.5].round(2))
print(f"\n{(pos['sensibilidad'] < 0.5).sum()} de {len(pos)} departamentos con suficientes casos")
# Boyacá y Santander aportan 126 de los 281 municipios del grupo 1, el peor servido en la sección 1.
# Con pocos casos la sensibilidad es casi azar: con 4 casos, un solo acierto la mueve 25 puntos.
""")

nb.ejercicio(2, r"""
En la simulación de la sección 3, la corrección usa la capacidad de registro **exacta**, que en la vida real se estima. ¿Qué pasa si se cree que la zona B registra el 60 % cuando al comienzo registra el 40 %? Modifique la corrección para usar valores fijos de 0,8 y 0,6.
""")
nb.solucion(r"""
rng = np.random.default_rng(0)
capacidad, presupuesto = np.array([0.8, 0.4]), np.array([50.0, 50.0])
for t in range(12):
    reportes = rng.binomial(rng.poisson(200, 2), capacidad)
    base = reportes / np.array([0.8, 0.6])
    presupuesto = 100 * base / base.sum()
    capacidad = np.clip(capacidad + 0.004 * (presupuesto - 50), 0.1, 0.95)
print(f"Presupuesto de la zona B en el último año: {presupuesto[1]:.0f} de 100")
# Una corrección a medias no detiene el ciclo: la zona B termina casi tan mal como sin corregir (11).
# El error inicial se amplifica cada año. Por eso conviene poner un piso de presupuesto que no dependa de los datos.
""")

nb.ejercicio(3, r"""
Agregue a la simulación causal una segunda variable de confusión que **no se midió** (por ejemplo, la capacidad de la alcaldía, que aumenta la probabilidad de tener el programa y reduce las emergencias). ¿Qué estima ahora el ajuste por amenaza?
""")
nb.solucion(r"""
rng = np.random.default_rng(1)
amenaza, gestion = rng.normal(0, 1, (2, 1000))
capacita = rng.random(1000) < 1 / (1 + np.exp(-2 * amenaza - 2 * gestion))
emergencias = 10 + 3 * amenaza - 2 * gestion - 2 * capacita + rng.normal(0, 1.5, 1000)
print(f"Ajustando solo por amenaza:     {efecto([capacita, amenaza]):+.2f}  (verdadero: −2.00)")
print(f"Ajustando por las dos:          {efecto([capacita, amenaza, gestion]):+.2f}")
# El programa parece mejor de lo que es: se le atribuye el mérito de las alcaldías bien gestionadas.
# Ninguna prueba sobre los datos avisa de la variable que falta. Hay que conocer el problema.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Cómo se comprueba |
| --- | --- | --- |
| auditoría por grupos | el promedio esconde a quién le falla | métricas por grupo |
| equidad | varias definiciones razonables, incompatibles entre sí | elegir una y decirlo |
| variables sustitutas | quitar la variable sensible no quita el sesgo | repetir la auditoría sin ella |
| subregistro | lo que no se reporta parece que no existe | comparar con otra fuente |
| retroalimentación | el modelo cambia los datos con los que se reentrena | simular el ciclo |
| confusión | predecir no es saber qué pasa si se actúa | ajuste, o mejor, sorteo |
| privacidad | sin nombres no es anónimo | k-anonimato, ruido de Laplace |
| ficha del modelo | límites por escrito y alguien responsable | seis preguntas |

Si algo queda de los diez cuadernos, que sea el hábito: una línea base, una prueba honesta en el futuro, el error con su incertidumbre, y la pregunta de a quién afecta.

Los dos que siguen llevan esto a la práctica. **Siguiente:** [11 Claude y la API de Anthropic](11-claude-api.ipynb).

## Fuentes

- Barocas, S., Hardt, M. y Narayanan, A. (2023). *Fairness and Machine Learning*. MIT Press. <https://fairmlbook.org/>
- Suresh, H. y Guttag, J. (2021). A framework for understanding sources of harm throughout the machine learning life cycle. *EAAMO '21*. <https://arxiv.org/abs/1901.10002>
- Obermeyer, Z., Powers, B., Vogeli, C. y Mullainathan, S. (2019). Dissecting racial bias in an algorithm used to manage the health of populations. *Science*, 366(6464), 447–453. <https://doi.org/10.1126/science.aax2342>
- Kleinberg, J., Mullainathan, S. y Raghavan, M. (2016). Inherent trade-offs in the fair determination of risk scores. <https://arxiv.org/abs/1609.05807>
- Chouldechova, A. (2017). Fair prediction with disparate impact. *Big Data*, 5(2), 153–163. <https://arxiv.org/abs/1703.00056>
- Ensign, D. et al. (2018). Runaway feedback loops in predictive policing. *FAT\* 2018*. <https://arxiv.org/abs/1706.09847>
- Hernán, M. A. y Robins, J. M. (2020). *Causal Inference: What If*. Chapman & Hall/CRC. <https://miguelhernan.org/whatifbook>
- Dwork, C. y Roth, A. (2014). The algorithmic foundations of differential privacy. *Foundations and Trends in Theoretical Computer Science*, 9(3–4), 211–407. <https://doi.org/10.1561/0400000042>
- Mitchell, M. et al. (2019). Model cards for model reporting. *FAT\* '19*. <https://arxiv.org/abs/1810.03993>
- UNESCO (2021). *Recomendación sobre la ética de la inteligencia artificial*. <https://www.unesco.org/es/artificial-intelligence/recommendation-ethics>
- República de Colombia. *Ley 1581 de 2012*, de protección de datos personales. DNP (2025). *CONPES 4144, Política Nacional de Inteligencia Artificial*.
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`). NOAA. *ONI*.
""")

if __name__ == "__main__":
    guardar(nb)
