---
title: "Introducción a Streamlit"
short_title: "1. Primera app"
subtitle: "Qué es, cuándo conviene, cómo se instala y cómo funciona por dentro"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá explicar qué es Streamlit y cuándo conviene usarlo, instalarlo, abrir su primera app y predecir qué parte del programa se ejecuta cuando alguien mueve un control.
:::

## ¿Qué es Streamlit?

**[Streamlit](https://streamlit.io/)** es una biblioteca de Python, de código abierto, que convierte un script en una aplicación web. Usted escribe solo Python: no hace falta HTML, CSS ni JavaScript. Cada control (un deslizador, una lista, un botón) es una función que devuelve el valor que eligió la persona.

Sirve para que alguien que no programa use su análisis: explorar una tabla, probar un modelo o revisar datos antes de publicarlos.

| Si necesita… | Conviene |
| --- | --- |
| Explorar datos usted mismo y dejar el razonamiento escrito | Un [cuaderno](../google-colab/01-Introduccion-Colab.ipynb) |
| Que otras personas filtren, suban archivos o usen un modelo | **Streamlit** |
| Mostrar cifras públicas que cambian poco, sin mantener un servidor | Una página estática, como el tablero del [cuaderno 12 de Aprendizaje](../aprendizaje/12-modelo-produccion.ipynb) |
| Que otro programa consulte sus resultados | Una API, por ejemplo con FastAPI (mismo cuaderno 12) |

## Instalar

Streamlit 1.69, la versión de esta sección, necesita Python 3.11 o posterior.

1. Descargue {download}`mis-apps.zip <mis-apps.zip>` (600 KB) y descomprímalo. Trae las apps de todas las lecciones y sus datos: 39 224 emergencias reportadas a la UNGRD entre 2019 y 2025.
2. Abra una terminal en la carpeta `mis-apps`, cree un entorno virtual e instale Streamlit:

::::{tab-set}
:::{tab-item} macOS y Linux
```bash
cd mis-apps
python3 -m venv .venv
source .venv/bin/activate
pip install streamlit
```
:::
:::{tab-item} Windows (PowerShell)
```powershell
cd mis-apps
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install streamlit
```
:::
::::

Compruebe la instalación con `streamlit hello`, que abre una app de demostración. Para detener cualquier app, presione {kbd}`Ctrl`+{kbd}`C` en la terminal.

## La primera app

Un milímetro de lluvia sobre un metro cuadrado es un litro de agua. Con eso basta para una app útil. Este es el archivo `01_hola.py`:

:::{literalinclude} apps/01_hola.py
:language: python
:::

Ábrala desde la terminal, en la carpeta `mis-apps` y con el entorno activado:

```bash
streamlit run 01_hola.py
```

El navegador se abre en `http://localhost:8501`. No funciona con `python 01_hola.py`: Streamlit necesita su propio servidor.

Pruébela aquí mismo:

:::{anywidget} interactivos/app-viva.mjs
{"app": "01_hola.py", "alto": 520}
:::

:::{figure} images/01-hola.png
:alt: App con un deslizador de lluvia en 40 milímetros, un campo de área del techo en 60 metros cuadrados y el resultado, 2400 litros.
:width: 80%
La app con sus valores iniciales: 40 mm sobre 60 m² son 2400 litros.
:::

:::{tip} Trabaje con las dos ventanas a la vista
Deje el editor a un lado y el navegador al otro. Al guardar el archivo, Streamlit detecta el cambio y ofrece **Rerun** o **Always rerun**. Con la segunda opción, la app se actualiza cada vez que guarda.
:::

## La idea que lo explica todo: el script se vuelve a ejecutar

Cuando alguien mueve un control, Streamlit **ejecuta el script completo otra vez, de arriba abajo**, y actualiza la pantalla con el resultado.

```{mermaid}
flowchart LR
    A["Alguien mueve el deslizador"] --> B["El script corre completo, de arriba abajo"]
    B --> C["st.slider devuelve el valor nuevo"]
    C --> D["La pantalla se actualiza"]
    D --> A
```

De ahí salen casi todas las reglas de esta sección:

- **No hay que conectar nada.** `litros = lluvia * area` usa siempre los valores actuales, porque se vuelve a calcular.
- **El orden del código es el orden en la pantalla.**
- **Las variables normales no se conservan** entre una ejecución y la siguiente. Para recordar algo se usa el [estado de la sesión](04-estado.md).
- **Lo lento se repite**, a menos que use la [caché](05-cache-rendimiento.md).

## Práctica

1. Agregue un control para el **coeficiente de escorrentía**: la parte de la lluvia que de verdad llega al tanque (entre 0,5 y 1,0; un techo de zinc ronda 0,9).
2. Antes de ejecutarla, prediga qué pasa si mueve la línea de `st.metric` al principio del archivo.

:::{dropdown} Respuestas
**1.** Agregue el control y úselo en la cuenta:

```python
import streamlit as st

lluvia = st.slider("Lluvia del día (mm)", 0, 200, 40)
area = st.number_input("Área del techo (m²)", 1, 5000, 60)
coef = st.slider("Coeficiente de escorrentía", 0.5, 1.0, 0.9, 0.05)
st.metric("Agua recogida", f"{lluvia * area * coef:.0f} litros")
```

**2.** Falla con `NameError`: el script corre de arriba abajo y `litros` todavía no existe. Para mostrar arriba algo que se calcula abajo, reserve el lugar con `hueco = st.empty()` y llénelo después con `hueco.metric(...)`.
:::

## Ruta de esta sección

| Página | Qué aprenderá |
| --- | --- |
| [2. Mostrar datos](02-mostrar-datos.md) | Texto, cifras, tablas, gráficos y mapas. |
| [3. Controles](03-controles.md) | Filtros, formularios, archivos y descargas. |
| [4. Estado](04-estado.md) | Recordar cosas entre ejecuciones y compartir una vista por su dirección. |
| [5. Caché y rendimiento](05-cache-rendimiento.md) | No repetir lo lento. |
| [6. Un tablero completo](06-tablero.md) | Varias páginas, distribución y tema, con siete años de emergencias. |
| [7. Probar y publicar](07-probar-publicar.md) | Pruebas automáticas, claves y las opciones para ponerla en internet. |

## Fuentes

- Streamlit. (2026). *Basic concepts of Streamlit*. <https://docs.streamlit.io/get-started/fundamentals/main-concepts>
- Streamlit. (2026). *Install Streamlit*. <https://docs.streamlit.io/get-started/installation>
- UNGRD. *Emergencias UNGRD* [conjuntos de datos, 2019–2025]. Datos Abiertos Colombia. <https://www.datos.gov.co>
