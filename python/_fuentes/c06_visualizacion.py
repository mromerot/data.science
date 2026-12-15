from nb import Cuaderno

nb = Cuaderno("python/06-visualizacion.ipynb", "Visualización: matplotlib, seaborn y gráficos interactivos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- construir un gráfico de matplotlib pieza por pieza (figura, ejes, títulos, anotaciones) con la interfaz orientada a objetos;
- elegir el tipo de gráfico según la pregunta;
- usar seaborn para gráficos estadísticos a partir de tablas en formato largo;
- usar escalas logarítmicas y paneles múltiples para datos sesgados y muchos grupos;
- graficar anomalías y combinar series con un índice climático;
- hacer un gráfico interactivo con plotly y guardar figuras listas para publicar.
:::

Equivale a [Visualización](https://mromerot.github.io/curso-de-r/03-visualizacion.html) del Curso de R. Usaremos las **emergencias de 2019 a 2025** ya armonizadas en el cuaderno 05, el **ONI** y la **temperatura global** de la NOAA.
""")

nb.code(r"""
# Descarga el módulo de datos del libro (en Colab no está en la carpeta de trabajo)
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

e = ungrd.cargar_emergencias()          # la primera vez tarda unos segundos
oni = ungrd.cargar_oni().set_index("fecha")
e["anio"] = e["fecha"].dt.year
print(f"{len(e):,} emergencias; ONI hasta {oni.index.max():%Y-%m}")
""")

nb.md(r"""
## 1. Anatomía de una figura

matplotlib tiene dos interfaces. La **orientada a objetos** es la recomendada: `fig, ax = plt.subplots()` crea una **figura** (el lienzo) y uno o varios **ejes** (`ax`, cada panel). Después se llaman métodos sobre `ax`.

| Pieza | Método |
| --- | --- |
| Datos | `ax.plot`, `ax.bar`, `ax.scatter`, `ax.hist`, `ax.fill_between` |
| Textos | `ax.set_title`, `ax.set_xlabel`, `ax.set_ylabel`, `ax.annotate` |
| Escalas | `ax.set_xlim`, `ax.set_yscale("log")`, `ax.xaxis.set_major_formatter` |
| Referencias | `ax.axhline`, `ax.axvspan`, `ax.grid` |
| Leyenda | `ax.legend` |
""")

nb.code(r"""
anual = e.groupby("anio").size()

fig, ax = plt.subplots(figsize=(8, 4))
barras = ax.bar(anual.index, anual.values, color="#4C72B0")
ax.bar_label(barras, fmt="{:,.0f}", fontsize=9)
ax.set_title("Emergencias reportadas a la UNGRD por año")
ax.set_xlabel("")
ax.set_ylabel("Emergencias")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, anual.max() * 1.15)
ax.annotate("Fin de El Niño 2023–24:\nrécord de incendios", xy=(2024, anual[2024] * 1.05), xytext=(2024.9, anual.max() * 1.02),
            ha="center", arrowprops=dict(arrowstyle="->", color="gray"), fontsize=9)
fig.tight_layout()
""")

nb.md(r"""
:::{tip} Consejo: el título dice qué mirar
Un buen título describe el gráfico; uno excelente dice la conclusión. Compare «Emergencias por año» con «2024, año de El Niño, tuvo más emergencias que cualquier otro del periodo». En informes técnicos use el segundo; en exploración, el primero basta.
:::

## 2. Elegir el gráfico según la pregunta

| Pregunta | Gráfico | Ejemplo |
| --- | --- | --- |
| ¿Cómo cambia en el tiempo? | Líneas | Emergencias mensuales |
| ¿Cuál es mayor? | Barras horizontales ordenadas | Departamentos |
| ¿Cómo se distribuye? | Histograma, densidad, cajas | Familias por emergencia |
| ¿Se relacionan dos variables? | Dispersión | ONI e incendios |
| ¿Cómo se reparte un total? | Barras apiladas (mejor que la torta) | Tipos de evento por año |
| ¿Dónde? | Mapa | Cuaderno 08 |
""")

nb.code(r"""
top = e["departamento"].value_counts().head(12).sort_values()

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.barh(top.index, top.values, color="#4C72B0")
ax.set_title("Departamentos con más emergencias, 2019–2025")
ax.set_xlabel("Emergencias")
ax.xaxis.set_major_formatter("{x:,.0f}")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
""")

nb.md(r"""
:::{warning} Error frecuente: barras sin ordenar o con eje truncado
- Ordene las barras por valor, no por orden alfabético: el lector busca el ranking.
- El eje de un gráfico de **barras** debe empezar en 0, porque la longitud de la barra es el dato. En **líneas** se permite recortar el eje.
:::

## 3. Distribuciones sesgadas: la escala logarítmica

En el cuaderno 04 vimos que la mayoría de emergencias afecta a pocas familias y unas pocas afectan a miles. En escala lineal, el histograma es una sola barra pegada al cero.
""")

nb.code(r"""
con_familias = e.loc[e["familias"] > 0, "familias"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.5))
ax1.hist(con_familias, bins=50, color="#4C72B0")
ax1.set_title("Escala lineal")
ax1.set_xlabel("Familias afectadas")

bins = np.logspace(0, np.log10(con_familias.max()), 40)
ax2.hist(con_familias, bins=bins, color="#4C72B0")
ax2.set_xscale("log")
ax2.set_title("Escala logarítmica")
ax2.set_xlabel("Familias afectadas (log)")
for ax in (ax1, ax2):
    ax.set_ylabel("Emergencias")
fig.suptitle(f"{len(con_familias):,} emergencias con al menos una familia afectada")
fig.tight_layout()
""")

nb.md(r"""
## 4. seaborn: gráficos estadísticos desde tablas largas

seaborn trabaja con tablas en **formato largo**: se le indica qué columna va en `x`, cuál en `y` y cuál define el color (`hue`). Calcula por su cuenta agregados, intervalos y leyendas.
""")

nb.code(r"""
sns.set_theme(style="whitegrid", context="notebook")

principales = ["INCENDIO FORESTAL", "MOVIMIENTO EN MASA", "INUNDACION", "VENDAVAL", "CRECIENTE SUBITA"]
sub = e[e["evento"].isin(principales) & (e["familias"] > 0)]

fig, ax = plt.subplots(figsize=(8, 4))
sns.boxplot(data=sub, y="evento", x="familias", hue="evento", order=principales, log_scale=True,
            palette="colorblind", legend=False, ax=ax, fliersize=1.5)
ax.set_title("Familias afectadas por emergencia (solo emergencias con familias afectadas)")
ax.set_xlabel("Familias (escala log)")
ax.set_ylabel("")
fig.tight_layout()
""")

nb.md(r"""
Los incendios forestales son los más numerosos, pero afectan a pocas familias cada uno. Las inundaciones son menos, pero cada una afecta a muchas más. **Contar eventos y medir impacto cuentan historias distintas.**

### Paneles múltiples (*small multiples*)

Cuando hay muchos grupos, varias gráficas pequeñas con los mismos ejes se leen mejor que una sola con diez colores. Es la `facet_wrap` de ggplot2.
""")

nb.code(r"""
mensual = (e[e["evento"].isin(principales)]
             .groupby([pd.Grouper(key="fecha", freq="MS"), "evento"]).size()
             .rename("emergencias").reset_index())

g = sns.relplot(data=mensual, x="fecha", y="emergencias", col="evento", col_wrap=2, col_order=principales,
                kind="line", height=2.2, aspect=2.4, facet_kws={"sharey": False}, color="#4C72B0")
g.set_titles("{col_name}")
g.set_axis_labels("", "Emergencias al mes")
g.figure.suptitle("Emergencias mensuales por tipo, 2019–2025", y=1.02);
""")

nb.md(r"""
:::{tip} Consejo: color accesible
Alrededor del 8 % de los hombres tiene alguna forma de daltonismo. Use paletas pensadas para eso: `"colorblind"` en seaborn, `viridis` y `cividis` para escalas continuas, y una paleta **divergente** (`"RdBu_r"`, `"BrBG"`) cuando los datos tienen un centro con sentido, como una anomalía en torno a cero. Evite combinar rojo y verde como únicos portadores de información.
:::

## 5. Anomalías y su relación con el ENSO

Una **anomalía** es la diferencia respecto a lo normal. Aquí, lo normal es el promedio de cada mes del año: así se quita la estacionalidad, porque enero y febrero siempre tienen más incendios.
""")

nb.code(r"""
incendios = (e[e["evento"] == "INCENDIO FORESTAL"].set_index("fecha")
               .resample("MS").size().rename("incendios").to_frame())
incendios["normal"] = incendios.groupby(incendios.index.month)["incendios"].transform("mean")
incendios["anomalia"] = incendios["incendios"] - incendios["normal"]
incendios = incendios.join(oni)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=[1, 1.3])

ax1.fill_between(incendios.index, incendios["oni"], 0, where=incendios["oni"] >= 0, color="#C44E52", alpha=0.8, label="El Niño (cálido)")
ax1.fill_between(incendios.index, incendios["oni"], 0, where=incendios["oni"] < 0, color="#4C72B0", alpha=0.8, label="La Niña (frío)")
ax1.axhline(0.5, color="gray", lw=0.8, ls="--")
ax1.axhline(-0.5, color="gray", lw=0.8, ls="--")
ax1.set_ylabel("ONI (°C)")
ax1.legend(loc="upper left", fontsize=8, ncols=2)

colores = np.where(incendios["anomalia"] >= 0, "#C44E52", "#4C72B0")
ax2.bar(incendios.index, incendios["anomalia"], width=25, color=colores)
ax2.axhline(0, color="black", lw=0.8)
ax2.set_ylabel("Anomalía de incendios\n(emergencias al mes)")
fig.suptitle("Incendios forestales por encima de lo normal coinciden con El Niño")
fig.tight_layout()
""")

nb.md(r"""
### Dispersión con tendencia
""")

nb.code(r"""
fig, ax = plt.subplots(figsize=(6, 4))
sns.regplot(data=incendios, x="oni", y="anomalia", ax=ax, scatter_kws={"s": 18, "alpha": 0.7}, line_kws={"color": "#C44E52"})
ax.axvline(0, color="gray", lw=0.6)
ax.axhline(0, color="gray", lw=0.6)
ax.set_xlabel("ONI (°C)")
ax.set_ylabel("Anomalía mensual de incendios")
ax.set_title("Un ONI más alto acompaña a más incendios de lo normal")
fig.tight_layout()
""")

nb.md(r"""
La línea de `regplot` es una regresión lineal con su intervalo de confianza del 95 %. **Describe; no prueba causalidad.** En el cuaderno 07 cuantificaremos esta relación.

## 6. Mapa de calor: año × mes
""")

nb.code(r"""
tabla = (e[e["evento"] == "INCENDIO FORESTAL"]
           .assign(mes=lambda d: d["fecha"].dt.month)
           .pivot_table(index="anio", columns="mes", values="evento", aggfunc="size", fill_value=0))

fig, ax = plt.subplots(figsize=(9, 3.5))
sns.heatmap(tabla, cmap="YlOrRd", annot=True, fmt="d", annot_kws={"size": 7}, cbar_kws={"label": "Incendios"}, ax=ax)
ax.set_title("Incendios forestales por año y mes: dos temporadas, enero–marzo y agosto–septiembre")
ax.set_xlabel("Mes")
ax.set_ylabel("")
ax.tick_params(axis="y", rotation=0)
fig.tight_layout()
""")

nb.md(r"""
## 7. Gráficos interactivos con plotly

`plotly.express` tiene una sintaxis parecida a la de seaborn y genera gráficos con zoom, información al pasar el cursor y series que se activan o desactivan desde la leyenda. Funciona en Colab, en Jupyter y en esta web.
""")

nb.code(r"""
import plotly.express as px

t = ungrd.cargar_temperatura_global()
fig = px.bar(t, x="anio", y="anomalia", color="anomalia", color_continuous_scale="RdBu_r",
             color_continuous_midpoint=0, range_color=(-1.3, 1.3),
             labels={"anio": "Año", "anomalia": "Anomalía (°C)"},
             title="Temperatura media global respecto a 1901–2000 (NOAA)")
fig.update_layout(height=380, coloraxis_showscale=False, margin=dict(t=50, b=30, l=40, r=20))
fig.show()
""")

nb.md(r"""
## 8. Guardar figuras para publicar

| Formato | Uso |
| --- | --- |
| **PNG** con `dpi=300` | Documentos de Word y presentaciones |
| **SVG** o **PDF** (vectorial) | Artículos, libros y diseño; se pueden ampliar sin perder calidad |
| **HTML** (plotly: `fig.write_html`) | Páginas web interactivas |
""")

nb.code(r"""
Path("figuras").mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(6, 3))
ax.plot(t["anio"], t["anomalia"], color="#C44E52")
ax.set_title("Anomalía de temperatura global (°C)")
fig.savefig("figuras/temperatura_global.png", dpi=300, bbox_inches="tight")
fig.savefig("figuras/temperatura_global.svg", bbox_inches="tight")
plt.close(fig)

print(sorted(p.name for p in Path("figuras").iterdir()))
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Haga un gráfico de **barras horizontales ordenadas** con los 10 tipos de evento que más **personas** afectaron entre 2019 y 2025 (suma de `personas`). Exprese el eje en millones de personas para que las etiquetas no se monten.
""")
nb.solucion(r"""
pers = e.groupby("evento")["personas"].sum().nlargest(10).sort_values()
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(pers.index, pers.values / 1e6, color="#4C72B0")
ax.set_xlabel("Millones de personas")
ax.set_title("Personas afectadas por tipo de evento, 2019–2025")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
""")

nb.ejercicio(2, r"""
Con seaborn, haga un gráfico de **barras apiladas o agrupadas** del número de emergencias por año para los cinco eventos `principales` (use `sns.countplot` con `hue="evento"` o `pivot_table` + `.plot(kind="bar", stacked=True)`). ¿Qué año se aparta más del resto y por qué evento?
""")
nb.solucion(r"""
(e[e["evento"].isin(principales)]
   .pivot_table(index="anio", columns="evento", values="fecha", aggfunc="size")
   [principales]
   .plot(kind="bar", stacked=True, figsize=(8, 4), colormap="tab10", rot=0,
         title="Emergencias por año y tipo de evento", ylabel="Emergencias", xlabel=""))
plt.legend(fontsize=8, bbox_to_anchor=(1, 1));
# 2024, por los incendios forestales (El Niño 2023–2024); 2022 sube menos, por movimientos en masa e inundaciones (La Niña)
""")

nb.ejercicio(3, r"""
Repita la figura de la sección 5 (ONI arriba, anomalía abajo) para las **inundaciones**. ¿La relación con el ONI tiene el mismo signo que la de los incendios?
""")
nb.solucion(r"""
inu = (e[e["evento"] == "INUNDACION"].set_index("fecha").resample("MS").size().rename("n").to_frame())
inu["anomalia"] = inu["n"] - inu.groupby(inu.index.month)["n"].transform("mean")
inu = inu.join(oni)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
ax1.fill_between(inu.index, inu["oni"], 0, where=inu["oni"] >= 0, color="#C44E52")
ax1.fill_between(inu.index, inu["oni"], 0, where=inu["oni"] < 0, color="#4C72B0")
ax1.set_ylabel("ONI (°C)")
ax2.bar(inu.index, inu["anomalia"], width=25, color=np.where(inu["anomalia"] >= 0, "#4C72B0", "#C44E52"))
ax2.set_ylabel("Anomalía de inundaciones")
fig.suptitle("Las inundaciones por encima de lo normal coinciden con La Niña (signo contrario)")
fig.tight_layout()
""")

nb.ejercicio(4, r"""
**Reto.** Con plotly, haga un gráfico de dispersión interactivo del ONI (x) contra la anomalía mensual de incendios (y), coloreado por año y con la fecha en la información al pasar el cursor (`hover_data`).
""")
nb.solucion(r"""
d = incendios.reset_index().assign(anio=lambda x: x["fecha"].dt.year.astype(str))
fig = px.scatter(d, x="oni", y="anomalia", color="anio", hover_data={"fecha": "|%Y-%m"},
                 labels={"oni": "ONI (°C)", "anomalia": "Anomalía de incendios", "anio": "Año"},
                 title="ONI y anomalía mensual de incendios forestales")
fig.update_layout(height=400)
fig.show()
""")

nb.md(r"""
## Resumen

| Idea | Herramienta |
| --- | --- |
| Construir por piezas | `fig, ax = plt.subplots()` y métodos de `ax` |
| Gráfico según la pregunta | Líneas: tiempo; barras ordenadas: ranking; histograma o cajas: distribución; dispersión: relación |
| Datos sesgados | `set_xscale("log")`, `np.logspace`, `log_scale=True` |
| Muchos grupos | Paneles múltiples (`sns.relplot(col=...)`) |
| Anomalías | Restar lo normal (`groupby(...).transform("mean")`) y usar paleta divergente |
| Interactivo | `plotly.express` |
| Publicar | PNG a 300 dpi, SVG o PDF, HTML |

**Anterior:** [05 pandas II](05-pandas-transformar-combinar.ipynb) · **Siguiente:** [07 Estadística y modelos](07-estadistica-modelos.ipynb).

## Para profundizar

- Wilke, C. O. (2019). *Fundamentals of Data Visualization*. O'Reilly. Versión abierta: <https://clauswilke.com/dataviz/>
- Rougier, N. P. (2021). *Scientific Visualization: Python + Matplotlib*. Abierto: <https://github.com/rougier/scientific-visualisation-book>
- seaborn. *Tutorial*. <https://seaborn.pydata.org/tutorial.html>
- Crameri, F., Shephard, G. E. y Heron, P. J. (2020). The misuse of colour in science communication. *Nature Communications*, 11, 5444. <https://doi.org/10.1038/s41467-020-19160-7>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
