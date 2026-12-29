---
title: "Controles: que la persona elija"
short_title: "3. Controles"
subtitle: "Filtros, formularios, archivos y descargas"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá elegir el control adecuado para cada pregunta, construir un explorador con filtros, manejar el caso en que no queda ningún dato y agrupar controles en un formulario.
:::

## Qué control usar

| La persona debe… | Control | Devuelve |
| --- | --- | --- |
| Elegir una opción de una lista larga | `st.selectbox` | La opción |
| Elegir una entre dos a cinco opciones | `st.segmented_control` o `st.radio` | La opción |
| Elegir varias | `st.multiselect` o `st.pills(selection_mode="multi")` | Una lista |
| Elegir un número o un rango | `st.slider`, `st.number_input` | Número o tupla |
| Elegir una fecha | `st.date_input` | Fecha o tupla |
| Encender o apagar algo | `st.toggle`, `st.checkbox` | `True` o `False` |
| Escribir | `st.text_input`, `st.text_area` | Texto |
| Subir un archivo | `st.file_uploader` | El archivo, o `None` |
| Ordenar que algo ocurra | `st.button` | `True` solo en esa ejecución |

## Un explorador con filtros

:::{literalinclude} apps/03_controles.py
:language: python
:::

:::{anywidget} interactivos/app-viva.mjs
{"app": "03_controles.py", "archivos": ["datos/emergencias.csv.gz"], "alto": 680}
:::

Lo que conviene copiar de este ejemplo:

- **Los filtros van en la barra lateral** (`with st.sidebar:`), y los resultados, en el centro.
- **Vacío significa «todos».** Es mejor que empezar con 33 departamentos marcados. El `placeholder` lo aclara.
- **El caso sin datos está previsto.** Si los filtros no dejan nada, la app lo explica y `st.stop()` detiene la ejecución ahí. Sin eso saldría un gráfico vacío.
- **`utf-8-sig`** hace que Excel muestre bien las tildes del CSV descargado.
- **`on_click="ignore"`** evita que la app se ejecute de nuevo solo por descargar.

## Formularios: decidir todo y luego calcular

Con filtros sueltos, cada cambio ejecuta el script. Si el cálculo es lento o los datos se guardan, agrupe los controles en un formulario. Nada ocurre hasta presionar el botón:

```python
import streamlit as st

with st.form("reporte", clear_on_submit=True):
    municipio = st.text_input("Municipio")
    personas = st.number_input("Personas afectadas", min_value=0, step=1)
    enviado = st.form_submit_button("Guardar")

if enviado:
    if not municipio.strip():
        st.error("Falta el municipio.")
    else:
        st.success(f"{municipio}: {personas} personas afectadas.")
```

## Recibir un archivo

```python
import pandas as pd
import streamlit as st

archivo = st.file_uploader("Suba un CSV", type="csv")
if archivo is None:
    st.info("Esperando el archivo.")
    st.stop()

try:
    t = pd.read_csv(archivo)
except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
    st.error(f"No pude leer el archivo: {error}")
    st.stop()

st.write(f"{len(t)} filas y {t.shape[1]} columnas")
st.dataframe(t.head(20))
```

:::{warning} El archivo viaja al servidor
En su computador, el servidor es usted. En una app publicada, el archivo llega a una máquina ajena. No pida datos personales sin necesidad, y dígale a la persona qué hará con lo que suba.
:::

## Práctica

1. Agregue al explorador un interruptor «Solo con personas afectadas».
2. ¿Qué pasa si quita el bloque `if f.empty:` y filtra un departamento y un evento que no coincidan?

:::{dropdown} Respuestas
**1.** Dentro de la barra lateral, agregue el interruptor; después de los demás filtros, úselo:

```python
solo = st.toggle("Solo con personas afectadas")
# ...
if solo:
    f = f[f["personas"] > 0]
```

**2.** La app no falla, pero muestra un gráfico vacío y «0 reportes seleccionados». Quien la usa no sabe si eligió mal o si la app se dañó.
:::

## Fuentes

- Streamlit. (2026). *API reference: Input widgets*. <https://docs.streamlit.io/develop/api-reference/widgets>
- Streamlit. (2026). *Using forms*. <https://docs.streamlit.io/develop/concepts/architecture/forms>
