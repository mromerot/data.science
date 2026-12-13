from nb import Cuaderno

nb = Cuaderno("python/04-pandas-leer-limpiar.ipynb", "pandas I: leer, explorar y limpiar datos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar qué son una `Series` y un `DataFrame`;
- leer datos de una API abierta, de un CSV y de un Excel, sin caer en sus trampas;
- explorar una tabla nueva en cinco minutos;
- seleccionar y filtrar filas y columnas con `loc`, `iloc` y máscaras;
- corregir tipos, textos, valores faltantes y duplicados, y guardar el resultado.
:::

Equivale a la primera mitad de [Manejo de datos con tidyverse](https://mromerot.github.io/curso-de-r/02-datos.html) del Curso de R. Usaremos las **emergencias de 2025 reportadas a la UNGRD**, publicadas en [datos.gov.co](https://www.datos.gov.co/d/2343-nuqp): 6506 registros con 61 columnas.
""")

nb.md(r"""
## 1. `Series` y `DataFrame`

- Una **`Series`** es un arreglo de NumPy con un **índice**, es decir, etiquetas para cada valor.
- Un **`DataFrame`** es una tabla: un conjunto de `Series` (las columnas) que comparten el mismo índice (las filas).
""")

nb.code(r"""
import pandas as pd
import numpy as np

pd.set_option("display.max_columns", 20)

familias = pd.Series([8, 1, 0, 120], index=["Becerril", "Chiriguaná", "El Paso", "Lorica"], name="familias")
print(familias)
print(familias["Lorica"], familias.sum())

tabla = pd.DataFrame({
    "municipio": ["Becerril", "Chiriguaná", "Lorica"],
    "evento": ["AVENIDA TORRENCIAL", "INCENDIO ESTRUCTURAL", "INUNDACION"],
    "familias": [8, 1, 120],
})
tabla
""")

nb.md(r"""
## 2. Leer datos

### Desde una API abierta

datos.gov.co funciona con la plataforma Socrata. Cada conjunto de datos tiene un identificador (`2343-nuqp`) y se descarga como CSV desde `https://www.datos.gov.co/resource/<id>.csv`.
""")

nb.code(r"""
URL = "https://www.datos.gov.co/resource/2343-nuqp.csv"
sin_limite = pd.read_csv(URL)
print("Filas sin indicar límite:", len(sin_limite))
""")

nb.md(r"""
:::{warning} Error frecuente: la API entrega solo 1000 filas
La API de Socrata devuelve **1000 filas por defecto**. Si no lo sabe, analizará una muestra creyendo que tiene todos los datos. Agregue siempre `?$limit=` con un número mayor que el total, y compare el resultado con el número de registros que muestra la página del conjunto.
:::
""")

nb.code(r"""
emergencias = pd.read_csv(URL + "?$limit=50000", na_values=["No Registra", "No registra"])
print(emergencias.shape)
""")

nb.md(r"""
La API también filtra en el servidor con el lenguaje SoQL, así que solo se descarga lo que se necesita:
""")

nb.code(r"""
consulta = URL + "?$where=evento='INUNDACION' AND departamento='CORDOBA'&$limit=5000"
inundaciones_cordoba = pd.read_csv(consulta.replace(" ", "%20"))
print(len(inundaciones_cordoba), "inundaciones en Córdoba en 2025")
""")

nb.md(r"""
### CSV y Excel locales

`read_csv` y `read_excel` reciben una ruta. Para mostrar el proceso completo, primero guardamos una copia.
""")

nb.code(r"""
from pathlib import Path

Path("datos").mkdir(exist_ok=True)
emergencias.head(200).to_excel("datos/muestra_emergencias.xlsx", index=False, sheet_name="2025")

desde_excel = pd.read_excel("datos/muestra_emergencias.xlsx", sheet_name="2025")
print(desde_excel.shape)
""")

nb.md(r"""
:::{tip} Consejos para archivos reales
- **Separador y decimales:** muchos CSV colombianos usan `;` como separador y `,` como decimal: `pd.read_csv(ruta, sep=";", decimal=",")`.
- **Codificación:** si aparecen caracteres como `Ã³`, pruebe `encoding="latin-1"`.
- **Códigos con ceros a la izquierda** (DIVIPOLA, NIT, códigos de estación): léalos como texto con `dtype={"columna": str}`, porque si no se pierde el cero.
- **Valores que significan «sin dato»:** declárelos al leer con `na_values=[...]`.
:::

## 3. Explorar una tabla nueva
""")

nb.code(r"""
emergencias.head(3)
""")

nb.code(r"""
emergencias.info(verbose=False)
emergencias.dtypes.value_counts()
""")

nb.code(r"""
# Las columnas de afectación que usaremos
afectacion = ["muertos", "heridos", "desapa", "personas", "familias", "viv_destru", "viv_aver", "hectareas"]
emergencias[afectacion].describe().round(1)
""")

nb.code(r"""
print(emergencias["evento"].nunique(), "tipos de evento")
emergencias["evento"].value_counts().head(10)
""")

nb.md(r"""
`describe()` ya cuenta una historia: la **mediana** de personas afectadas es 0 y el **máximo** es enorme. La mayoría de los registros afectan a pocas personas y unos pocos afectan a miles. Volveremos a esa distribución sesgada en los cuadernos 06 y 07.

## 4. Seleccionar y filtrar

| Necesito… | Sintaxis |
| --- | --- |
| Una columna (`Series`) | `df["evento"]` |
| Varias columnas (`DataFrame`) | `df[["evento", "familias"]]` |
| Filas por **etiqueta** del índice | `df.loc[etiquetas, columnas]` |
| Filas por **posición** | `df.iloc[0:5, 0:3]` |
| Filas que cumplen una condición | `df[mascara]` o `df.loc[mascara, columnas]` |
""")

nb.code(r"""
columnas = ["fecha", "departamento", "municipio", "evento", "personas", "familias"]

grandes = emergencias.loc[emergencias["familias"] >= 1000, columnas]
print(len(grandes), "emergencias con 1000 familias o más")
grandes.sort_values("familias", ascending=False).head()
""")

nb.code(r"""
# Varias condiciones: & (y), | (o), ~ (no), cada una entre paréntesis
hidro = ["INUNDACION", "CRECIENTE SUBITA", "AVENIDA TORRENCIAL"]
mascara = emergencias["evento"].isin(hidro) & (emergencias["departamento"] == "ANTIOQUIA")
print(mascara.sum(), "eventos hidrológicos en Antioquia")

# query() expresa lo mismo como texto; @ trae variables de Python
emergencias.query("evento in @hidro and departamento == 'ANTIOQUIA' and familias > 100")[columnas]
""")

nb.md(r"""
## 5. Tipos de datos: fechas, números con formato y códigos

Revise los tipos antes de calcular. Tres columnas vienen mal:

- `fecha`, que llega como texto;
- los valores en pesos, que llegan como texto con `$` y comas;
- el código DIVIPOLA, que perdió el cero inicial.

:::{warning} Una columna que no es lo que dice
En este conjunto, `codificaci_n_segun_divipola` es en realidad un **número consecutivo de registro**, no el código del municipio. Aquí la convertimos a texto para mostrar la técnica; el cuaderno 05 muestra cómo se descubre el problema y cómo se reconstruye el código a partir de los nombres.
:::
""")

nb.code(r"""
print(emergencias[["fecha", "valor_apoyo_total_del_fngrd", "codificaci_n_segun_divipola"]].dtypes)
emergencias[["fecha", "valor_apoyo_total_del_fngrd", "codificaci_n_segun_divipola"]].head(3)
""")

nb.code(r"""
emergencias["fecha"] = pd.to_datetime(emergencias["fecha"])

def pesos_a_numero(serie: pd.Series) -> pd.Series:
    # '$ 1,234.50' → 1234.5 ; '$    - 0' → 0 ; lo que no se pueda convertir queda NaN
    limpia = (serie.astype(str)
                   .str.replace(r"[$\s,]", "", regex=True)
                   .str.replace(r"^-0?$", "0", regex=True))
    return pd.to_numeric(limpia, errors="coerce")

emergencias["apoyo_fngrd"] = pesos_a_numero(emergencias["valor_apoyo_total_del_fngrd"])
emergencias["divipola"] = emergencias["codificaci_n_segun_divipola"].astype(str).str.zfill(5)
emergencias["evento"] = emergencias["evento"].astype("category")   # pocas categorías repetidas: ahorra memoria

print(emergencias[["fecha", "apoyo_fngrd", "divipola", "evento"]].dtypes)
print(f"Apoyo del FNGRD registrado en 2025: $ {emergencias['apoyo_fngrd'].sum():,.0f}")
""")

nb.md(r"""
Con la fecha como `datetime`, el accesor `.dt` extrae sus partes:
""")

nb.code(r"""
emergencias["mes"] = emergencias["fecha"].dt.month
emergencias["dia_semana"] = emergencias["fecha"].dt.day_name()
emergencias.groupby("mes").size().rename("emergencias").to_frame().T
""")

nb.md(r"""
## 6. Valores faltantes

En pandas el faltante es `NaN` (o `pd.NA`). Al leer convertimos «No Registra» en faltante. Ahora toca ver cuántos hay y decidir qué hacer en cada caso.
""")

nb.code(r"""
faltantes = emergencias.isna().mean().sort_values(ascending=False)
faltantes[faltantes > 0].head(10).map("{:.0%}".format)
""")

nb.md(r"""
| Estrategia | Cuándo | Código |
| --- | --- | --- |
| Dejar el faltante | Casi siempre: las funciones de pandas lo ignoran al sumar o promediar | — |
| Eliminar filas | Si el faltante está en una variable clave del análisis | `df.dropna(subset=[...])` |
| Rellenar con un valor | Si el faltante tiene un significado conocido (por ejemplo, 0 = no hubo) | `df["c"].fillna(0)` |

:::{warning} Error frecuente: rellenar con 0 sin pensar
«Sin dato» no es lo mismo que «cero». Si rellena con 0 las hectáreas faltantes de un incendio, el promedio baja y el resultado es falso. Rellene solo cuando la fuente diga qué significa el vacío.
:::

## 7. Texto

Los nombres llegan con tildes, mayúsculas y espacios inconsistentes. El accesor `.str` aplica los métodos de las cadenas a toda una columna.
""")

nb.code(r"""
import unicodedata

def normalizar(texto):
    # Mayúsculas, sin tildes y sin espacios dobles
    if pd.isna(texto):
        return texto
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(t.upper().split())

print(normalizar("  Bogotá,   D.C. "), "|", normalizar("Nariño"))

emergencias["municipio"] = emergencias["municipio"].map(normalizar)
emergencias.loc[emergencias["municipio"].str.startswith("SAN "), "municipio"].value_counts().head(5)
""")

nb.code(r"""
# Buscar patrones dentro del texto libre de los comentarios
en_zona_rural = emergencias["comentarios"].str.contains("ZONA RURAL", case=False, na=False)
print(f"Reportes que mencionan zona rural: {en_zona_rural.mean():.0%}")
""")

nb.md("## 8. Duplicados")

nb.code(r"""
print("Filas duplicadas completas:", emergencias.duplicated().sum())
print("Códigos de emergencia repetidos:", emergencias["codigo_emergencia"].duplicated().sum())
""")

nb.md(r"""
Siempre conviene comprobar que el identificador de cada registro es único (`codigo_emergencia`). Si no lo es, investigue antes de borrar: puede tratarse de una emergencia que afectó a varios municipios.

## 9. Guardar el resultado

Guarde la versión limpia en **Parquet**: conserva los tipos (fechas, categorías, textos con ceros), ocupa menos y se lee más rápido que un CSV.
""")

nb.code(r"""
limpio = emergencias[["fecha", "mes", "departamento", "municipio", "divipola", "evento",
                      "muertos", "heridos", "personas", "familias", "hectareas", "apoyo_fngrd"]].copy()
limpio.to_parquet("datos/emergencias_2025.parquet", index=False)
limpio.to_csv("datos/emergencias_2025.csv", index=False)

for f in sorted(Path("datos").glob("emergencias_2025.*")):
    print(f.name, f"{f.stat().st_size / 1024:,.0f} KB")
print(pd.read_parquet("datos/emergencias_2025.parquet").dtypes["divipola"])
""")

nb.md(r"""
:::{warning} Error frecuente: modificar una «vista» (`SettingWithCopyWarning`)
`sub = df[df["evento"] == "SEQUIA"]` seguido de `sub["x"] = 1` puede no modificar nada, o modificar `df` sin querer. Si va a modificar un subconjunto, haga una copia explícita con `.copy()`. Para modificar el original, use `df.loc[mascara, "x"] = 1`.
:::
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Descargue **solo** los incendios forestales de 2025 usando un filtro SoQL en la URL (`$where=evento='INCENDIO FORESTAL'`). Compruebe que el número de filas coincide con el conteo de `value_counts()` de la sección 3.
""")
nb.solucion(r"""
url_if = URL + "?$where=evento='INCENDIO FORESTAL'&$limit=50000"
incendios = pd.read_csv(url_if.replace(" ", "%20"))
print(len(incendios), "==", (emergencias["evento"] == "INCENDIO FORESTAL").sum())
""")

nb.ejercicio(2, r"""
Con `emergencias`, encuentre las **cinco emergencias con más hectáreas afectadas** y muestre fecha, departamento, municipio, evento y hectáreas. ¿Todas son incendios forestales?
""")
nb.solucion(r"""
top = emergencias.nlargest(5, "hectareas")[["fecha", "departamento", "municipio", "evento", "hectareas"]]
print(top.to_string(index=False))
print("¿Todas incendios forestales?", (top["evento"] == "INCENDIO FORESTAL").all())
""")

nb.ejercicio(3, r"""
¿Qué proporción de las emergencias de cada tipo tiene **algún muerto**? Muestre los cinco tipos con mayor proporción, considerando solo los tipos con al menos 20 registros.

*Pista:* `groupby("evento", observed=True)["muertos"].agg(["size", lambda s: (s > 0).mean()])`.
""")
nb.solucion(r"""
r = (emergencias.groupby("evento", observed=True)["muertos"]
                .agg(registros="size", con_muertos=lambda s: (s > 0).mean()))
r[r["registros"] >= 20].sort_values("con_muertos", ascending=False).head().round(3)
""")

nb.ejercicio(4, r"""
La columna `comentarios` termina con el estado de la emergencia (`ESTADO: CERRADO`, `ESTADO: ABIERTO`…). Extraiga ese estado a una columna nueva con `.str.extract(r"ESTADO:\s*([A-ZÁÉÍÓÚ]+)")` y cuente cuántas emergencias hay en cada estado.
""")
nb.solucion(r"""
emergencias["estado"] = emergencias["comentarios"].str.upper().str.extract(r"ESTADO:\s*([A-ZÁÉÍÓÚ]+)", expand=False)
emergencias["estado"].value_counts(dropna=False).head()
""")

nb.md(r"""
## Resumen

| Paso | Recuerde |
| --- | --- |
| Leer | Use `$limit` en las API de Socrata; declare `na_values` y `dtype=str` para los códigos. |
| Explorar | `shape`, `head`, `info`, `describe`, `value_counts` y `nunique`. |
| Seleccionar | `loc` por etiqueta, `iloc` por posición, máscaras con `&` y `\|`, `isin`, `query`. |
| Tipos | `pd.to_datetime`, limpiar textos numéricos antes de `to_numeric`, `zfill` para los códigos. |
| Faltantes | Cuéntelos; rellene solo si sabe qué significa el vacío. |
| Guardar | Parquet conserva los tipos. |

**Anterior:** [03 NumPy](03-numpy.ipynb) · **Siguiente:** [05 pandas II](05-pandas-transformar-combinar.ipynb).

## Para profundizar

- pandas. *10 minutes to pandas*. <https://pandas.pydata.org/docs/user_guide/10min.html>
- McKinney, W. (2022). *Python for Data Analysis* (3.ª ed.), capítulos 5 a 7. Versión abierta: <https://wesmckinney.com/book/>
- Socrata. *SoQL queries*. <https://dev.socrata.com/docs/queries/>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
