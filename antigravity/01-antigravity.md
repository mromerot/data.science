---
title: Introducción a Google Antigravity
short_title: 1. Introducción
subtitle: Qué es, qué versiones existen, cómo instalarlo y cómo se organiza
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Objetivos
Al terminar esta página podrá explicar qué es Antigravity y en qué se diferencia de un editor con asistente. También podrá elegir entre sus cuatro versiones (App, IDE, CLI y SDK), instalar la App y reconocer las partes de su interfaz.
:::

## ¿Qué es Antigravity?

**Google Antigravity** es una plataforma de desarrollo **centrada en agentes**. En un editor con asistente, como VS Code con Copilot, usted escribe el código y la IA ayuda. En Antigravity, usted **describe un objetivo** y uno o varios agentes hacen el trabajo:

- planean, abren archivos, escriben código y ejecutan comandos en la terminal;
- usan un navegador para probar lo que construyen;
- le entregan **artefactos** que usted revisa: un plan, una lista de tareas, las diferencias de código o un resumen con capturas.

Su papel cambia de escribir a **dirigir y revisar**.

:::{iframe} https://www.youtube.com/embed/nTOVIGsqCuY
:width: 100%
Learn the basics of Google Antigravity (canal oficial Google Antigravity, 18 de noviembre de 2025).
:::

### Breve historia

| Fecha | Hito |
| --- | --- |
| 18 nov. 2025 | Lanzamiento del **Antigravity IDE**: un editor derivado de VS Code con un *Agent Manager* para coordinar varios agentes. |
| 19 may. 2026 | **Antigravity 2.0** (Google I/O): una **App** de escritorio sin editor, centrada solo en agentes, más una **CLI** (`agy`) y un **SDK** de Python. |
| Nov. 2026 | Rediseño de la App y llegada de la familia de modelos **Gemini 4**. |
| 11 dic. 2026 | App v2.40.0, la última versión al escribir esta página ([registro de cambios](https://antigravity.google/docs/changelog/)). |

## Las cuatro versiones de Antigravity

| Versión | Qué es | Cuándo usarla |
| --- | --- | --- |
| **Antigravity App** | Aplicación de escritorio (macOS, Windows, Linux) y web. No tiene editor de código: trabaja por **proyectos** y conversaciones con agentes. | Para delegar tareas completas: un análisis, un informe o un tablero. Es la puerta de entrada recomendada. |
| **Antigravity IDE** | El editor original, derivado de VS Code, con un panel de agente. | Para editar código usted mismo con ayuda del agente, o para **ejecutar celdas de cuadernos** de forma interactiva. |
| **Antigravity CLI** (`agy`) | El agente en la terminal. | Para trabajar en servidores, en scripts o en modo no interactivo. |
| **Antigravity SDK** | Biblioteca de Python (`google-antigravity`) para crear agentes propios con el mismo motor. | Para automatizar flujos dentro de sus propios programas. |

Google recomienda usar la App junto con un editor: la App para delegar y el editor para revisar y ajustar ([Antigravity 2.0](https://antigravity.google/blog/introducing-google-antigravity-2/)). El IDE sigue disponible, aunque el *Agent Manager* saldrá de él en una próxima versión. También hay extensiones de Antigravity para VS Code (versión 1.90 o posterior) y otros editores.

:::{iframe} https://www.youtube.com/embed/6C0FjHoN3qE
:width: 100%
Google Antigravity 2.0 Beginner's Guide (canal oficial, 19 de mayo de 2026).
:::

## Planes y modelos

Antigravity funciona con una **cuenta personal de Google**. Las cuentas de Google Workspace no reciben cuota de los planes ([planes](https://antigravity.google/docs/plans)).

| Plan | Modelos | Cuota |
| --- | --- | --- |
| Gratuito y Google AI Plus | Gemini 4 Hydrogen | Se renueva cada semana |
| Google AI Pro | Además Gemini 4 Carbon y Neon; con plan pagado (no en la prueba), Claude Sonnet 5.5 y Opus 5.5 | Se renueva cada cinco horas, con un límite semanal |
| Google AI Ultra | Todos, incluidos los de socios | La cuota más alta |
| Empresarial | Además Gemini 4 Argon, Gemini 3.x Flash y 3.1 Pro | Según el contrato |

- **Autocompletado.** Las sugerencias del editor (tecla Tab) son ilimitadas en todos los planes.
- **Modelo por defecto.** Gemini 4 Neon es el modelo por defecto de las conversaciones nuevas en los planes que lo incluyen. En el plan gratuito, el modelo por defecto es Hydrogen ([modelos](https://antigravity.google/docs/models)).
- **Consumo.** Puede consultarlo en el selector de modelo, con **View Usage**.

:::{note} Los nombres cambian rápido
En 2026 Antigravity pasó de Gemini 3 a Gemini 4 y sumó modelos de otras empresas. Antes de seguir una guía, compare los nombres que usa con la página de [modelos](https://antigravity.google/docs/models).
:::

## Instalación de la App

Descargue el instalador desde <https://antigravity.google/download> ([guía de inicio](https://antigravity.google/docs)):

| Sistema | Requisito | Instalación |
| --- | --- | --- |
| macOS | 13 (Ventura) o posterior, Apple Silicon o Intel | Abra `Antigravity.dmg` y arrastre la app a *Aplicaciones* (al actualizar, elija **Replace**). |
| Windows | Windows 10 de 64 bits o Windows 11 | Ejecute el instalador `.exe`. |
| Linux | glibc ≥ 2.28 (Ubuntu 20+, Debian 10+, Fedora 36+, RHEL 8+) | `tar -xzf Antigravity.tar.gz` y luego `./Antigravity`. |
| Web | Navegador | <https://antigravity.google.com> |

### Primer arranque

1. Inicie sesión con su cuenta de Google.
2. Antigravity pregunta su **rol**: *Software Engineering*, *Knowledge Work*, ***Data & Analytics***, *Science*, *Design* u *Other*. Para este libro elija **Data & Analytics** o **Science**. El rol define la distribución de la interfaz y se puede cambiar después en **Settings → General → Interface Layout**.
3. Cree un **proyecto**: pulse el ícono de carpeta con el signo +, luego **Add Folder** y **Create**. Un proyecto agrupa una o varias carpetas con su propia configuración y sus permisos.

:::{figure} images/onboarding-role-selection.png
:alt: Pantalla de bienvenida de Antigravity con las opciones de rol
:width: 80%

Selección del rol en el primer arranque. Fuente: documentación oficial de Antigravity.
:::

## La interfaz de la App

:::{figure} images/agy2-layout.jpg
:alt: Ventana de Antigravity 2.0 con la lista de proyectos, la conversación y el panel de artefactos
:width: 100%

Distribución de Antigravity 2.0: proyectos y conversaciones a la izquierda, la conversación con el agente al centro y los artefactos (plan, tareas, resumen) a la derecha. Fuente: blog oficial de Antigravity.
:::

| Zona | Qué contiene |
| --- | --- |
| Barra lateral izquierda | **New Conversation**, historial, **Scheduled Tasks** y la lista de **Projects** |
| Centro | La conversación con el agente. Abajo están el cuadro de mensajes (`@` para mencionar archivos, `/` para comandos), el selector de modelo y el de permisos. |
| Panel derecho | Los artefactos: **Implementation Plan**, **Task**, **Walkthrough** y los archivos abiertos |

### Atajos de la App

| Acción | macOS | Windows / Linux |
| --- | --- | --- |
| Nueva conversación | {kbd}`Cmd+N` | {kbd}`Ctrl+N` |
| Ir al cuadro de mensajes | {kbd}`Cmd+L` | {kbd}`Ctrl+L` |
| Buscar conversaciones | {kbd}`Cmd+K` | {kbd}`Ctrl+K` |
| Buscar archivos | {kbd}`Cmd+P` | {kbd}`Ctrl+P` |
| Paleta de comandos | {kbd}`Cmd+Shift+P` | {kbd}`Ctrl+Shift+P` |
| Conversación anterior o siguiente | {kbd}`Option+↑/↓` | {kbd}`Alt+↑/↓` |

:::{iframe} https://www.youtube.com/embed/jYWQtG8BBSY
:width: 100%
Google Antigravity, Redesigned: la interfaz actual (canal oficial, 17 de noviembre de 2026).
:::

## Ruta de esta sección

| Página | Qué aprenderá |
| --- | --- |
| [2. Agentes, planes y artefactos](02-agentes-planes-artefactos.md) | Pedir trabajo a un agente, revisar su plan, controlar sus permisos y aceptar o descartar cambios. |
| [3. Ciencia de datos con cuadernos](03-ciencia-de-datos.md) | Preparar un proyecto de análisis, trabajar con cuadernos `.ipynb` y conectar Colab para usar GPU. |
| [4. Reglas, skills y MCP](04-reglas-skills-mcp.md) | Enseñarle al agente sus convenciones y darle herramientas nuevas. |
| [5. CLI y SDK](05-cli-sdk.md) | Usar Antigravity desde la terminal y desde Python. |
| [6. Práctica: emergencias 2025](06-practica-emergencias.ipynb) | Un cuaderno para resolver con un agente, con datos reales de la UNGRD. |

## Videos en español

- [Curso de Google Antigravity: configuración, agentes y flujos de trabajo](https://www.youtube.com/watch?v=Ota_t3Q-QeY). MoureDev (Brais Moure), abril de 2026, 79 minutos.
- [Así se usa el nuevo Google Antigravity (tutorial completo)](https://www.youtube.com/watch?v=3al-Ec-nSzs). Rodrigo Olivares, noviembre de 2026, 31 minutos. Cubre la interfaz rediseñada.

## Fuentes

- Google. (2026). *Google Antigravity documentation*. <https://antigravity.google/docs>
- Google. (2026, 19 de mayo). *Introducing Google Antigravity 2.0*. <https://antigravity.google/blog/introducing-google-antigravity-2/>
- Google. (2026). *Changelog*. <https://antigravity.google/docs/changelog/>
