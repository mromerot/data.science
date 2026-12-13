---
title: Agentes, planes y artefactos
short_title: 2. Agentes y artefactos
subtitle: Cómo pedir trabajo a un agente, revisar lo que propone y controlar lo que puede hacer
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Objetivos
Al terminar esta página podrá:

- pedirle una tarea a un agente con un buen enunciado;
- usar `/plan` para revisar el plan antes de que el agente actúe;
- comentar artefactos y elegir los permisos adecuados;
- aceptar o descartar los cambios del agente.
:::

## Cómo se escribe una buena instrucción

Un agente trabaja mejor cuando sabe **qué** quiere usted, **con qué** datos, **cómo** reconocer un buen resultado y **qué no** debe hacer. Compare:

| Instrucción débil | Instrucción útil |
| --- | --- |
| «Analiza estos datos» | «Con `datos/emergencias_2025.csv`, cuenta las emergencias por departamento y por tipo de evento, guarda las tablas en `salidas/` y haz un gráfico de barras de los 10 departamentos con más familias afectadas. No modifiques el CSV original.» |

En el cuadro de mensajes:

- `@` menciona un archivo o una carpeta para darle contexto al agente.
- `/` abre los comandos.
- El botón **+** adjunta imágenes o archivos.

## Comandos principales

| Comando | Qué hace |
| --- | --- |
| `/plan <objetivo>` | El agente analiza el proyecto, le hace preguntas y escribe un **plan de implementación** que usted revisa antes de que haga cambios. |
| `/grill-me` | El agente lo entrevista para precisar el diseño antes de empezar. |
| `/goal <objetivo>` | El agente trabaja hasta terminar, sin pedirle información intermedia. |
| `/browser` | Usa el **subagente de navegador** para abrir páginas, hacer clic y tomar capturas. |
| `/schedule` | Programa una tarea para una fecha o con repetición (cron). |
| `/compact` | Resume la conversación para liberar contexto. |

Fuente: [documentación de Antigravity](https://antigravity.google/docs).

## El flujo con `/plan`

Para cualquier tarea que modifique varios archivos, empiece con `/plan`. El proceso tiene cuatro fases ([Plan](https://antigravity.google/docs/plan)):

1. **Análisis.** El agente lee los archivos del proyecto.
2. **Aclaración.** Le hace preguntas si algo es ambiguo.
3. **Plan.** Crea el artefacto **Implementation Plan**: objetivo, archivos que va a crear o modificar (`[NEW]`, `[MODIFY]`) y las diferencias de código propuestas.
4. **Revisión.** Usted lee el plan. Para pedir un cambio, **seleccione un texto del plan y escriba un comentario**: los comentarios aparecen como una etiqueta (por ejemplo, **2 Comments**) sobre el cuadro de mensajes y se envían con su siguiente mensaje. Cuando esté de acuerdo, pulse **Proceed**.

:::{figure} images/artifact-implementation-plan.png
:alt: Conversación con el comando /plan a la izquierda y el plan de implementación con diferencias de código a la derecha
:width: 100%

Un plan de implementación con el botón **Proceed**. A la derecha, la lista de artefactos de la conversación. Fuente: documentación oficial de Antigravity.
:::

Al terminar, el agente escribe un **Walkthrough**: un resumen de lo que cambió, cómo lo verificó y, si usó el navegador, capturas o grabaciones. La lista de tareas (`task.md`) muestra qué pasos completó.

:::{figure} images/artifact-walkthrough.png
:alt: Conversación terminada con la tarjeta Walkthrough y el resumen del trabajo en el panel derecho
:width: 100%

El artefacto **Walkthrough** al final de una tarea. Abajo, el contador de archivos cambiados y el botón **Review**. Fuente: documentación oficial de Antigravity.
:::

### Política de revisión de planes

En **Settings → General → Plan Review Policy** se elige cuándo se detiene el agente ([Artifact review](https://antigravity.google/docs/artifact-review/)):

- **Always Ask** (recomendada): el agente espera su aprobación antes de ejecutar un plan.
- **Always Proceed**: el agente sigue sin esperar. Los planes que usted pide con `/plan` igual se presentan para revisión.

## Permisos: qué puede hacer el agente sin preguntar

Un agente que ejecuta comandos puede borrar archivos o instalar paquetes. Antigravity controla esto con **preajustes** y **reglas** ([Permissions](https://antigravity.google/docs/permissions)).

### Preajustes

Se configuran en **Settings → General → Global Permissions → Permission Preset**. También se pueden elegir por proyecto o desde el selector del cuadro de mensajes.

| Preajuste | Comportamiento | Cuándo usarlo |
| --- | --- | --- |
| **Request Review** (por defecto) | Pide su aprobación para las acciones sensibles y usa un *sandbox* cuando está disponible. | Siempre que esté aprendiendo o trabaje con datos importantes. |
| **Auto** | Aprueba solo lo que considera seguro. | En proyectos de prueba que conoce bien. |
| **Turbo** | Desactiva el *sandbox* de la terminal y da acceso total. | Casi nunca: solo en una carpeta desechable. |

:::{figure} images/permissions-preset-settings.png
:alt: Ajuste Permission Preset con las opciones Request Review, Auto y Turbo
:width: 80%

Selector de preajuste de permisos. Fuente: documentación oficial de Antigravity.
:::

### Reglas *Deny*, *Ask* y *Allow*

Además del preajuste, puede escribir reglas con la forma `acción(objetivo)`. Si dos reglas chocan, **Deny gana a Ask, y Ask gana a Allow**. Las acciones posibles son `read_file`, `write_file`, `read_url`, `execute_url`, `download_url`, `command` y `mcp`.

Un conjunto razonable para un proyecto de análisis de datos:

| Lista | Reglas | Por qué |
| --- | --- | --- |
| Allow | `command(python)`, `command(jupyter)`, `command(regex:pip (list\|show) .*)` | Ejecutar análisis y consultar paquetes no tiene riesgo. |
| Ask | `command(pip)`, `command(git)`, `write_file(datos/*)` | Instalar paquetes, hacer commits o tocar los datos debe pasar por usted. |
| Deny | `command(sudo)`, `command(rm)` | Nunca. |

Los ejemplos con `command(...)` siguen la documentación oficial. Para reglas sobre rutas de archivos, como `write_file(...)`, compruebe la sintaxis exacta en la página de [permisos](https://antigravity.google/docs/permissions) antes de usarlas.

## Revisar los cambios

Cuando el agente termina, el contador (por ejemplo, *13 files changed +1430 −92*) y el botón **Review** abren el panel de revisión ([Review changes](https://antigravity.google/docs/review-changes/)):

- El menú de alcance muestra los cambios **Uncommitted**, los de la rama (**Branch**) o solo los del agente (**Agent Edits**).
- Cada archivo se ve en dos columnas (**View Split Diff**) o apilado (**View Stacked Diff**).
- **Add inline comment** (+) deja un comentario sobre una línea para que el agente lo corrija.
- **Stage change** (+) o **Unstage change** (−) prepara o retira un cambio. **Discard unstaged changes** descarta lo que no preparó.
- **Commit** y **Push** guardan el resultado en Git.

:::{tip} Trabaje siempre con Git
Antes de pedirle al agente un cambio grande, haga un commit. Si el resultado no le sirve, vuelve al estado anterior con un clic. Vea [VS Code: Git](../vscode/06-git.md).
:::

## Ejercicio

1. Cree un proyecto con una carpeta vacía llamada `prueba-agy`.
2. Escriba: `/plan crea un script en Python que descargue el archivo https://www.datos.gov.co/resource/2343-nuqp.csv?$limit=100 y muestre cuántas emergencias hay por departamento`.
3. Lea el plan. Comente una línea para pedir que el resultado se guarde también en `conteo.csv`.
4. Pulse **Proceed**, apruebe los comandos que le pida y abra el **Walkthrough**.
5. En **Review**, revise las diferencias y haga el commit.

## Fuentes

- Google. (2026). *Plan*. <https://antigravity.google/docs/plan>
- Google. (2026). *Artifacts*. <https://antigravity.google/docs/artifacts>
- Google. (2026). *Artifact review*. <https://antigravity.google/docs/artifact-review/>
- Google. (2026). *Permissions*. <https://antigravity.google/docs/permissions>
- Google. (2026). *Review changes*. <https://antigravity.google/docs/review-changes/>
