---
title: "Mostrar datos"
short_title: "2. Mostrar datos"
subtitle: "Texto, cifras, tablas, gráficos y mapas"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá mostrar un conjunto de datos con cifras, gráficos, un mapa y una tabla, y elegir entre los gráficos rápidos de Streamlit y una biblioteca como Altair.
:::

## Las piezas

| Para mostrar… | Use | Nota |
| --- | --- | --- |
| Títulos | `st.title`, `st.header`, `st.subheader` | Un solo `st.title` por página |
| Texto con formato | `st.markdown` | Acepta enlaces, listas y fórmulas |
| Cualquier cosa, rápido | `st.write` | Reconoce texto, tablas, figuras y más |
| Una cifra | `st.metric` | Con `delta` muestra el cambio |
| Una tabla que se ordena y se busca | `st.dataframe` | Se ajusta con `column_config` |
| Una tabla corta y fija | `st.table` | |
| Un gráfico simple | `st.line_chart`, `st.bar_chart`, `st.scatter_chart` | Reciben la tabla directamente |
| Un gráfico a la medida | `st.altair_chart`, `st.plotly_chart`, `st.pyplot` | Reciben la figura ya hecha |
| Puntos en un mapa | `st.map` | Para capas y polígonos, `st.pydeck_chart` |
| Avisos | `st.info`, `st.success`, `st.warning`, `st.error` | |

## Un año de emergencias en una página

Esta app usa casi todas. Está en la carpeta `mis-apps`, que descargó en la [página 1](01-introduccion-streamlit.md). Ábrala con `streamlit run 02_datos.py`:

:::{literalinclude} apps/02_datos.py
:language: python
:::

:::{figure} images/02-datos.png
:alt: Página con tres cifras de 2024 (10 561 reportes, 2 047 887 personas afectadas y 370 muertes), una línea por mes, barras por tipo de evento, un mapa de Colombia con círculos y una tabla de municipios.
La app completa. En 2024 los incendios forestales fueron 7368 de los 10 561 reportes, y enero fue el mes con más casos.
:::

Fíjese en cuatro decisiones:

- **La ruta del archivo** se arma con `Path(__file__).parent`. Así la app encuentra los datos sin importar desde qué carpeta se abra, también cuando la publique.
- **`dtype={"divipola": str}`** conserva los ceros a la izquierda. Antioquia es `05`, no `5`.
- **El radio usa la raíz cuadrada** de los reportes. Lo que el ojo compara es el área del círculo, no el radio.
- **Un solo color.** Las barras ya están rotuladas. Un color distinto por barra no agrega información.

:::{warning} Los números salen con formato inglés
En los ejes, `1,000` significa mil. `st.line_chart` y `st.bar_chart` no permiten cambiarlo, y tampoco evitan que se corten los rótulos largos, como «Movimiento en m…». Cuando eso importe, use Altair: en el [tablero de la página 6](06-tablero.md) está resuelto.
:::

## Ajustar las columnas de una tabla

`column_config` cambia cómo se **ve** una columna, sin tocar los datos:

```python
import pandas as pd
import streamlit as st

t = pd.DataFrame({
    "municipio": ["Mocoa", "Leticia"],
    "fecha": pd.to_datetime(["2025-10-19", "2025-12-05"]),
    "avance": [0.4, 0.85],
    "ficha": ["https://www.datos.gov.co", "https://www.datos.gov.co"],
})
st.dataframe(t, hide_index=True, column_config={
    "fecha": st.column_config.DateColumn("Último reporte", format="DD/MM/YYYY"),
    "avance": st.column_config.ProgressColumn("Avance", format="percent", min_value=0, max_value=1),
    "ficha": st.column_config.LinkColumn("Ficha", display_text="abrir"),
})
```

Convierta las fechas a texto solo si ya no va a ordenarlas: `05/12/2025` como texto queda antes que `19/10/2025`.

## Práctica

1. Cambie la app para que muestre 2023. ¿Cuántas líneas tuvo que tocar? ¿Cómo lo reduciría a una?
2. Muestre los reportes por mes con un gráfico de barras y diga cuál de los dos prefiere.

:::{dropdown} Respuestas
**1.** El año aparece en el filtro, en el título de la página y en el de la pestaña. Defina `ANIO = 2023` al principio y úselo en los tres. El paso siguiente es que lo elija la persona con un control: es el tema de la [página 3](03-controles.md).

**2.** Reemplace `st.line_chart` por `st.bar_chart`. La línea resalta la tendencia. Las barras facilitan comparar un mes con otro. Con doce puntos sirven las dos.
:::

## Fuentes

- Streamlit. (2026). *API reference: Chart elements*. <https://docs.streamlit.io/develop/api-reference/charts>
- Streamlit. (2026). *Column configuration*. <https://docs.streamlit.io/develop/api-reference/data/st.column_config>
