---
title: "Su primer agente, sin programar"
short_title: "4. Sin código"
subtitle: "Encargar y programar tareas en Claude, ChatGPT y Gemini"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá encargar una tarea a un agente en Claude, ChatGPT o Gemini, programarla para que se repita y darle solo los permisos que necesita.
:::

Los tres asistentes traen un modo agente: usted describe el resultado y ellos planean, usan aplicaciones conectadas y entregan archivos. No hay que programar.

:::{note} Estas pantallas cambian seguido
Los nombres, los planes y la disponibilidad por país se revisaron en las páginas oficiales de ayuda en diciembre de 2026. Si algo no coincide, los enlaces del final tienen la versión vigente.
:::

## Dónde está en cada uno

| | Claude | ChatGPT | Gemini |
| --- | --- | --- | --- |
| **Modo agente** | Cowork | Work; Codex para programar | Tareas (*Task*) |
| **Tareas programadas** | *Scheduled* | *Scheduled* | *Scheduled* |
| **Se conecta con** | Conectores, carpetas y navegador | Aplicaciones y *plugins* | Google Workspace y otras aplicaciones, navegador |
| **Disponibilidad** | Planes de pago | Depende del plan y de la aplicación | Mayores de 18 años con cuenta personal; no está en todos los países |
| **Tenga en cuenta** | En algunas cuentas ya no hay un botón aparte: todo se pide en el mismo chat | Los GPT personalizados se retiraron en diciembre de 2026 y su reemplazo son los *plugins* | Las *Gems* guardan instrucciones; por sí solas son un asistente, no un agente |

## Paso a paso: un informe semanal

Haremos el mismo encargo en los tres: un informe de noticias sobre lluvias en su departamento, cada lunes. Es un buen primer caso porque **solo lee información pública**, no toca cuentas suyas y usted puede comprobarlo abriendo los enlaces.

### 1. Escriba el encargo

```text
Cada lunes a las 7 a. m., prepare un informe de una página sobre lluvias,
inundaciones y deslizamientos en Putumayo durante los últimos siete días.

Fuentes:   UNGRD, IDEAM y prensa regional. Incluya el enlace de cada noticia.
Límites:   No use redes sociales. No dé cifras que no estén en una fuente.
           No envíe nada a nadie.
Entrega:   Tabla con fecha, municipio, evento, qué pasó y enlace.
Comprobar: Abra cada enlace antes de citarlo. Si dos fuentes se contradicen,
           muestre las dos. Si no hubo novedades, dígalo.
```

### 2. Pruébelo una vez, sin programarlo

Quite «cada lunes» y ejecútelo en el momento. Abra todos los enlaces. Corrija el encargo hasta que dos ejecuciones seguidas salgan bien.

### 3. Prográmelo

::::{tab-set}
:::{tab-item} Claude
1. Describa la tarea y la frecuencia en una conversación, o abra **Scheduled** en la barra lateral y pulse **New task**.
2. Revise el nombre, el horario y las instrucciones que propone, y pulse **Schedule**.
3. Si la crea a mano, elija también el **modo de aprobación**: qué puede hacer sin preguntarle.

Si la tarea usa una carpeta de su computador, solo corre con el equipo encendido y Claude Desktop abierto.
:::
:::{tab-item} ChatGPT
1. En la web, abra **Scheduled** y pulse **New task**, o pídalo en una conversación.
2. Escriba el encargo y elija cuándo debe correr.
3. En **Settings → Notifications**, decida cómo le avisa.

En algunos planes de pago, una tarea también puede arrancar con un evento, como la llegada de un correo.
:::
:::{tab-item} Gemini
1. En gemini.google.com, escriba el encargo con la frecuencia y la hora.
2. Gemini responde con un resumen del horario. Revíselo.
3. Para cambiarlo, abra **Scheduled** en la barra lateral.

La respuesta se prepara un poco antes de la hora fijada, así que no sirve para datos que cambian minuto a minuto. Necesita tener activado el historial.
:::
::::

### 4. Revíselo como a un colaborador nuevo

Lea completo el informe de las primeras semanas. Después, revise una muestra. Si deja de leerlo, cancélelo: una tarea que nadie mira no aporta y sigue teniendo permisos.

## Permisos: empiece por lo mínimo

- Conecte **una** aplicación, la que la tarea necesita.
- Separe **leer** de **escribir**. Leer el calendario es una cosa; crear eventos es otra.
- Pida **borradores**, no envíos.
- No escriba contraseñas ni datos de pago en la conversación. Si una página pide iniciar sesión, hágalo usted.
- Trabaje sobre una **carpeta con copias**, no sobre sus documentos originales.
- Con datos de su institución, confirme antes que la herramienta esté autorizada.

La [lección 3](03-agentes-ciberseguridad.md) explica por qué: un agente que lee sus datos, lee textos ajenos y puede enviar mensajes reúne todo lo necesario para que se los roben.

## Práctica

1. Ejecute el encargo del informe con su departamento, una sola vez. ¿Cuántos enlaces abren y dicen lo que el informe afirma?
2. Haga el mismo encargo en un segundo asistente y compare: ¿qué noticia encontró uno y el otro no?

:::{dropdown} Qué observar
Es normal que difieran. Fíjese en tres errores frecuentes: noticias de otro año, un municipio con el mismo nombre en otro departamento y dos notas sobre el mismo evento contadas como dos eventos. Cada uno se corrige con una línea más en «Límites» o «Comprobar».
:::

## Fuentes

- Anthropic. (2026). *Get started with Claude Cowork*. <https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork>
- Anthropic. (2026). *Schedule recurring tasks in Claude Cowork*. <https://support.claude.com/en/articles/13854387-schedule-recurring-tasks-in-claude-cowork>
- Google. (2026). *Tareas en Gemini*. <https://support.google.com/gemini/answer/16596215>
- Google. (2026). *Schedules in Gemini Apps*. <https://support.google.com/gemini/answer/16316416>
- OpenAI. (2026). *Agentic tools in ChatGPT*. <https://help.openai.com/en/articles/11752874-chatgpt-agent>
- OpenAI. (2026). *Creating a GPT* (retiro de los GPT personalizados). <https://help.openai.com/en/articles/8554397-creating-a-gpt>
- OpenAI. (2026). *Scheduled tasks in ChatGPT*. <https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt>
