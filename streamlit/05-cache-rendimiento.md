---
title: "Caché y rendimiento"
short_title: "5. Caché y rendimiento"
subtitle: "No repetir lo lento: cache_data, cache_resource y fragmentos"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá decidir entre `st.cache_data` y `st.cache_resource`, fijar cuándo se vence una copia y usar un fragmento para volver a ejecutar solo una parte de la app.
:::

## Medir primero

Si el script lee un archivo, lo lee en **cada** ejecución. Esta app mide cuánto cuesta:

:::{literalinclude} apps/05_cache.py
:language: python
:::

:::{figure} images/05-cache.png
:alt: Dos cifras, 71 milisegundos sin caché y 3 milisegundos con caché, y debajo un buscador de municipios.
:width: 80%
Desde la segunda ejecución, la lectura pasa de 71 a 3 ms en el computador donde se hizo la prueba. En el suyo cambiará.
:::

Setenta milésimas no se notan. Una descarga de diez segundos, sí, y es la misma línea: `@st.cache_data`.

## Dos cachés distintas

| | `st.cache_data` | `st.cache_resource` |
| --- | --- | --- |
| Para | **Datos**: tablas, listas, resultados | **Recursos**: un modelo, una conexión a una base de datos |
| Devuelve | Una copia en cada llamada | Siempre el mismo objeto, compartido por todas las sesiones |
| Si modifica el resultado | No afecta a los demás | Lo cambia **para todos** |

Streamlit reconoce una llamada repetida por el **código de la función y sus argumentos**. Si cambia alguno, calcula de nuevo.

```python
import pandas as pd
import streamlit as st

URL = "https://www.datos.gov.co/resource/2343-nuqp.csv?$limit=20000"


@st.cache_data(ttl="6h", show_spinner="Consultando datos.gov.co…")
def reportes_2025():
    return pd.read_csv(URL, dtype=str)


try:
    st.dataframe(reportes_2025().head(50))
except OSError as error:                       # sin conexión o el portal caído
    st.error(f"datos.gov.co no responde ({error}). Intente en unos minutos.")
```

- **`ttl`** es el tiempo de vida. Póngalo siempre que los datos cambien en su origen: sin él, la app puede mostrar cifras viejas durante semanas.
- **Los errores no se guardan.** Si la descarga falla, la siguiente ejecución vuelve a intentarlo.
- **`max_entries`** limita cuántos resultados se conservan. Úselo si los argumentos pueden tomar muchos valores.

Con un modelo:

```python
import joblib
import streamlit as st


@st.cache_resource
def cargar_modelo():
    return joblib.load("modelo.joblib")
```

:::{warning} La caché es de todos
Por defecto, la caché es global. Si una función con caché devuelve datos privados de una persona, inclúyala como argumento o use `scope="session"`. De lo contrario, otra podría verlos.
:::

## Fragmentos: ejecutar solo una parte

Una función con `@st.fragment` se ejecuta sola cuando alguien usa un control **que está dentro de ella**. En la app de arriba, buscar un municipio cambia la hora del fragmento, pero no la de la ejecución completa.

Con `run_every` se repite sola, sin que nadie toque nada:

```python
from datetime import datetime

import streamlit as st


@st.fragment(run_every="10s")
def reloj():
    st.metric("Hora del servidor", f"{datetime.now():%H:%M:%S}")


reloj()
```

Dos límites: durante la ejecución de un fragmento se ignora lo que devuelve la función (use el estado), y no se puede combinar con la caché en la misma función.

## Si la app va lenta

1. **Mida** qué parte tarda, como en el ejemplo.
2. **Reduzca los datos** antes de guardarlos: solo las columnas y filas que usa. [Parquet](../fundamentos/09-almacenamiento-datos.ipynb) se lee más rápido que CSV.
3. **Ponga caché** a la lectura y a los cálculos pesados.
4. **Agrupe** los filtros en un formulario.
5. **Aísle** en un fragmento lo que cambia solo.

## Práctica

1. ¿Por qué la primera ejecución muestra casi el mismo tiempo en las dos cifras?
2. Alguien guardó un modelo con `st.cache_data`. Funciona, pero cada clic tarda. ¿Por qué?

:::{dropdown} Respuestas
**1.** La primera vez la caché está vacía: hay que leer el archivo y, además, guardar la copia.

**2.** `cache_data` entrega una copia nueva en cada ejecución, y copiar un modelo grande toma tiempo y memoria. Un modelo es un recurso: use `st.cache_resource`.
:::

## Fuentes

- Streamlit. (2026). *Caching overview*. <https://docs.streamlit.io/develop/concepts/architecture/caching>
- Streamlit. (2026). *Working with fragments*. <https://docs.streamlit.io/develop/concepts/architecture/fragments>
