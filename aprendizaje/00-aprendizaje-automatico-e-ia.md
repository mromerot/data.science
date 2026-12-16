---
title: Aprendizaje automático e IA
short_title: Presentación y ruta
subtitle: De la regresión a los agentes, con datos de emergencias de Colombia
authors:
  - name: Mauricio Romero T.
date: 2026-12-15
---

:::{important} Para quién es esta sección
Para quien ya maneja Python, pandas y la preparación de datos (las secciones [Python](../python/00-python.md) y [Fundamentos de programación y datos](../fundamentos/00-programacion-y-datos.md)) y quiere aprender a construir modelos y, sobre todo, a **evaluarlos** con rigor: saber cuándo un modelo generaliza, cuánta confianza merece una cifra y cuándo un resultado brillante es una trampa.
:::

## Qué tiene de distinto

Cada tema es un cuaderno que se abre en Google Colab y trabaja con **datos abiertos de Colombia**, sobre todo los reportes de emergencias de la UNGRD en [datos.gov.co](https://www.datos.gov.co) y el índice de El Niño de la NOAA. Los casos son problemas de gestión del riesgo: pronosticar emergencias, agrupar municipios, detectar eventos en imágenes. Los conceptos se explican primero con la intuición, después con la fórmula y luego con el código, y siempre se comparan con una línea base.

La ruta cubre los temas de los programas de referencia en ciencia de datos aplicada: aprendizaje supervisado y no supervisado, series de tiempo, aprendizaje profundo, sistemas de recomendación, agentes de IA y ética.

## Ruta de cuadernos

| # | Cuaderno | Pregunta que responde | Estado |
| --- | --- | --- | --- |
| 01 | [Aprendizaje supervisado y evaluación](01-supervisado-evaluacion.ipynb) | ¿Cómo sé si un modelo predice bien datos que nunca vio? | Disponible |
| 02 | [Clasificación](02-clasificacion.ipynb) | ¿Cómo predigo una categoría y qué métricas no engañan? | Disponible |
| 03 | [Árboles y ensambles](03-arboles-ensambles.ipynb) | ¿Cómo combinan muchos árboles para predecir mejor? | Disponible |
| 04 | Aprendizaje no supervisado | ¿Qué grupos y estructuras hay en datos sin etiquetas? | En preparación |
| 05 | Redes y grafos | ¿Qué nodos son centrales y qué comunidades forman? | En preparación |
| 06 | Series de tiempo | ¿Cómo pronostico con modelos AR, ARMA y ARIMA? | En preparación |
| 07 | Redes neuronales y visión | ¿Cómo aprende una red y cómo se reutiliza un modelo preentrenado? | En preparación |
| 08 | Sistemas de recomendación | ¿Cómo sugerir lo relevante con datos dispersos? | En preparación |
| 09 | Agentes y RAG | ¿Cómo construyo y evalúo un agente que consulta documentos? | En preparación |
| 10 | Ética e IA responsable | ¿Cómo detecto sesgos y protejo la privacidad? | En preparación |

Cada cuaderno abre con sus objetivos, mezcla explicación, código y ejercicios con solución plegada, y cierra con un resumen y sus fuentes.
