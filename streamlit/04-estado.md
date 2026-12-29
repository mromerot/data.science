---
title: "Estado: recordar entre ejecuciones"
short_title: "4. Estado"
subtitle: "session_state, funciones de respuesta y direcciones que se pueden compartir"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá guardar información entre ejecuciones con `st.session_state`, evitar la trampa más común de los botones, responder a un control con una función y guardar la vista en la dirección web.
:::

## El problema

El script empieza de cero cada vez. Este contador nunca pasa de 1:

```python
import streamlit as st

cuenta = 0
if st.button("Sumar"):
    cuenta += 1
st.write(cuenta)
```

`st.session_state` es un diccionario que sí sobrevive. Hay uno por cada persona conectada (en rigor, por cada pestaña abierta) y se pierde al recargar la página:

```python
import streamlit as st

if "cuenta" not in st.session_state:      # solo la primera vez
    st.session_state.cuenta = 0
if st.button("Sumar"):
    st.session_state.cuenta += 1
st.write(st.session_state.cuenta)
```

## La trampa del botón

`st.button` devuelve `True` **solo en la ejecución que él provocó**. En este código, el deslizador desaparece apenas alguien lo mueve, porque esa nueva ejecución ya no viene del botón:

```python
import streamlit as st

if st.button("Calcular"):
    n = st.slider("Años", 1, 10, 3)
    st.write(f"Proyección a {n} años")
```

Hay dos soluciones: un `st.toggle`, que conserva su valor, o anotar en el estado que ya se presionó.

```python
import streamlit as st

if st.button("Calcular"):
    st.session_state.calculado = True
if st.session_state.get("calculado"):
    n = st.slider("Años", 1, 10, 3)
    st.write(f"Proyección a {n} años")
```

## Una lista de seguimiento

Esta app guarda una lista de municipios. Reúne tres ideas: estado, funciones de respuesta (*callbacks*) y parámetros en la dirección.

:::{literalinclude} apps/04_estado.py
:language: python
:::

:::{anywidget} interactivos/app-viva.mjs
{"app": "04_estado.py", "archivos": ["datos/emergencias.csv.gz"], "alto": 560}
:::

:::{figure} images/04-estado.png
:alt: Lista de municipios en seguimiento con Mocoa, 45 reportes, y Leticia, 44 reportes, cada uno con un botón Quitar.
:width: 80%
La app abierta con `?ver=Mocoa+(Putumayo)&ver=Leticia+(Amazonas)`: la lista llega armada desde la dirección.
:::

**Funciones de respuesta.** `on_change` y `on_click` reciben una función que se ejecuta **antes** que el resto del script. Por eso, al presionar «Quitar», la lista ya sale corregida. También es el único momento en que se puede cambiar por código el valor de un control que tiene `key`: hacerlo después de dibujarlo produce un error.

**`key`.** Conecta el control con `st.session_state`. Además distingue controles iguales: aquí hay un botón «Quitar» por municipio, y cada uno necesita su propia clave.

**`st.query_params`.** Lo que se guarda en la dirección sobrevive a la recarga y se puede enviar por correo. Es visible para cualquiera, así que nunca ponga ahí claves ni datos personales.

| ¿Dónde guardo esto? | Dura | Lo ve |
| --- | --- | --- |
| Variable normal | Una ejecución | Nadie más |
| `st.session_state` | Hasta cerrar o recargar la pestaña | Solo esa persona |
| `st.query_params` | Mientras exista el enlace | Quien tenga el enlace |
| Base de datos o archivo externo | Hasta que se borre | Según los permisos |

## Práctica

1. Agregue un botón «Vaciar la lista» que solo aparezca si hay municipios.
2. Limite la lista a cinco municipios y avise cuando se llegue al máximo.

:::{dropdown} Respuestas
**1.** Con una función de respuesta:

```python
def vaciar():
    st.session_state.lista = []

if st.session_state.lista:
    st.button("Vaciar la lista", on_click=vaciar)
```

**2.** Desactive el selector con `disabled=len(st.session_state.lista) >= 5` y muestre un `st.caption` que lo explique. Es mejor que dejar elegir y luego rechazar.
:::

## Fuentes

- Streamlit. (2026). *Add statefulness to apps*. <https://docs.streamlit.io/develop/concepts/architecture/session-state>
- Streamlit. (2026). *Button behavior and examples*. <https://docs.streamlit.io/develop/concepts/design/buttons>
