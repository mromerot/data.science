from nb import Cuaderno

nb = Cuaderno("python/05-pandas-transformar-combinar.ipynb", "pandas II: transformar, combinar y series de tiempo")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- unir tablas de varios años que tienen columnas y categorías distintas (**armonizar**);
- resumir con `groupby`, agregaciones con nombre y `transform`;
- cruzar tablas con `merge` y comprobar qué registros quedaron sin pareja;
- pasar entre formato ancho y largo (`pivot_table`, `melt`, `crosstab`);
- remuestrear series de tiempo y combinarlas con un índice climático.
:::

Equivale a la segunda mitad de [Manejo de datos con tidyverse](https://mromerot.github.io/curso-de-r/02-datos.html) del Curso de R. Pasamos de un año a **siete**. La UNGRD publica las emergencias en tres conjuntos de datos.gov.co, y cada uno nombra las columnas a su manera:

| Años | Identificador | Ejemplo de diferencia |
| --- | --- | --- |
| 2019–2022 | [`wwkg-r6te`](https://www.datos.gov.co/d/wwkg-r6te) | `divipola`, `fallecidos` |
| 2023–2024 | [`rgre-6ak4`](https://www.datos.gov.co/d/rgre-6ak4) | `codificaci_n_segun_divipola`, `fallecidos` |
| 2025 | [`2343-nuqp`](https://www.datos.gov.co/d/2343-nuqp) | `codificaci_n_segun_divipola`, `muertos` |
""")

nb.md("## 1. Unir tablas con columnas distintas")

nb.code(r"""
import pandas as pd
import numpy as np

BASE = "https://www.datos.gov.co/resource/{id}.csv?$limit=100000"
renombrar = {
    "wwkg-r6te": {"fallecidos": "muertos"},
    "rgre-6ak4": {"codificaci_n_segun_divipola": "divipola", "fallecidos": "muertos"},
    "2343-nuqp": {"codificaci_n_segun_divipola": "divipola"},
}
columnas = ["fecha", "departamento", "municipio", "divipola", "evento",
            "muertos", "heridos", "personas", "familias", "hectareas"]

partes = []
for id_, cambios in renombrar.items():
    d = pd.read_csv(BASE.format(id=id_), dtype=str)          # todo como texto: decidimos los tipos después
    repetidas = d.duplicated().sum()                          # filas idénticas en TODAS las columnas crudas
    d = d.drop_duplicates()
    print(f"{id_}: {d.shape[0]:>6,} filas, {d.shape[1]} columnas ({repetidas:,} duplicadas eliminadas)")
    partes.append(d.rename(columns=cambios)[columnas].assign(fuente=id_))

e = pd.concat(partes, ignore_index=True)
e.shape
""")

nb.md(r"""
Antes de unir se quitan las filas **idénticas en todas sus columnas**. El conjunto 2019–2022 trae miles, casi todas de 2022: sin este paso, 2022 parecería tener el triple de emergencias que los años vecinos. Se hace sobre la tabla cruda completa, porque dos reportes distintos pueden coincidir en las pocas columnas que conservamos (el cuaderno [06 de Fundamentos](../fundamentos/06-limpieza-datos.ipynb) lo explica en detalle).

`pd.concat` apila las tablas alineando las columnas **por nombre**. Por eso primero hay que renombrar: sin `rename`, la columna `muertos` de 2025 y la columna `fallecidos` de 2019 quedarían separadas, cada una llena de vacíos en los años que no le corresponden.

### Tipos
""")

nb.code(r"""
e["fecha"] = pd.to_datetime(e["fecha"])
for c in ["muertos", "heridos", "personas", "familias", "hectareas"]:
    e[c] = pd.to_numeric(e[c], errors="coerce")

# DIVIPOLA: texto de 5 dígitos ("5656" → "05656")
e["divipola"] = pd.to_numeric(e["divipola"], errors="coerce").astype("Int64").astype(str).str.zfill(5)
e["anio"] = e["fecha"].dt.year
e.dtypes
""")

nb.md(r"""
### Categorías que no coinciden

Antes de agrupar, mire las categorías **de cada fuente por separado**:
""")

nb.code(r"""
e[e["evento"].str.contains("INUNDA|INCENDIO", case=False, na=False)].groupby(["evento", "fuente"]).size().unstack(fill_value=0)
""")

nb.md(r"""
Aparecen tres problemas:

- **Variantes de escritura:** `INUNDACION`, `INUNDACIÓN` e `INUNDACIoN`.
- **Un cambio de nombre:** de 2019 a 2022 los incendios forestales se registraban como `INCENDIO DE COBERTURA VEGETAL`.
- **Valores basura:** hay eventos llamados `0` y `No Registra`.

La solución tiene dos pasos: **normalizar** el texto (mayúsculas, sin tildes) y aplicar un **diccionario de equivalencias** escrito a mano.
""")

nb.code(r"""
import unicodedata

def normalizar(texto):
    if pd.isna(texto):
        return None
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(t.upper().split())

equivalencias = {
    "INCENDIO DE COBERTURA VEGETAL": "INCENDIO FORESTAL",
    "IMERSION": "INMERSION",
    "ACCIDENTE DE TRANSPORTE TERRESTRE": "ACCIDENTE TRANSPORTE TERRESTRE",
    "ACCIDENTE AEREO": "ACCIDENTE TRANSPORTE AEREO",
    "ACTIVACION VOLCANICA": "ACTIVIDAD VOLCANICA",
    "COLAPSO": "COLAPSO ESTRUCTURAL",
    "CONTAMINACION": "CONTAMINACION AMBIENTAL",
    "0": None,
    "NO REGISTRA": None,
}

for c in ["departamento", "municipio", "evento"]:
    e[c] = e[c].map(normalizar)
e["evento"] = e["evento"].replace(equivalencias)
antes = len(e)
e = e.dropna(subset=["evento"]).reset_index(drop=True)
print(f"Registros sin evento eliminados: {antes - len(e)}")
print("Tipos de evento:", e["evento"].nunique())
""")

nb.md(r"""
:::{tip} Consejo: deje escritas sus decisiones
Las equivalencias son **decisiones de análisis**, no hechos. ¿«INCENDIO DE COBERTURA VEGETAL» es lo mismo que «INCENDIO FORESTAL»? Para este análisis sí; para otro, quizá no. Escríbalas en un diccionario visible y explíquelas en el texto. Estas mismas decisiones están en el módulo [`ungrd.py`](https://github.com/mromerot/data.science/blob/main/python/utiles/ungrd.py), que usan los cuadernos siguientes.
:::

## 2. Agrupar y resumir

`groupby` sigue tres pasos: **separa** la tabla en grupos, **aplica** una función a cada grupo y **combina** los resultados. Con la **agregación con nombre** cada columna del resultado tiene un nombre claro.
""")

nb.code(r"""
por_evento = (e.groupby("evento")
                .agg(emergencias=("evento", "size"),
                     personas=("personas", "sum"),
                     muertos=("muertos", "sum"),
                     mediana_familias=("familias", "median"))
                .sort_values("emergencias", ascending=False))
por_evento.head(8)
""")

nb.code(r"""
# Dos claves: año y evento. unstack pasa el segundo nivel a columnas.
principales = ["INCENDIO FORESTAL", "MOVIMIENTO EN MASA", "INUNDACION", "VENDAVAL", "CRECIENTE SUBITA"]
anual = e[e["evento"].isin(principales)].groupby(["anio", "evento"]).size().unstack()
anual
""")

nb.md(r"""
La tabla ya muestra el clima: en los años de La Niña (2020–2022) crecen las inundaciones y los movimientos en masa, con el pico en **2022** (unas 2,5 veces las inundaciones y 3,5 veces los movimientos en masa de 2019), y **2024**, al final de El Niño 2023–2024, tuvo el récord de incendios forestales.

`transform` devuelve un resultado **del mismo tamaño que la tabla original**. Sirve, por ejemplo, para calcular la proporción que representa cada fila dentro de su grupo:
""")

nb.code(r"""
dep = e.groupby(["departamento", "evento"]).size().rename("n").reset_index()
dep["proporcion_en_departamento"] = dep["n"] / dep.groupby("departamento")["n"].transform("sum")

# ¿Qué evento domina en cada departamento?
dep = dep[dep.groupby("departamento")["n"].transform("sum") >= 50]     # departamentos con al menos 50 registros
dominante = dep.loc[dep.groupby("departamento")["n"].idxmax()]
dominante.sort_values("proporcion_en_departamento", ascending=False).head(8)
""")

nb.md(r"""
## 3. Cruzar tablas con `merge`

La DIVIPOLA del DANE trae el nombre oficial y las coordenadas de la cabecera de cada municipio. La unimos por el código de 5 dígitos.
""")

nb.code(r"""
divipola = pd.read_csv(BASE.format(id="gdxc-w37w"), dtype=str)
print(divipola.head(2).to_string())
""")

nb.code(r"""
# Coordenadas con coma decimal ("-75,581775"): hay que convertirlas
for c in ["latitud", "longitud"]:
    divipola[c] = pd.to_numeric(divipola[c].str.replace(",", ".", regex=False))
divipola = divipola.rename(columns={"cod_mpio": "divipola", "nom_mpio": "municipio_dane"})

cruce = e.merge(divipola[["divipola", "municipio_dane", "latitud", "longitud"]],
                on="divipola", how="left", validate="many_to_one", indicator=True)
cruce["_merge"].value_counts()
""")

nb.md(r"""
- **`how="left"`** conserva todas las emergencias, aunque no encuentren municipio.
- **`validate="many_to_one"`** lanza un error si la DIVIPOLA tuviera códigos repetidos, lo que multiplicaría filas sin aviso.
- **`indicator=True`** agrega la columna `_merge`, que dice de qué tabla vino cada fila. Con ella se investigan los registros que no encontraron pareja.
""")

nb.md(r"""
### ¿Por qué hay registros sin pareja?

Antes de seguir, mire **de qué fuente** vienen los registros que no encontraron municipio:
""")

nb.code(r"""
cruce.groupby("fuente")["_merge"].value_counts().unstack()[["both", "left_only"]]
""")

nb.md(r"""
En 2019–2024 casi todo encuentra pareja, pero en **2025 la mitad de los registros no la encuentra**. Mire los valores de la columna en el orden del archivo:
""")

nb.code(r"""
n25 = e["fuente"] == "2343-nuqp"
codigos = pd.to_numeric(e.loc[n25, "divipola"], errors="coerce")
print(e.loc[n25, ["fecha", "departamento", "municipio", "divipola"]].head(6).to_string())
print(f"\nDiferencia de 1 con el registro anterior: {(codigos.diff() == 1).mean():.0%} de las filas")
""")

nb.md(r"""
Becerril tiene su código correcto (20045), pero los registros siguientes llevan 20046, 20047, 20048…: el número **aumenta de uno en uno**, como cuando se arrastra una celda en una hoja de cálculo. En el conjunto de 2025, buena parte de la columna `codificaci_n_segun_divipola` es un consecutivo y no un código DIVIPOLA.

Lo grave es lo que no se ve: si un consecutivo coincide por azar con un código real (20048 podría existir), el registro se asignaría a otro municipio **sin ningún aviso**. La defensa es **validar una columna contra otra** que diga lo mismo por otro camino. Aquí, el nombre del municipio:
""")

nb.code(r"""
cruce["mismo_nombre"] = cruce["municipio"] == cruce["municipio_dane"].map(normalizar)
cruce[cruce["_merge"] == "both"].groupby("fuente")["mismo_nombre"].mean().round(3)
""")

nb.md(r"""
Entre los registros que sí encontraron pareja, el nombre coincide en el 97 % de los casos en las tres fuentes (el resto son variantes como «CALI» frente a «SANTIAGO DE CALI»). Para 2025 el código no es confiable, así que lo reconstruimos a partir de los nombres de departamento y municipio. La función `asignar_divipola` del módulo [`ungrd.py`](https://github.com/mromerot/data.science/blob/main/python/utiles/ungrd.py) busca el nombre exacto dentro del departamento y, si no lo encuentra, prueba variantes: sin espacios, nombre contenido en el oficial y un diccionario de alias.
""")

nb.code(r"""
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")
import ungrd

divipola["departamento_dane"] = divipola["dpto"]
e.loc[n25, "divipola"] = ungrd.asignar_divipola(e.loc[n25, "departamento"], e.loc[n25, "municipio"], divipola)

cruce = e.merge(divipola[["divipola", "municipio_dane", "latitud", "longitud"]],
                on="divipola", how="left", validate="many_to_one", indicator=True)
cruce["mismo_nombre"] = cruce["municipio"] == cruce["municipio_dane"].map(normalizar)
print(cruce[cruce["_merge"] == "both"].groupby("fuente")["mismo_nombre"].mean().round(3))
cruce["_merge"].value_counts()
""")


nb.code(r"""
sin_pareja = cruce[cruce["_merge"] == "left_only"]
sin_pareja.groupby(["municipio", "divipola"]).size().sort_values(ascending=False).head(8)
""")

nb.md(r"""
Los registros que siguen sin pareja **no son un error del cruce**: son reportes de nivel departamental (municipio `DEPARTAMENTO`), áreas no municipalizadas y nombres que no se pudieron asignar. Decida qué hacer con ellos según la pregunta. Para mapas municipales se excluyen; para totales nacionales se conservan.

:::{warning} Error frecuente: un `merge` que multiplica filas
Si la tabla de la derecha tiene la clave repetida, cada fila de la izquierda se duplica, y las sumas salen infladas sin ningún aviso. Compare siempre `len()` antes y después, o use `validate=`.
:::
""")

nb.code(r"""
print(len(e), len(cruce))
""")

nb.md(r"""
## 4. Formato ancho y largo

- En formato **largo** (*tidy*) cada fila es una observación: año, evento y número.
- En formato **ancho** cada evento es una columna.

Los gráficos de seaborn y los modelos prefieren el largo; las tablas para leer, el ancho.
""")

nb.code(r"""
ancho = pd.pivot_table(e[e["evento"].isin(principales)], index="anio", columns="evento",
                       values="familias", aggfunc="sum", fill_value=0)
ancho
""")

nb.code(r"""
largo = ancho.reset_index().melt(id_vars="anio", var_name="evento", value_name="familias")
largo.head()
""")

nb.code(r"""
# crosstab: tabla de frecuencias entre dos variables, con totales y proporciones
pd.crosstab(e["anio"], e["evento"].isin(["INUNDACION", "MOVIMIENTO EN MASA", "CRECIENTE SUBITA", "AVENIDA TORRENCIAL"]),
            normalize="index").rename(columns={True: "hidrometeorológico húmedo", False: "otros"}).round(3)
""")

nb.md(r"""
## 5. Series de tiempo

Con la fecha como índice, `resample` agrupa por periodos de calendario (para agrupar a la vez por fecha y por otra columna, `pd.Grouper`): `"MS"` es el inicio de mes, `"W"` la semana y `"YS"` el inicio de año. `rolling` calcula ventanas móviles.
""")

nb.code(r"""
# pd.Grouper agrupa la fecha por mes ("MS") al mismo tiempo que por evento
mensual = (e.groupby([pd.Grouper(key="fecha", freq="MS"), "evento"])
             .size()
             .unstack(fill_value=0)[principales])
mensual.tail(3)
""")

nb.code(r"""
incendios = mensual["INCENDIO FORESTAL"]
resumen = pd.DataFrame({
    "mensual": incendios,
    "media_movil_3m": incendios.rolling(3, center=True).mean(),
    "mismo_mes_año_anterior": incendios.shift(12),
})
resumen.loc["2024-01":"2024-06"]
""")

nb.md(r"""
### Combinar con el ONI

El ONI de la NOAA es un promedio de tres meses. Asignamos cada temporada a su **mes central** (DJF → enero) para unirlo con las emergencias mensuales.
""")

nb.code(r"""
oni = pd.read_csv("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", sep=r"\s+")
mes_central = {"DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
               "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12}
oni["fecha"] = pd.to_datetime(dict(year=oni["YR"], month=oni["SEAS"].map(mes_central), day=1))
oni = oni.set_index("fecha")["ANOM"].rename("oni")

clima = mensual.join(oni, how="left")
clima[["INCENDIO FORESTAL", "INUNDACION", "oni"]].corr(method="spearman").round(2)
""")

nb.md(r"""
La correlación es **positiva con los incendios** (más El Niño, más incendios) y **negativa con las inundaciones**. Si esa relación es más fuerte de lo esperable por azar, y cuánto, es tema del cuaderno [07 Estadística](07-estadistica-modelos.ipynb). Ojo: la estacionalidad también influye, porque los incendios se concentran en las temporadas secas.

## 6. Encadenar operaciones

Un análisis se puede escribir como una **cadena de métodos**, que se lee de arriba abajo como una receta. `assign` crea columnas dentro de la cadena y `pipe` aplica una función propia.
""")

nb.code(r"""
def solo_principales(df, eventos):
    return df[df["evento"].isin(eventos)]

(e.pipe(solo_principales, principales)
   .assign(trimestre=lambda d: d["fecha"].dt.quarter)
   .groupby(["evento", "trimestre"])["familias"].sum()
   .unstack()
   .div(1000).round(1)
   .rename_axis(columns="trimestre (miles de familias)"))
""")

nb.md(r"""
## 7. Guardar y reutilizar

Guarde la tabla armonizada para no repetir la descarga. En los cuadernos siguientes cargaremos lo mismo con una sola línea, `ungrd.cargar_emergencias()`, del módulo [`ungrd.py`](https://github.com/mromerot/data.science/blob/main/python/utiles/ungrd.py).
""")

nb.code(r"""
from pathlib import Path

Path("datos").mkdir(exist_ok=True)
e.drop(columns="anio").to_parquet("datos/emergencias_2019_2025_v2.parquet", index=False)
print(f"{len(e):,} emergencias, {e['fecha'].min():%Y-%m-%d} a {e['fecha'].max():%Y-%m-%d}")
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Calcule, por año, el **total de familias afectadas** y la **proporción** que corresponde a inundaciones. ¿En qué año fue mayor esa proporción?
""")
nb.solucion(r"""
fam = (e.assign(inundacion=e["familias"].where(e["evento"] == "INUNDACION", 0))
         .groupby("anio")[["familias", "inundacion"]].sum())
fam["proporcion"] = (fam["inundacion"] / fam["familias"]).round(3)
print(fam)
print("Año con mayor proporción:", fam["proporcion"].idxmax())
""")

nb.ejercicio(2, r"""
Use el `cruce` con la DIVIPOLA para encontrar los **10 municipios con más emergencias** entre 2019 y 2025. Muestre el nombre oficial (`municipio_dane`), el departamento y el número de emergencias. Excluya los registros sin pareja.
""")
nb.solucion(r"""
(cruce[cruce["_merge"] == "both"]
   .groupby(["departamento", "municipio_dane"]).size()
   .nlargest(10).rename("emergencias").reset_index())
""")

nb.ejercicio(3, r"""
Construya una tabla en formato **largo** con columnas `anio`, `mes` y `emergencias` (todas las emergencias), y luego pásela a formato **ancho**, con meses en las filas y años en las columnas. ¿Qué mes tiene más emergencias en promedio?
""")
nb.solucion(r"""
largo_mes = (e.assign(mes=e["fecha"].dt.month)
               .groupby(["anio", "mes"]).size().rename("emergencias").reset_index())
ancho_mes = largo_mes.pivot(index="mes", columns="anio", values="emergencias")
print(ancho_mes)
print("Mes con más emergencias en promedio:", ancho_mes.mean(axis=1).idxmax())
""")

nb.ejercicio(4, r"""
**Reto.** Agregue a `clima` la **fase del ENSO** de cada mes (El Niño si ONI ≥ 0,5; La Niña si ≤ −0,5; Neutral en otro caso, con `pd.cut` o `np.select`). Calcule el promedio mensual de incendios forestales y de inundaciones en cada fase.
""")
nb.solucion(r"""
clima["fase"] = np.select([clima["oni"] >= 0.5, clima["oni"] <= -0.5], ["El Niño", "La Niña"], default="Neutral")
clima.groupby("fase")[["INCENDIO FORESTAL", "INUNDACION"]].mean().round(1)
""")

nb.md(r"""
## Resumen

| Tarea | Herramienta | Recuerde |
| --- | --- | --- |
| Apilar años | `rename` + `concat` | Renombre antes; revise las categorías por fuente. |
| Armonizar categorías | normalizar + diccionario | Son decisiones de análisis: escríbalas. |
| Resumir | `groupby().agg(nombre=(col, func))` | `transform` devuelve el tamaño original. |
| Cruzar | `merge(how=, validate=, indicator=)` | Revise los registros sin pareja y el número de filas; valide la llave contra otra columna (el nombre). |
| Ancho y largo | `pivot_table`, `melt`, `crosstab` | Largo para gráficos y modelos, ancho para leer. |
| Tiempo | `resample`, `rolling`, `shift` | La fecha va en el índice. |

**Anterior:** [04 pandas I](04-pandas-leer-limpiar.ipynb) · **Siguiente:** [06 Visualización](06-visualizacion.ipynb).

## Para profundizar

- pandas. *User Guide: Group by, Merge, Reshaping, Time series*. <https://pandas.pydata.org/docs/user_guide/>
- Wickham, H. (2014). Tidy data. *Journal of Statistical Software*, 59(10). <https://doi.org/10.18637/jss.v059.i10>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
