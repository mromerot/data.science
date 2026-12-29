from comun import Cuaderno, guardar, interactivo, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/12-modelo-produccion.ipynb", "Llevar un modelo a producción: API, tablero y vigilancia")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- empaquetar un modelo con su preprocesamiento, su versión y su ficha;
- evitar que el servicio calcule las variables de otra manera que el entrenamiento;
- publicar el modelo como una **API** que valida lo que recibe, y probarla sin abrir un servidor;
- elegir entre un tablero con servidor (Streamlit) y uno estático (HTML);
- registrar cada predicción y **vigilar** los datos y el error;
- decidir cuándo reentrenar, con una regla escrita de antemano.
:::

Un modelo en un cuaderno le sirve a quien abre el cuaderno. **Llevarlo a producción** es dejarlo donde otras personas y programas puedan usarlo, y seguir comprobando que funciona. El algoritmo es una parte pequeña de ese trabajo:
""")
interactivo(nb, "produccion")
nb.md(r"""
**El caso.** Retomamos el pronóstico del [cuaderno 01](01-supervisado-evaluacion.ipynb): cuántas emergencias reportará cada departamento el mes siguiente. Para probar la vigilancia de forma realista viajamos en el tiempo: el modelo se entrena con datos **hasta diciembre de 2023** y se pone en uso en enero de 2024, sin saber lo que viene.

## 1. Una sola función para las variables

El error más frecuente al publicar un modelo es calcular las variables de una forma en el entrenamiento y de otra en el servicio. No da ningún mensaje: solo predice mal. Para evitarlo, el cálculo vive en **un módulo** que usan los dos.
""")
nb.code(CARGAR_UNGRD + r"""
import sys
if "google.colab" in sys.modules:
    %pip install -q fastapi httpx2 streamlit

import json, os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("servicio", exist_ok=True)
AZUL, NARANJA, GRIS = "#1a6fa3", "#c8811a", "#8a949f"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left"})
""")
nb.code(r"""
%%writefile servicio/variables.py
'''Variables del modelo. Las usan el entrenamiento y el servicio: no las calcule en otro lugar.'''
import numpy as np
import pandas as pd

COLUMNAS = ["y_1", "y_12", "y_m3", "y_m12", "mes_sen", "mes_cos", "oni"]

def variables(reportes, mes, oni):
    '''reportes: los 12 meses anteriores a `mes`, del más antiguo al más reciente. oni: el índice de dos meses antes.'''
    if len(reportes) != 12:
        raise ValueError("Se necesitan exactamente 12 meses de reportes")
    y, m = np.log1p(np.asarray(reportes, dtype=float)), pd.Timestamp(mes).month
    return {"y_1": y[-1], "y_12": y[0], "y_m3": y[-3:].mean(), "y_m12": y.mean(),
            "mes_sen": np.sin(2 * np.pi * m / 12), "mes_cos": np.cos(2 * np.pi * m / 12), "oni": oni}
""")
nb.code(r"""
sys.path.insert(0, "servicio")
from variables import variables, COLUMNAS

e = ungrd.cargar_emergencias()
e = e[(e["departamento"] != "PERU") & (e["fecha"].dt.year <= 2025)]
meses = pd.date_range("2019-01-01", "2025-12-01", freq="MS")
conteo = (e.groupby(["departamento", e["fecha"].dt.to_period("M").dt.to_timestamp()]).size()
            .unstack(fill_value=0).reindex(columns=meses, fill_value=0))
oni = ungrd.cargar_oni().set_index("fecha")["oni"]

filas = [{"departamento": dep, "mes": mes, "reportes": serie[mes],
          **variables(serie.iloc[i - 12:i], mes, oni[mes - pd.DateOffset(months=2)])}
         for dep, serie in conteo.iterrows() for i, mes in enumerate(meses) if i >= 12]
d = pd.DataFrame(filas)
d["y"] = np.log1p(d["reportes"])
entrena, futuro = d[d["mes"] < "2024-01-01"], d[d["mes"] >= "2024-01-01"].copy()
print(f"{len(entrena):,} filas para entrenar (hasta 2023) y {len(futuro):,} que el modelo no conoce (2024 y 2025)")
""")
nb.md(r"""
## 2. Empaquetar el modelo

Se guarda **todo** lo necesario para predecir, preprocesamiento incluido, en un solo objeto. Junto a él va una **ficha** que responde las preguntas que alguien hará dentro de un año: con qué datos se entrenó, qué tan bueno era y con qué versiones.

Antes de guardar, la prueba honesta: entrenar hasta 2022 y medir en 2023, contra la línea base del promedio de 12 meses. De esos errores sale también un **intervalo** para cada pronóstico.
""")
nb.code(r"""
import hashlib, joblib, sklearn
from sklearn.linear_model import Ridge
from sklearn.metrics import root_mean_squared_error as rmse
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def entrenar(datos):
    return make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(datos[COLUMNAS], datos["y"])

ensayo, valida = entrena[entrena["mes"] < "2023-01-01"], entrena[entrena["mes"] >= "2023-01-01"]
errores = valida["y"] - entrenar(ensayo).predict(valida[COLUMNAS])
modelo = entrenar(entrena)
joblib.dump(modelo, "servicio/modelo-v1.joblib")

ficha = {
    "version": "1", "entrenado_hasta": "2023-12", "filas": len(entrena),
    "rmse_2023": round(float(np.sqrt((errores**2).mean())), 3), "rmse_base_2023": round(rmse(valida["y"], valida["y_m12"]), 3),
    "error_p10_p90": [round(float(q), 3) for q in errores.quantile([0.1, 0.9])],
    "oni_visto": [float(entrena["oni"].min()), float(entrena["oni"].max())],
    "departamentos": sorted(entrena["departamento"].unique()),
    "scikit_learn": sklearn.__version__,
    "sha256": hashlib.sha256(open("servicio/modelo-v1.joblib", "rb").read()).hexdigest(),
}
json.dump(ficha, open("servicio/modelo-v1.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in ficha.items() if k != "departamentos"}, indent=1))
print("tamaño del modelo:", os.path.getsize("servicio/modelo-v1.joblib"), "bytes")
""")
nb.md(r"""
Las medidas están en la escala $\log(1 + \text{reportes})$ del cuaderno 01.

:::{warning} Un archivo `.joblib` puede ejecutar código
Abrirlo equivale a correr un programa. Cargue solo archivos suyos o de una fuente confiable, y compare la huella `sha256` con la de la ficha. Además, use la **misma versión** de scikit-learn: con otra, el archivo puede no abrir o dar resultados distintos.
:::

## 3. Una API con FastAPI

La API recibe un mensaje JSON, comprueba que tenga sentido, predice, **registra** y responde. La validación se escribe con tipos: si alguien envía 11 meses o un número negativo, FastAPI contesta con un error claro y el modelo ni se entera.
""")
nb.code(r"""
%%writefile servicio/app.py
import hashlib, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

import joblib, numpy as np, pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from variables import COLUMNAS, variables

AQUI = Path(__file__).parent
FICHA = json.loads((AQUI / "modelo-v1.json").read_text())
if hashlib.sha256((AQUI / "modelo-v1.joblib").read_bytes()).hexdigest() != FICHA["sha256"]:
    raise RuntimeError("El modelo no corresponde a su ficha")
MODELO = joblib.load(AQUI / "modelo-v1.joblib")              # se carga una vez, al arrancar

def base():
    con = sqlite3.connect(AQUI / "registro.db")
    con.execute("CREATE TABLE IF NOT EXISTS registro (hora TEXT, version TEXT, departamento TEXT, mes TEXT, entrada TEXT, pronostico REAL)")
    return con

class Peticion(BaseModel):
    departamento: str
    mes: str = Field(pattern=r"^20\d{2}-(0[1-9]|1[0-2])$", description="Mes por pronosticar, por ejemplo 2024-01")
    reportes: list[Annotated[int, Field(ge=0, le=5000)]] = Field(min_length=12, max_length=12, description="Los 12 meses anteriores, del más antiguo al más reciente")
    oni: float = Field(ge=-4, le=4, description="Índice ONI de dos meses antes")

app = FastAPI(title="Pronóstico de emergencias")

@app.get("/salud")
def salud():
    return {"estado": "bien", "version": FICHA["version"], "entrenado_hasta": FICHA["entrenado_hasta"]}

@app.post("/pronostico")
def pronostico(p: Peticion):
    if p.departamento not in FICHA["departamentos"]:
        raise HTTPException(404, f"Departamento desconocido: {p.departamento}")
    fila = variables(p.reportes, p.mes + "-01", p.oni)
    y = float(MODELO.predict(pd.DataFrame([fila])[COLUMNAS])[0])
    centro, bajo, alto = (max(0.0, float(np.expm1(y + q))) for q in (0, *FICHA["error_p10_p90"]))
    avisos = []
    if not FICHA["oni_visto"][0] <= p.oni <= FICHA["oni_visto"][1]:
        avisos.append("El ONI está fuera del rango con el que se entrenó el modelo")
    con = base()
    with con:
        con.execute("INSERT INTO registro VALUES (?, ?, ?, ?, ?, ?)", (datetime.now(timezone.utc).isoformat(), FICHA["version"],
                    p.departamento, p.mes, json.dumps(fila), centro))
    con.close()
    return {"pronostico": round(centro, 1), "intervalo_80": [round(bajo, 1), round(alto, 1)], "version": FICHA["version"], "avisos": avisos}
""")
nb.md(r"""
### Probarla sin abrir un servidor

`TestClient` le habla a la aplicación como lo haría un navegador, dentro del mismo programa. Pruebe el caso bueno y, sobre todo, los malos:
""")
nb.code(r"""
from fastapi.testclient import TestClient
import app as servicio

api = TestClient(servicio.app)
print("salud:", api.get("/salud").json())

buena = {"departamento": "HUILA", "mes": "2024-01", "reportes": conteo.loc["HUILA", "2023-01-01":"2023-12-01"].tolist(),
         "oni": float(oni["2023-11-01"])}
print("\npetición: ", json.dumps(buena))
print("respuesta:", api.post("/pronostico", json=buena).json())

malas = {"11 meses": buena | {"reportes": buena["reportes"][1:]}, "un número negativo": buena | {"reportes": [-5] + buena["reportes"][1:]},
         "mes imposible": buena | {"mes": "2024-13"}, "departamento desconocido": buena | {"departamento": "ATLANTIDA"}}
print()
for nombre, p in malas.items():
    r = api.post("/pronostico", json=p)
    detalle = r.json()["detail"]
    print(f"{nombre:26s} → {r.status_code}  {detalle if isinstance(detalle, str) else detalle[0]['msg']}")
""")
nb.md(r"""
Las cuatro peticiones malas se rechazan con un código y una explicación. La buena trae algo más que un número: un **intervalo**, la **versión** que respondió y un **aviso**. El ONI de 1,9 es mayor que todos los que vio el modelo (hasta 1,74), así que está extrapolando. Recuerde ese aviso: vuelve en la sección 5.

### La prueba que más importa

¿El servicio calcula lo mismo que el entrenamiento? Se comprueba con 100 filas al azar, enviadas como lo haría un usuario:
""")
nb.code(r"""
iguales = []
for _, f in futuro.sample(100, random_state=0).iterrows():
    i = meses.get_loc(f["mes"])
    r = api.post("/pronostico", json={"departamento": f["departamento"], "mes": f"{f['mes']:%Y-%m}",
                 "reportes": conteo.loc[f["departamento"]].iloc[i - 12:i].tolist(), "oni": float(f["oni"])}).json()
    directo = np.expm1(modelo.predict(f[COLUMNAS].to_frame().T.astype(float))[0])
    iguales.append(abs(r["pronostico"] - max(0, directo)) <= 0.051)
print(f"servicio y entrenamiento coinciden en {sum(iguales)} de {len(iguales)} casos")
""")
nb.md(r"""
### Publicarla

En su computador, la API se abre con `uvicorn` y queda documentada sola en `http://localhost:8000/docs`:

```bash
cd servicio
uvicorn app:app --reload
```

Para que funcione igual en otra máquina se empaqueta en un [contenedor de Docker](../docker/03-docker-en-ciencia-de-datos.md):

```dockerfile
FROM python:3.13-slim
RUN useradd --create-home --uid 1000 servicio
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=servicio:servicio variables.py app.py modelo-v1.joblib modelo-v1.json ./
RUN chown servicio:servicio /app
USER servicio
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

En `requirements.txt` fije las versiones exactas, en especial la de scikit-learn. Antes de abrirla a internet faltan tres cosas que este ejemplo no trae: **autenticación**, **HTTPS** y un **límite de peticiones**. Y el registro debe ir a una base de datos externa, porque lo que se escribe dentro de un contenedor se pierde al reemplazarlo.

## 4. Un tablero para las personas

La API es para programas. Para las personas se hace un tablero, y hay dos caminos:

| | **Con servidor** (Streamlit) | **Estático** (HTML y JavaScript) |
| --- | --- | --- |
| Qué es | Un programa de Python siempre encendido | Un archivo con los datos ya resumidos |
| Sirve para | Usar un modelo, consultar datos grandes o privados | Mostrar datos públicos con filtros |
| Costo de publicarlo | Un servidor que alguien mantiene | GitHub Pages, gratis |
| Se daña cuando… | se cae el servidor o cambia una librería | casi nunca |

Este es estático. Los 39 224 reportes se resumieron por departamento, tipo y mes, y el navegador hace el resto:
""")
interactivo(nb, "tablero-emergencias")
nb.md(r"""
Las decisiones de diseño cuentan tanto como el código: tres cifras arriba, un solo color para lo que se mira y gris para comparar, los filtros en una fila, una tabla con los datos y una nota sobre lo que las cifras **no** dicen.

Con servidor, el tablero puede usar el modelo. En Streamlit bastan unas líneas:
""")
nb.code(r"""
%%writefile servicio/tablero.py
import json
from pathlib import Path
import joblib, numpy as np, pandas as pd, streamlit as st
from variables import COLUMNAS, variables

AQUI = Path(__file__).parent

@st.cache_resource
def cargar():
    return joblib.load(AQUI / "modelo-v1.joblib"), json.loads((AQUI / "modelo-v1.json").read_text())

modelo, ficha = cargar()
st.title("¿Cuántas emergencias esperar el próximo mes?")
dep = st.selectbox("Departamento", ficha["departamentos"])
promedio = st.slider("Reportes por mes en el último año", 0, 200, 10)
ultimo = st.slider("Reportes del último mes", 0, 400, 10)
oni = st.slider("Índice ONI", -2.5, 2.5, 0.0, 0.1, help="Más de 0,5: El Niño. Menos de −0,5: La Niña")

y = float(modelo.predict(pd.DataFrame([variables([promedio] * 11 + [ultimo], "2024-01-01", oni)])[COLUMNAS])[0])
bajo, alto = (max(0, np.expm1(y + q)) for q in ficha["error_p10_p90"])
st.metric(f"Pronóstico para {dep.title()}", f"{np.expm1(y):.0f} reportes", f"entre {bajo:.0f} y {alto:.0f}", delta_color="off")
st.caption(f"Modelo {ficha['version']}, entrenado hasta {ficha['entrenado_hasta']}. Intervalo del 80 %.")
""")
nb.md(r"""
Se abre con `streamlit run servicio/tablero.py`. También se puede **probar** sin navegador, lo que permite revisarlo automáticamente antes de publicar cada cambio:
""")
nb.code(r"""
import logging
logging.disable(logging.WARNING)
from streamlit.testing.v1 import AppTest

t = AppTest.from_file(os.path.abspath("servicio/tablero.py"), default_timeout=30).run()
print("errores:", len(t.exception), "·", t.metric[0].label, "→", t.metric[0].value, "·", t.metric[0].delta)
t.slider[2].set_value(2.0).run()
print("con El Niño fuerte (ONI = 2,0) →", t.metric[0].value, "·", t.metric[0].delta)
""")
nb.md(r"""
## 5. Vigilar

Es enero de 2024 y el modelo está en uso. Cada mes llegan datos nuevos, y un mes después se sabe cuántos reportes hubo de verdad. Reproducimos los dos años:
""")
nb.code(r"""
futuro["pred"] = modelo.predict(futuro[COLUMNAS])
por_mes = futuro.groupby("mes").apply(lambda g: pd.Series({
    "real": g["reportes"].sum(), "pronosticado": np.expm1(g["pred"]).sum(),
    "error": rmse(g["y"], g["pred"]), "error base": rmse(g["y"], g["y_m12"])}), include_groups=False)

fig, ax = plt.subplots(figsize=(9, 3.8))
ax.plot(por_mes.index, por_mes["real"], color=AZUL, lw=2.5)
ax.plot(por_mes.index, por_mes["pronosticado"], color=NARANJA, lw=2, ls="--")
ax.annotate("reportes reales", (por_mes.index[0], por_mes["real"].iloc[0]), xytext=(10, 0), textcoords="offset points", color="black")
ax.annotate("pronóstico", (por_mes.index[7], por_mes["pronosticado"].iloc[7]), xytext=(-10, -24), textcoords="offset points", color="black")
ax.set(title="En su primer mes de uso, el modelo esperaba una quinta parte de los reportes que hubo", ylim=(0, None), ylabel="reportes en el país")
plt.show()

anual = futuro.groupby(futuro["mes"].dt.year).apply(lambda g: pd.Series({
    "error del modelo": rmse(g["y"], g["pred"]), "error de la línea base": rmse(g["y"], g["y_m12"]),
    "% dentro del intervalo de 80 %": 100 * (g["y"] - g["pred"]).between(*ficha["error_p10_p90"]).mean()}))
print("en la validación de 2023: modelo", ficha["rmse_2023"], "· línea base", ficha["rmse_base_2023"])
anual.round(2)
""")
nb.md(r"""
El modelo falló justo cuando más falta hacía. En enero de 2024, con El Niño y una temporada seca intensa, hubo 2227 reportes y se esperaban cerca de 400. En todo 2024 el error subió a 0,91, y el intervalo «del 80 %» contuvo solo el 72 % de los casos.

El tablero de Streamlit ya daba una pista: con un ONI de 2,0 el pronóstico **no subía**. Entre 2020 y 2023 hubo casi tres años de La Niña y un solo comienzo de El Niño, así que el modelo no tuvo de dónde aprender lo que pasa con un evento fuerte. El aviso de la API, «el ONI está fuera del rango», era correcto.

Aun así, el modelo le ganó a la línea base en los dos años. Son dos preguntas distintas: si **falla** y si **hay algo mejor**.

### ¿Se podía ver en los datos de entrada?

La vigilancia de datos compara lo que llega con lo que se usó para entrenar. Es atractiva porque no espera a conocer la respuesta. Una medida común es el **PSI** (*population stability index*), y la regla que se repite es «más de 0,25 es un cambio importante». Antes de creerla, veamos cuánto vale cuando **no** hay ningún cambio:
""")
nb.code(r"""
def psi(referencia, nuevos, grupos=10):
    '''Índice de estabilidad: 0 si las dos distribuciones son iguales; crece con la distancia.'''
    cortes = np.unique(np.quantile(referencia, np.linspace(0, 1, grupos + 1)))[1:-1]
    def partes(v):
        return np.clip(np.bincount(np.searchsorted(cortes, v), minlength=len(cortes) + 1) / len(v), 1e-3, None)
    p, q = partes(referencia), partes(nuevos)
    return float(((q - p) * np.log(q / p)).sum())

ref = entrena["y_1"].to_numpy()
rng = np.random.default_rng(0)
azar = [psi(ref, rng.choice(ref, 33)) for _ in range(5000)]         # 33 departamentos de la misma distribución: sin cambio
umbral = np.quantile(azar, 0.99)
por_mes["psi"] = futuro.groupby("mes")["y_1"].apply(lambda v: psi(ref, v.to_numpy()))
print(f"PSI cuando NO hay cambio: mediana {np.median(azar):.2f}, percentil 99 {umbral:.2f}")
print(f"meses sin cambio que pasarían de 0,25, la regla habitual: {np.mean(np.array(azar) > 0.25):.0%}")
""")
nb.md(r"""
Con 33 datos por mes, la regla del 0,25 daría una alarma falsa más de la mitad de las veces. El umbral depende del tamaño de la muestra, y se calcula simulando, como en el [cuaderno 07.1](../python/07-1-inferencia.ipynb). Aquí usamos el percentil 99. Para el error, el límite es 1,25 veces el de la validación:
""")
nb.code(r"""
limite_error = 1.25 * ficha["rmse_2023"]
fig, ejes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
for ax, col, limite, titulo in [(ejes[0], "error", limite_error, "Error del pronóstico: avisa desde el primer mes"),
                                (ejes[1], "psi", umbral, "Cambio en los datos de entrada (PSI de y_1): avisa un mes después")]:
    alto = por_mes[col] > limite
    ax.bar(por_mes.index, por_mes[col], width=22, color=np.where(alto, NARANJA, AZUL))
    ax.axhline(limite, color="black", ls="--", lw=1)
    ax.text(por_mes.index[-1] + pd.Timedelta(days=20), limite, "límite", va="bottom", ha="right")
    ax.set_title(titulo)
fig.tight_layout()
plt.show()
print("alarmas por error:", [f"{m:%Y-%m}" for m in por_mes.index[por_mes["error"] > limite_error]])
print("alarmas por datos:", [f"{m:%Y-%m}" for m in por_mes.index[por_mes["psi"] > umbral]])
""")
nb.md(r"""
Las dos alarmas se complementan:

- La del **error** suena en enero de 2024, pero solo se puede calcular cuando termina el mes y llegan los datos reales.
- La de los **datos** suena en febrero, porque la variable que vigila es el reporte del mes **anterior**. También suena en febrero y marzo de 2025, cuando el error fue normal. Un cambio en los datos no siempre daña el modelo.

Una alarma es el comienzo de una revisión, no una orden de reentrenar. Primero se descarta lo simple: un archivo incompleto, una columna que cambió de nombre, un departamento que dejó de reportar.

## 6. ¿Reentrenar?

Comparemos el modelo de 2023, sin tocar, con uno que se reentrena cada mes con todo lo ocurrido hasta entonces:
""")
nb.code(r"""
futuro["pred_mensual"] = np.nan
for mes in futuro["mes"].unique():                                    # cada mes se entrena solo con el pasado
    aqui = futuro["mes"] == mes
    futuro.loc[aqui, "pred_mensual"] = entrenar(d[d["mes"] < mes]).predict(futuro.loc[aqui, COLUMNAS])

comparacion = futuro.groupby(futuro["mes"].dt.year).apply(lambda g: pd.Series({
    "línea base": rmse(g["y"], g["y_m12"]), "modelo de 2023, sin tocar": rmse(g["y"], g["pred"]),
    "reentrenado cada mes": rmse(g["y"], g["pred_mensual"])}))
comparacion.round(3)
""")
nb.md(r"""
Reentrenar ayudó en 2024 (de 0,91 a 0,85) y no cambió nada en 2025. No es una cura: en enero de 2024 el modelo reentrenado habría fallado igual, porque lo que pasó no estaba en el pasado. Contra eso sirven mejor las variables que anuncian el cambio, como los pronósticos de lluvia y del ONI, y un aviso que le diga a la persona «este mes no confíe en mí».

Escriba la regla **antes** de necesitarla. Por ejemplo:

| Situación | Acción | Quién |
| --- | --- | --- |
| Una alarma de datos | Revisar la fuente antes de publicar el pronóstico | Analista |
| Dos meses seguidos con error sobre el límite | Reentrenar y comparar con la versión en uso | Analista |
| La versión nueva gana en la prueba honesta | Publicarla y conservar la anterior para volver atrás | Responsable del modelo |
| Seis meses sin ganarle a la línea base | Retirar el modelo y usar la línea base | Responsable del modelo |

## 7. Ejercicios
""")

nb.ejercicio(1, r"""
Agregue a la API una ruta `GET /pronosticos/{departamento}` que devuelva los últimos cinco registros de ese departamento, y pruébela con `TestClient`.
""")
nb.solucion(r"""
@servicio.app.get("/pronosticos/{departamento}")
def ultimos(departamento: str):
    con = servicio.base()
    filas = con.execute("SELECT mes, pronostico, version FROM registro WHERE departamento = ? ORDER BY hora DESC LIMIT 5", (departamento,)).fetchall()
    con.close()
    return [{"mes": m, "pronostico": round(p, 1), "version": v} for m, p, v in filas]

print(api.get("/pronosticos/HUILA").json())
""")
nb.ejercicio(2, r"""
El registro guarda las entradas de cada petición. Léalo con `pandas` y calcule cuántas predicciones hay y el promedio de `y_1`. ¿Para qué serviría en la vigilancia?
""")
nb.solucion(r"""
con = servicio.base()
reg = pd.read_sql("SELECT * FROM registro", con)
con.close()
entradas = pd.json_normalize(reg["entrada"].map(json.loads))
print(len(reg), "predicciones · promedio de y_1:", round(entradas["y_1"].mean(), 2), "· en el entrenamiento:", round(entrena["y_1"].mean(), 2))
# Con las entradas registradas se calcula el PSI de lo que el servicio recibió de verdad, no de lo que se cree que recibió.
""")
nb.ejercicio(3, r"""
¿En qué departamentos falló más el modelo en 2024? Calcule el RMSE por departamento y compárelo con la línea base.
""")
nb.solucion(r"""
g24 = futuro[futuro["mes"].dt.year == 2024].groupby("departamento").apply(lambda g: pd.Series({
    "modelo": rmse(g["y"], g["pred"]), "base": rmse(g["y"], g["y_m12"])}), include_groups=False)
print(g24.sort_values("modelo", ascending=False).head(6).round(2))
print("\ndepartamentos donde la línea base gana:", int((g24["base"] < g24["modelo"]).sum()), "de", len(g24))
""")
nb.ejercicio(4, r"""
**Reto.** Suponga que cada alarma cuesta un día de trabajo. Cambie el límite del error de 1,25 a 1,1 y a 1,5 veces el RMSE de 2023. ¿Cuántas alarmas habría en cada caso, y cuáles se perderían?
""")
nb.solucion(r"""
for k in (1.1, 1.25, 1.5):
    m = por_mes.index[por_mes["error"] > k * ficha["rmse_2023"]]
    print(f"límite {k}: {len(m)} alarmas: {', '.join(f'{x:%Y-%m}' for x in m)}")
""")
nb.md(r"""
## Resumen

| Pieza | Qué evita |
| --- | --- |
| Un módulo de variables compartido | Que el servicio y el entrenamiento calculen distinto |
| Modelo y ficha con versión y huella | No saber qué modelo respondió |
| Validación de la entrada | Pronósticos sobre datos imposibles |
| Registro de peticiones | No poder explicar ni evaluar después |
| Error y datos vigilados | Descubrir la falla por una queja |
| Línea base siempre activa | Mantener un modelo que ya no aporta |
| Regla de reentrenamiento escrita | Decidir con afán |

**Anterior:** [11 Claude y la API de Anthropic](11-claude-api.ipynb).

## Fuentes

- Sculley, D. et al. (2015). Hidden Technical Debt in Machine Learning Systems. *NeurIPS*. <https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems>
- Breck, E. et al. (2017). The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction. *IEEE Big Data*. <https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/>
- FastAPI. *Documentation*. <https://fastapi.tiangolo.com/>
- Streamlit. *App testing*. <https://docs.streamlit.io/develop/concepts/app-testing>
- scikit-learn. *Model persistence*. <https://scikit-learn.org/stable/model_persistence.html>
- UNGRD. *Emergencias UNGRD*. Datos Abiertos Colombia. NOAA. *Oceanic Niño Index*.
""")

if __name__ == "__main__":
    guardar(nb)
