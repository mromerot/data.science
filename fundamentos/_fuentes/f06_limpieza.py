from comun import Cuaderno, ayuda_colab, interactivo, guardar

nb = Cuaderno("fundamentos/06-limpieza-datos.ipynb", "Limpieza de datos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- describir la calidad de un conjunto de datos con seis dimensiones (completitud, validez, consistencia, unicidad, exactitud y actualidad);
- perfilar una tabla nueva para encontrar sus problemas antes de analizarla;
- armonizar varias fuentes con columnas y categorías distintas en una sola tabla;
- detectar faltantes disfrazados, números escritos como texto, códigos inválidos, duplicados y valores atípicos;
- escribir reglas de validación y una bitácora que deje constancia de cada decisión.
:::

La limpieza ocupa buena parte del tiempo de un análisis, y no es un trámite: cada decisión (qué es un faltante, qué dos categorías son la misma, qué valor es un error) cambia los resultados. Por eso se hace con tres principios:

1. **Nunca se modifica el dato crudo.** Se guarda tal como llegó y la limpieza produce una copia nueva.
2. **Todo paso es código.** Nada de corregir a mano en una hoja de cálculo: así se puede repetir y revisar.
3. **Toda decisión queda escrita**, con cuántos registros afectó.

Las operaciones básicas de pandas (tipos, faltantes, texto) están en el cuaderno [04 de la sección Python](../python/04-pandas-leer-limpiar.ipynb). Aquí se trata el **método**, con un caso real: unir los reportes de emergencias de la UNGRD de 2019 a 2025, que vienen en tres conjuntos distintos de datos.gov.co.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Las dimensiones de la calidad

| Dimensión | Pregunta | Ejemplo en los reportes de emergencias |
| --- | --- | --- |
| **Completitud** | ¿Están todos los valores? | «No Registra» en el valor de la asistencia |
| **Validez** | ¿Cumplen el formato y las reglas? | personas negativas, fechas en el futuro |
| **Consistencia** | ¿Se escribe igual lo mismo? | «INCENDIO DE COBERTURA VEGETAL» y «INCENDIO FORESTAL» |
| **Unicidad** | ¿Hay registros repetidos? | el mismo reporte cargado dos veces |
| **Exactitud** | ¿El valor es el real? | 38 632 personas en un municipio: ¿error o evento grande? |
| **Actualidad** | ¿Está al día? | conjuntos que dejan de actualizarse |

Recorra los pasos de esta tabla de ejemplo para ver varias de estas dimensiones en acción:
""")

interactivo(nb, "limpieza")

nb.md(r"""
## 2. Leer lo crudo, como texto

La regla de oro al leer datos desconocidos: **todo como texto** (`dtype=str`). Si pandas adivina los tipos, convierte en silencio los códigos `05001` en el número `5001` y los «No Registra» en una columna de tipo `object` que esconde los números. Mejor leer texto y convertir después, sabiendo qué se pierde.
""")

nb.code(r"""
import pandas as pd
import numpy as np

URL = "https://www.datos.gov.co/resource/{}.csv?$limit=100000"
FUENTES = {"wwkg-r6te": "2019–2022", "rgre-6ak4": "2023–2024", "2343-nuqp": "2025"}

crudos = {id_: pd.read_csv(URL.format(id_), dtype=str) for id_ in FUENTES}
for id_, d in crudos.items():
    print(f"{id_} ({FUENTES[id_]}): {d.shape[0]:>6,} filas × {d.shape[1]} columnas")
""")

nb.md(r"""
## 3. Perfilar: conocer la tabla antes de tocarla

Un **perfil** resume cada columna: cuántos valores faltan (los verdaderos y los *disfrazados*), cuántos distintos hay y un par de ejemplos. Es la primera mirada a cualquier tabla nueva.
""")

nb.code(r"""
DISFRAZADOS = {"No Registra", "NO REGISTRA", "N/A", "-", "", "$    - 0", "$ - 0", "SIN INFORMACION"}

def perfil(df):
    filas = []
    for c in df.columns:
        s = df[c]
        disfrazados = s.str.strip().isin(DISFRAZADOS).sum()
        filas.append({"columna": c, "faltantes": s.isna().sum(), "disfrazados": disfrazados,
                      "% útil": round(100 * (1 - (s.isna().sum() + disfrazados) / len(s)), 1),
                      "distintos": s.nunique(), "ejemplos": list(s.dropna().unique()[:2])})
    return pd.DataFrame(filas).set_index("columna")

perfil(crudos["2343-nuqp"]).sort_values("% útil").head(8)
""")

nb.md(r"""
Columnas enteras del conjunto de 2025, como el valor de la asistencia humanitaria, están casi vacías aunque `isna()` diga que no falta nada: los faltantes están escritos como «No Registra». Sin el perfil, un promedio de esa columna habría sido un error silencioso.

## 4. Armonizar el esquema

Los tres conjuntos nombran distinto las mismas columnas. Antes de unirlos se decide un **esquema común** y se escribe la correspondencia de cada fuente:
""")

nb.code(r"""
columnas = {id_: set(d.columns) for id_, d in crudos.items()}
comunes = set.intersection(*columnas.values())
print("En las tres:", sorted(comunes))
print("Solo 2019–2022:", sorted(columnas["wwkg-r6te"] - columnas["2343-nuqp"])[:8], "…")
""")

nb.code(r"""
RENOMBRAR = {
    "wwkg-r6te": {"divipola": "divipola", "fallecidos": "muertos"},
    "rgre-6ak4": {"codificaci_n_segun_divipola": "divipola", "fallecidos": "muertos"},
    "2343-nuqp": {"codificaci_n_segun_divipola": "divipola"},
}
ESQUEMA = ["fecha", "departamento", "municipio", "divipola", "evento", "muertos", "personas", "familias", "hectareas"]

# fila: posición en el archivo crudo, para poder volver a él (por ejemplo, al buscar duplicados)
e = pd.concat([d.rename(columns=RENOMBRAR[id_])[ESQUEMA].assign(fuente=id_, fila=d.index) for id_, d in crudos.items()],
              ignore_index=True)
bitacora = []                       # cada decisión de limpieza, con cuántas filas tocó
def anotar(paso, filas):
    bitacora.append({"paso": paso, "filas_afectadas": int(filas)})
    print(f"✔ {paso}: {filas:,} filas")

anotar("unir tres fuentes con esquema común", len(e))
""")

nb.md(r"""
## 5. Texto: una forma única de escribir cada valor

Espacios sobrantes, mayúsculas y tildes hacen que el mismo municipio parezca varios. La función de normalización se aplica igual a todas las fuentes:
""")

nb.code(r"""
import unicodedata

def normalizar(texto):
    if pd.isna(texto):
        return texto
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.upper().split())          # mayúsculas y un solo espacio entre palabras

antes = e["municipio"].nunique()
variantes = e.groupby(e["municipio"].map(normalizar))["municipio"].unique()
print("Nombres escritos de más de una forma:")
print(variantes[variantes.map(len) > 1].to_string())

for c in ["departamento", "municipio", "evento"]:
    e[c] = e[c].map(normalizar)
anotar("normalizar texto (municipios distintos: %d → %d)" % (antes, e["municipio"].nunique()), antes - e["municipio"].nunique())
""")

nb.md(r"""
## 6. Categorías: el mismo evento con otro nombre

La lista de eventos cambió con los años. Una tabla cruzada de **evento por fuente** muestra qué categorías aparecen o desaparecen de un periodo a otro; casi siempre es un cambio de nombre, no de la realidad.
""")

nb.code(r"""
tabla = pd.crosstab(e["evento"], e["fuente"])[list(FUENTES)]
tabla[(tabla == 0).any(axis=1) & (tabla.sum(axis=1) > 30)].sort_values("wwkg-r6te", ascending=False)
""")

nb.code(r"""
EQUIVALENTES = {
    "INCENDIO DE COBERTURA VEGETAL": "INCENDIO FORESTAL",
    "ACTIVACION VOLCANICA": "ACTIVIDAD VOLCANICA",
    "ACCIDENTE DE TRANSPORTE TERRESTRE": "ACCIDENTE TRANSPORTE TERRESTRE",
    "COLAPSO": "COLAPSO ESTRUCTURAL",
    "0": np.nan, "NO REGISTRA": np.nan,
}
cambia = e["evento"].isin(EQUIVALENTES.keys()).sum()
e["evento"] = e["evento"].replace(EQUIVALENTES)
anotar("armonizar nombres de eventos", cambia)

incendios = e[e["evento"] == "INCENDIO FORESTAL"].groupby("fuente").size()
print(incendios.reindex(list(FUENTES)))
""")

nb.md(r"""
## 7. Números y fechas

Los números llegan como texto y a veces con formato. `pd.to_numeric(..., errors="coerce")` convierte lo que puede y deja `NaN` en lo demás. **Antes** de forzar, conviene ver qué no se pudo convertir: puede ser un faltante o un formato que hay que tratar.
""")

nb.code(r"""
for c in ["muertos", "personas", "familias", "hectareas"]:
    texto = e[c].str.strip()
    numero = pd.to_numeric(texto, errors="coerce")
    raros = texto[numero.isna() & texto.notna()]
    if len(raros):
        print(f"{c}: {len(raros)} valores no numéricos, p. ej. {raros.unique()[:4].tolist()}")
    e[c] = numero

e["fecha"] = pd.to_datetime(e["fecha"], errors="coerce")
print("Fechas no válidas:", e["fecha"].isna().sum())
print("Rango:", e["fecha"].min().date(), "a", e["fecha"].max().date())
e.groupby(e["fecha"].dt.year).size().rename("reportes").to_frame().T
""")

nb.code(r"""
# El dinero de 2025: "$ 31,086,600" → 31086600; "$    - 0" y "No Registra" → faltante
valor = crudos["2343-nuqp"]["valor_asistencia_humanitaria"].str.strip()
valor_num = pd.to_numeric(valor.replace(DISFRAZADOS, np.nan).str.replace(r"[$,\s]", "", regex=True), errors="coerce")
print(f"Asistencia humanitaria registrada en {valor_num.notna().sum()} de {len(valor)} reportes; "
      f"total ${valor_num.sum():,.0f}")
""")

nb.md(r"""
## 8. Códigos: ¿existen de verdad?

Un código puede tener el formato correcto y no existir. La validación se hace **contra la lista oficial**: el DIVIPOLA del DANE.
""")

nb.code(r"""
divipola = pd.read_csv(URL.format("gdxc-w37w"), dtype=str)
oficiales = set(divipola["cod_mpio"])

e["divipola"] = e["divipola"].str.strip().str.zfill(5)
e["divipola_valido"] = e["divipola"].isin(oficiales)
e.groupby("fuente")["divipola_valido"].mean().mul(100).round(1).rename("% de códigos que existen").reindex(list(FUENTES))
""")

nb.md(r"""
En 2019–2024 casi todos los códigos existen, pero en 2025 cerca de la mitad no: esa columna se volvió un consecutivo de hoja de cálculo. Cuando el código no sirve, se reconstruye a partir de los nombres del departamento y del municipio. El cuaderno [05 de Python](../python/05-pandas-transformar-combinar.ipynb) lo hace paso a paso; aquí veamos el caso difícil: los nombres que no casan exactamente. `difflib` sugiere el nombre oficial más parecido.
""")

nb.code(r"""
import difflib

divipola["clave"] = divipola["dpto"].map(normalizar) + "|" + divipola["nom_mpio"].map(normalizar)
claves = set(divipola["clave"])
e25 = e[e["fuente"] == "2343-nuqp"]
clave25 = e25["departamento"] + "|" + e25["municipio"]
sin_pareja = clave25[~clave25.isin(claves)].value_counts()
print(f"{sin_pareja.sum()} reportes de 2025 ({len(sin_pareja)} nombres) sin pareja exacta. Sugerencias:")
for clave in sin_pareja.index[:8]:
    sugerida = difflib.get_close_matches(clave, claves, n=1, cutoff=0.8)
    print(f"  {clave:40} → {sugerida[0] if sugerida else '¿?'}")
""")

nb.md(r"""
:::{warning} La coincidencia aproximada sugiere, no decide
`difflib` acierta con errores de escritura (SAN JUAN DE RIO SECO → SAN JUAN DE RIOSECO), pero también propone municipios equivocados de nombre parecido: CALIMA para CALI o CUCUTILLA para CUCUTA, cuando los nombres oficiales son SANTIAGO DE CALI y SAN JOSÉ DE CÚCUTA. Las correspondencias aproximadas se revisan una por una y se guardan en una tabla explícita, en lugar de aplicarse a ciegas. Nombres como «DEPARTAMENTO» no son municipios: son reportes de alcance departamental y se tratan aparte.
:::

## 9. Duplicados

Hay duplicados **exactos** y **probables**. Un duplicado exacto tiene **todas** las columnas iguales, y eso se comprueba en el dato crudo completo, no en el esquema reducido: dos reportes distintos pueden coincidir en nueve columnas y diferir en las otras sesenta. Los exactos se eliminan; los probables (mismo lugar, fecha y evento, con cifras distintas) se revisan.
""")

nb.code(r"""
dup_completos = {id_: d.duplicated() for id_, d in crudos.items()}
for id_, m in dup_completos.items():
    print(f"{id_}: {m.sum():,} filas idénticas a otra anterior")

anios = crudos["wwkg-r6te"]["fecha"].str[:4]
pd.DataFrame({"reportes": anios.value_counts(), "duplicados": anios[dup_completos["wwkg-r6te"]].value_counts()}).fillna(0).astype(int).sort_index().T
""")

nb.md(r"""
Los duplicados se concentran en 2022: casi dos de cada tres filas de ese año repiten otra. Sin este paso, 2022 aparecería como el año con más emergencias del periodo, con unas tres veces los reportes de los años vecinos, y cualquier análisis de tendencia saldría equivocado. Se eliminan, y el hallazgo se anota para informar al publicador del conjunto.
""")

nb.code(r"""
marca = pd.concat([m.rename("duplicado").to_frame().assign(fuente=id_, fila=m.index) for id_, m in dup_completos.items()])
e = e.merge(marca, on=["fuente", "fila"])
exactos = e["duplicado"].sum()
e = e[~e["duplicado"]].drop(columns="duplicado").reset_index(drop=True)
anotar("eliminar duplicados exactos (filas crudas completas)", exactos)

clave = ["fecha", "departamento", "municipio", "evento"]
probables = e[e.duplicated(clave, keep=False)].sort_values(clave)
print(f"{len(probables)} filas comparten fecha, lugar y evento; por ejemplo:")
probables[clave + ["personas", "fuente"]].head(6)
""")

nb.md(r"""
## 10. Reglas de validación y valores atípicos

Las reglas del dominio se escriben como código: cada una devuelve las filas que la incumplen. Así se pueden correr cada vez que llegan datos nuevos.

Un **valor atípico** no es lo mismo que un error. La regla del rango intercuartílico (IQR) marca valores lejanos; con datos tan asimétricos como las personas afectadas conviene aplicarla al logaritmo. Lo marcado se **verifica** con otras fuentes (noticias, decretos de calamidad), no se borra.
""")

nb.code(r"""
REGLAS = {
    "personas negativas": lambda d: d["personas"] < 0,
    "fecha en el futuro": lambda d: d["fecha"] > pd.Timestamp.today(),
    "familias > personas": lambda d: d["familias"] > d["personas"],
    "evento faltante": lambda d: d["evento"].isna(),
    "código DIVIPOLA inexistente": lambda d: ~d["divipola_valido"],
}

def validar(d):
    return pd.Series({nombre: int(regla(d).sum()) for nombre, regla in REGLAS.items()}, name="filas que fallan")

validar(e).to_frame()
""")

nb.code(r"""
logp = np.log1p(e["personas"].dropna())
q1, q3 = logp.quantile([0.25, 0.75])
limite = np.expm1(q3 + 3 * (q3 - q1))                  # 3 IQR: solo lo muy extremo
extremos = e[e["personas"] > limite].sort_values("personas", ascending=False)
print(f"Límite: {limite:,.0f} personas · {len(extremos)} reportes por encima")
extremos[["fecha", "municipio", "departamento", "evento", "personas"]].head(6)
""")

nb.code(r"""
e = e.dropna(subset=["evento"])
anotar("quitar reportes sin evento", REGLAS["evento faltante"](e).sum())   # ya no quedan

bitacora_df = pd.DataFrame(bitacora)
bitacora_df.to_csv("limpieza_bitacora.csv", index=False)
e.to_parquet("emergencias_limpias.parquet", index=False)
print(f"Tabla limpia: {len(e):,} filas · bitácora con {len(bitacora_df)} decisiones")
bitacora_df
""")

nb.md(r"""
## 11. Ejercicios
""")

nb.ejercicio(1, r"""
Haga el perfil (`perfil`) del conjunto de 2019–2022 (`crudos["wwkg-r6te"]`). ¿Cuáles son las cinco columnas con menor porcentaje útil?
""")
nb.solucion(r"""
perfil(crudos["wwkg-r6te"]).sort_values("% útil").head(5)[["faltantes", "disfrazados", "% útil"]]
""")

nb.ejercicio(2, r"""
Agregue a `REGLAS` una regla «hectáreas en un evento que no es incendio»: filas con `hectareas > 0` cuyo evento no contiene la palabra `INCENDIO`. Corra `validar(e)` de nuevo. ¿Es necesariamente un error? Piense en inundaciones de cultivos.
""")
nb.solucion(r"""
REGLAS["hectáreas sin incendio"] = lambda d: (d["hectareas"] > 0) & ~d["evento"].str.contains("INCENDIO", na=False)
print(validar(e).to_string())
print(e[REGLAS["hectáreas sin incendio"](e)]["evento"].value_counts().head(5).to_string())
# No necesariamente: las inundaciones y sequías también afectan hectáreas de cultivos.
""")

nb.ejercicio(3, r"""
Compare el número de reportes por año **antes** de limpiar (los tres conjuntos crudos) y **después** (la tabla `e`). ¿En qué año cambia más y por qué? Pista: la fecha cruda está en la columna `fecha` de cada conjunto de `crudos`, como texto.
""")
nb.solucion(r"""
antes = pd.concat([d["fecha"].str[:4] for d in crudos.values()]).value_counts().sort_index()
despues = e["fecha"].dt.year.astype(str).value_counts().sort_index()
pd.DataFrame({"crudo": antes, "limpio": despues, "diferencia": antes - despues}).T
# 2022 pierde la mayoría de sus filas: eran duplicados exactos del conjunto 2019–2022.
""")

nb.md(r"""
## Resumen

| Problema | Cómo se detecta | Qué se hace |
| --- | --- | --- |
| faltantes disfrazados | perfil con lista de valores sospechosos | reemplazar por `NaN` |
| columnas distintas entre fuentes | comparar conjuntos de nombres | esquema común y tabla de correspondencia |
| texto inconsistente | `nunique` antes y después de normalizar | una función de normalización para todo |
| categorías renombradas | tabla cruzada categoría × fuente | diccionario explícito de equivalencias |
| números como texto | `to_numeric(errors="coerce")` y revisar lo que falla | convertir y documentar |
| códigos inválidos | comparar con la lista oficial | reconstruir; coincidencias aproximadas revisadas |
| duplicados | `duplicated()` sobre la fila cruda completa y por clave | eliminar exactos; revisar probables |
| errores de dominio y atípicos | reglas e IQR | marcar y verificar, no borrar a ciegas |

En el siguiente cuaderno, **Preprocesamiento**, estos datos limpios se preparan para entrenar un modelo.

## Fuentes

- Wickham, H. (2014). Tidy Data. *Journal of Statistical Software*, 59(10). <https://doi.org/10.18637/jss.v059.i10>
- van der Loo, M. y de Jonge, E. (2018). *Statistical Data Cleaning with Applications in R*. Wiley.
- DAMA International. (2017). *DAMA-DMBOK: Data Management Body of Knowledge* (2.ª ed.). Technics Publications.
- Python Software Foundation. *difflib — Helpers for computing deltas*. <https://docs.python.org/3/library/difflib.html>
- UNGRD. *Emergencias UNGRD* (2019–2022: `wwkg-r6te`; 2023–2024: `rgre-6ak4`; 2025: `2343-nuqp`). datos.gov.co.
- DANE. *DIVIPOLA*. datos.gov.co, `gdxc-w37w`.
""")

if __name__ == "__main__":
    guardar(nb)
