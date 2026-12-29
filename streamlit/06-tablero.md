---
title: "Un tablero completo"
short_title: "6. Un tablero completo"
subtitle: "Varias páginas, distribución y tema con siete años de emergencias"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá organizar una app en varios archivos y páginas, compartir filtros entre ellas, distribuir el contenido en columnas y tarjetas, y darle los colores de su institución.
:::

## Lo que vamos a construir

:::{figure} images/06-panorama.png
:alt: Página Panorama del tablero con filtros de año y departamento, tres cifras comparadas con 2024, la línea mensual de 2025 en azul sobre los demás años en gris y barras por tipo de evento.
Página «Panorama»: tres cifras, la forma del año frente a los demás y los tipos de evento.
:::

:::{figure} images/06-municipios.png
:alt: Página Municipios con la fila de Puerto Carreño marcada, el mapa centrado en ese municipio y debajo la lista de sus 131 reportes.
Página «Municipios»: al marcar una fila, el mapa se acerca y aparece el detalle.
:::

## Los archivos

```text
mis-apps/
├── datos/
│   └── emergencias.csv.gz
└── tablero/
    ├── app.py                  ← entrada: páginas y filtros
    ├── datos.py                ← lectura y cálculos, sin pantalla
    ├── paginas/
    │   ├── panorama.py
    │   ├── municipios.py
    │   └── metodologia.py
    ├── .streamlit/config.toml  ← tema
    ├── requirements.txt
    └── test_tablero.py         ← pruebas (página 7)
```

Todos vienen en el `mis-apps.zip` de la [página 1](01-introduccion-streamlit.md).

## La entrada

:::{literalinclude} apps/tablero/app.py
:language: python
:::

`st.navigation` recibe las páginas y devuelve la que está abierta. `pagina.run()` la ejecuta. Todo lo demás de `app.py` corre en **cada** página: por eso los filtros van ahí. Si estuvieran en una página, perderían su valor al salir de ella.

## Los datos, aparte

:::{literalinclude} apps/tablero/datos.py
:language: python
:::

Este archivo no dibuja nada. Así las cuentas se pueden [probar](07-probar-publicar.md) sin abrir la app, y las tres páginas usan las mismas.

## Panorama

:::{literalinclude} apps/tablero/paginas/panorama.py
:language: python
:::

- **`st.columns([3, 2])`** reparte el ancho en proporción 3 a 2. `st.container(border=True)` dibuja la tarjeta.
- **Color para lo que se mira, gris para comparar.** Siete líneas de siete colores obligarían a ir y volver de la leyenda.
- **`delta_color="off"`** deja el cambio en gris. Con el valor por defecto, tener menos muertes saldría en rojo. Y pintar de verde «menos reportes» diría que es una buena noticia, cuando puede ser que se reportó menos.
- **Altair** resuelve lo que faltaba en la [página 2](02-mostrar-datos.md): rótulos completos y números sin la coma inglesa.

## Municipios

:::{literalinclude} apps/tablero/paginas/municipios.py
:language: python
:::

Con `on_select="rerun"`, la tabla se vuelve un control: devuelve las filas marcadas. La `key` incluye el año y el departamento para que, al cambiar un filtro, no quede marcada una fila de la tabla anterior.

## Metodología

:::{literalinclude} apps/tablero/paginas/metodologia.py
:language: python
:::

No la omita. Un tablero circula sin quien lo hizo, y es el único lugar donde se explica qué **no** dicen las cifras.

(sec-tema-streamlit)=
## El tema

Los colores y las letras se cambian en `tablero/.streamlit/config.toml`, sin CSS:

:::{literalinclude} apps/tablero/.streamlit/config.toml
:language: toml
:::

`[theme.light]` y `[theme.dark]` ajustan cada modo por separado. La persona elige el modo en el menú **⋮** de la app. Revise los dos antes de publicar.

:::{warning} El punto inicial importa
La carpeta se llama `.streamlit`, con punto. En macOS y Linux queda oculta en el explorador de archivos. En macOS se muestra con {kbd}`Cmd`+{kbd}`Shift`+{kbd}`.`.
:::

## Abrirlo

```bash
cd tablero
streamlit run app.py
```

## Práctica

1. Agregue una cuarta página, «Comparar», con la línea mensual de dos departamentos.
2. En 2019 las cifras no muestran el cambio. ¿Dónde se decide eso en el código?

:::{dropdown} Respuestas
**1.** Cree `paginas/comparar.py` y agréguela a la lista de `st.navigation`:

```python
import streamlit as st

from datos import AZUL, cargar

e = cargar()
e = e[e["anio"] == st.session_state.anio]
nombres = sorted(e["departamento"].unique())
a = st.selectbox("Primero", nombres, index=0)
b = st.selectbox("Segundo", nombres, index=1)
st.title(f"{a} y {b}, {st.session_state.anio}")
if a == b:
    st.info("Elija dos departamentos distintos.")
    st.stop()
t = e[e["departamento"].isin([a, b])].groupby(["mes", "departamento"]).size().unstack(fill_value=0)
st.line_chart(t[[a, b]], color=[AZUL, "#c8811a"], x_label="mes", y_label="reportes")
```

**2.** En `resumen()`: los datos empiezan en 2019, así que `previo` es `None` y no hay con qué comparar. `panorama.py` recibe ese `None` y no dibuja el cambio.
:::

## Fuentes

- Streamlit. (2026). *Define multipage apps with `st.Page` and `st.navigation`*. <https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation>
- Streamlit. (2026). *Theming overview*. <https://docs.streamlit.io/develop/concepts/configuration/theming>
- UNGRD. *Emergencias UNGRD* [conjuntos de datos, 2019–2025]. Datos Abiertos Colombia. <https://www.datos.gov.co>
