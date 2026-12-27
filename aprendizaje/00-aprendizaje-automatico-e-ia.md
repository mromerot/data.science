---
title: Aprendizaje automático e IA
short_title: Presentación y ruta
subtitle: De la regresión a los agentes, con datos de emergencias de Colombia
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Para quién es esta sección
Para quien ya maneja Python, pandas y la preparación de datos (las secciones [Python](../python/00-python.md) y [Fundamentos de programación y datos](../fundamentos/00-programacion-y-datos.md)) y quiere aprender a construir modelos y, sobre todo, a **evaluarlos** con rigor: saber cuándo un modelo generaliza, cuánta confianza merece una cifra y cuándo un resultado brillante es una trampa.
:::

## Qué tiene de distinto

Cada tema es un cuaderno que se abre en Google Colab y trabaja con **datos abiertos de Colombia**, sobre todo los reportes de emergencias de la UNGRD en [datos.gov.co](https://www.datos.gov.co) y el índice de El Niño de la NOAA. Los casos son problemas de gestión del riesgo: pronosticar emergencias, agrupar municipios, detectar eventos en imágenes. Los conceptos se explican primero con la intuición, después con la fórmula y luego con el código, y siempre se comparan con una línea base.

La ruta cubre los temas de los programas de referencia en ciencia de datos aplicada: aprendizaje supervisado y no supervisado, series de tiempo, aprendizaje profundo, sistemas de recomendación, agentes de IA y ética. Cierra con dos cuadernos prácticos: la API de Claude y la puesta en producción de un modelo.

## Ruta de cuadernos

| # | Cuaderno | Pregunta que responde |
| --- | --- | --- |
| 01 | [Aprendizaje supervisado y evaluación](01-supervisado-evaluacion.ipynb) | ¿Cómo sé si un modelo predice bien datos que nunca vio? |
| 02 | [Clasificación](02-clasificacion.ipynb) | ¿Cómo predigo una categoría y qué métricas no engañan? |
| 03 | [Árboles y ensambles](03-arboles-ensambles.ipynb) | ¿Cómo combinan muchos árboles para predecir mejor? |
| 04 | [Aprendizaje no supervisado](04-no-supervisado.ipynb) | ¿Qué grupos y estructuras hay en datos sin etiquetas? |
| 05 | [Redes y grafos](05-redes-grafos.ipynb) | ¿Qué nodos son centrales y qué comunidades forman? |
| 06 | [Series de tiempo](06-series-tiempo.ipynb) | ¿Cómo pronostico con modelos AR, ARMA y ARIMA? |
| 07 | [Redes neuronales y visión](07-redes-neuronales-vision.ipynb) | ¿Cómo aprende una red y cómo se reutiliza un modelo preentrenado? |
| 08 | [Sistemas de recomendación](08-recomendacion.ipynb) | ¿Cómo sugerir lo relevante con datos dispersos? |
| 09 | [Agentes y RAG](09-agentes-rag.ipynb) | ¿Cómo construyo y evalúo un agente que consulta documentos? |
| 10 | [Ética e IA responsable](10-etica-ia.ipynb) | ¿Cómo detecto sesgos y protejo la privacidad? |
| 11 | [Claude y la API de Anthropic](11-claude-api.ipynb) | ¿Cómo convierto texto libre en datos, y cuándo no hace falta un modelo? |
| 12 | [Llevar un modelo a producción](12-modelo-produccion.ipynb) | ¿Cómo lo publico, lo vigilo y sé cuándo reentrenarlo? |

Cada cuaderno abre con sus objetivos, mezcla explicación, código y ejercicios con solución plegada, y cierra con un resumen y sus fuentes.
