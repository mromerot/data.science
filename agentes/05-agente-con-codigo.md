---
title: "Construir un agente con Claude, ChatGPT y Gemini"
short_title: "5. Con código"
subtitle: "Las mismas herramientas, tres modelos y un ciclo de pocas líneas"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá escribir un agente en Python con cualquiera de los tres proveedores, separar las herramientas del modelo y exigir autorización antes de una acción.
:::

Construiremos un agente que responde preguntas sobre emergencias reportadas en Colombia. Tiene dos herramientas: una **consulta** datos y la otra **guarda** un archivo, con permiso.

Lo que hay que aprender se escribe una sola vez: las herramientas y los controles son **iguales** para los tres. Solo cambia la forma de hablar con cada modelo.

:::{note} Suscripción y API no son lo mismo
Pagar ChatGPT, Claude o Gemini como usuario no equivale a tener acceso para programar. La API se cobra aparte, por uso. Fije un **límite de gasto** en la consola del proveedor antes de empezar. Para practicar sin clave ni costo, [Agentes y RAG](../aprendizaje/09-agentes-rag.ipynb) trae un modelo simulado.
:::

{download}`Descargar todo el código <mi-agente.zip>` · Un ZIP con los archivos de esta lección y de la siguiente. Descomprímalo y trabaje dentro de la carpeta `mi-agente`.

## 1. Las herramientas

Están en `herramientas.py`. Son funciones corrientes: puede probarlas sin ninguna IA.

:::{literalinclude} codigo/herramientas.py
:language: python
:::

Hay cinco decisiones de diseño que sirven para cualquier agente:

- **La descripción es para el modelo.** De ella depende que elija bien la herramienta y sus datos.
- **Una sola puerta.** Todo pasa por `ejecutar`: allí se registra, se revisa y se pide permiso.
- **El permiso está en el código**, no en las instrucciones. El modelo no se lo puede saltar.
- **El error vuelve como texto útil.** «Revise la ortografía» le permite corregirse solo.
- **El agente no elige la carpeta.** Aunque pida guardar en `../../otro-lugar`, el archivo queda en `resumenes/`.

## 2. El ciclo, en cada proveedor

Los tres archivos hacen lo mismo: preguntar, ejecutar lo que el modelo pide, devolver los resultados y repetir hasta ocho veces.

::::{tab-set}
:::{tab-item} Claude
```{literalinclude} codigo/agente_claude.py
:language: python
```

Si el modelo rechaza una petición por seguridad, `fallbacks` la pasa a otro modelo de Claude. Es una función en beta.
:::
:::{tab-item} ChatGPT (OpenAI)
```{literalinclude} codigo/agente_openai.py
:language: python
```

ChatGPT es la aplicación; al programar se usan los modelos GPT por medio de la API de OpenAI.
:::
:::{tab-item} Gemini
```{literalinclude} codigo/agente_gemini.py
:language: python
```

Aquí la conversación queda guardada en Google y se retoma con `previous_interaction_id`; en los otros dos ejemplos la envía completa su programa.
:::
::::

Para ejecutarlo, abra una terminal en la carpeta `mi-agente`:

::::{tab-set}
:::{tab-item} Claude
```bash
pip install anthropic pandas
export ANTHROPIC_API_KEY="..."        # o inicie sesión con: ant auth login
python agente_claude.py "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"
```
:::
:::{tab-item} ChatGPT (OpenAI)
```bash
pip install openai pandas
export OPENAI_API_KEY="..."
python agente_openai.py "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"
```
:::
:::{tab-item} Gemini
```bash
pip install google-genai pandas
export GEMINI_API_KEY="..."
python agente_gemini.py "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"
```
:::
::::

En Windows (PowerShell), cambie `export NOMBRE="..."` por `$env:NOMBRE="..."`.

Los datos correctos son **1** reporte en 2023 y **8** en 2024. Compruébelos en la respuesta y fíjese en las líneas que empiezan con `→`: son el registro de lo que el agente pidió. Después pídale que guarde un resumen y responda `n`: el archivo no debe aparecer.

:::{note} Cómo se probó este código
Los agentes se ejecutaron con las bibliotecas reales de cada proveedor contra un **servidor simulado** en el computador del autor: consultar, pedir permiso, guardar y responder. No se hicieron llamadas pagadas, así que la redacción de las respuestas y el costo dependerán del modelo que use. Los nombres de los modelos son de diciembre de 2026.
:::

## 3. Con menos código

Cada proveedor ofrece una biblioteca que lleva el ciclo por usted. Conviene cuando el agente crece; el ciclo escrito a mano conviene para aprender y para tener control total.

::::{tab-set}
:::{tab-item} Claude
```{literalinclude} codigo/agente_claude_corto.py
:language: python
```

Hay dos caminos más: el [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview), que trae listas herramientas para archivos y terminal, y [Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview), en beta, donde Anthropic aloja el agente.
:::
:::{tab-item} ChatGPT (OpenAI)
```{literalinclude} codigo/agente_openai_corto.py
:language: python
```

`needs_approval=True` hace la pausa para la persona. Esta biblioteca envía a OpenAI un registro de cada ejecución; con datos delicados, desactívelo con `OPENAI_AGENTS_DISABLE_TRACING=1`.
:::
:::{tab-item} Gemini
```{literalinclude} codigo/agente_adk/agent.py
:language: python
```

Este archivo es `agente_adk/agent.py`. Defina la clave con `export GOOGLE_API_KEY="..."` y, desde `mi-agente`, ejecute `adk run agente_adk`. `adk web` abre un chat local para probarlo.
:::
::::

## ¿Cuál elegir?

Los tres sirven. Decida con **sus** tareas, no con una tabla general:

1. Escriba entre 10 y 20 preguntas reales con su respuesta correcta.
2. Páselas por los tres. Como las herramientas son las mismas, solo cambia un archivo.
3. Compare aciertos, costo y tiempo, y repita cada pregunta varias veces, porque las respuestas varían.
4. Mire también dónde pueden procesarse sus datos y qué permite su institución.

Repita la prueba cuando cambie de modelo o de instrucciones.

## Práctica

1. Agregue una herramienta `municipios_con_mas_reportes(departamento, anio)`. ¿Qué tres cosas debe añadir en `herramientas.py`?
2. Pregúntele por «Macondo, Putumayo». ¿Qué debería hacer un buen agente?

:::{dropdown} Respuestas
1. La función, su entrada en `FUNCIONES` y su descripción en `ESQUEMAS`. Como solo lee, no va en `PIDEN_PERMISO`. No hay que tocar los archivos de los agentes.
2. La herramienta devuelve un error claro. El agente debería decir que no encontró el municipio y no inventar una cifra. Si la inventa, refuerce las instrucciones y agregue ese caso a sus preguntas de prueba.
:::

## Fuentes

- Anthropic. (2026). *Tool use with Claude*. <https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview>
- Google. (2026). *Function calling with the Gemini API*. <https://ai.google.dev/gemini-api/docs/function-calling>
- Google. (2026). *Agent Development Kit*. <https://google.github.io/adk-docs/>
- OpenAI. (2026). *Function calling*. <https://developers.openai.com/api/docs/guides/function-calling>
- OpenAI. (2026). *OpenAI Agents SDK*. <https://openai.github.io/openai-agents-python/>
