---
title: "Para qué sirven los agentes"
short_title: "2. Usos"
subtitle: "En qué tareas ayuda de verdad un agente, con qué evidencia, y cuándo conviene no delegar"
author: "Mauricio Romero T."
date: 2026-12-28
date-modified: 2026-12-29
lang: es
keywords: [agentes de IA, productividad, automatización, delegación, evaluación]
kn:
  tipo: REV
  pregunta: "¿En qué tareas ayuda de verdad un agente, con qué evidencia, y cuándo conviene no delegar?"
  proposito: "Decidir qué tareas delegar a un agente, cuáles compartir y cuáles conservar"
  audiencia: "Profesionales, investigadores y entidades públicas que evalúan usar agentes en su trabajo"
  nivel: avanzado
  alcance: "Asistentes y agentes basados en LLM; ciencia, trabajo de oficina, programación y uso individual; 2023-2026"
  estado: consolidado
  fuentes-verificadas: 2026-12-29
  metodo-busqueda: "Revisión narrativa con búsqueda documentada"
  hermanos: [agentes/01-que-es-un-agente.md, agentes/03-agentes-ciberseguridad.md]
---

:::{anywidget} ../interactivos/podcast.mjs
{"archivo": "02-usos-agentes", "titulo": "Escuche el artículo: Para qué sirven los agentes", "nota": "Voces sintéticas (Gemini); guion preparado con ayuda de IA y aprobado por el autor."}
:::

Descargar: {download}`el audio (MP3) <audio/02-usos-agentes.mp3>` · {download}`el guion (texto) <audio/02-usos-agentes-guion.md>`

:::{note} Ficha del artículo
**Tipo:** KN-REV · Revisión de conocimiento · **Nivel:** avanzado · **Estado:** consolidado

**Pregunta central:** ¿En qué tareas ayuda de verdad un agente, con qué evidencia, y cuándo conviene no delegar?

**Resumen:** La evidencia no permite decir que los agentes «mejoran la productividad» en general. El efecto cambia con la tarea, la experiencia de la persona y la forma de medir. Las mejoras mejor documentadas vienen de personas que trabajan **con** un asistente, sobre todo las menos experimentadas. Los agentes que trabajan **solos** aún no alcanzan calidad profesional en la mayoría de los encargos completos, aunque avanzan rápido. Se recomienda delegar cuando el resultado se puede comprobar a bajo costo y el error se puede deshacer; compartir la tarea cuando exige juicio, y no delegarla cuando el error es grave o el propósito es aprender.

**Fuentes verificadas el:** 2026-12-29
:::

:::{anywidget} interactivos/resumen-usos.mjs
{}
:::

:::{important} Objetivos
Al terminar esta página podrá distinguir la evidencia sobre asistentes de la evidencia sobre agentes autónomos, estimar si delegar una tarea ahorra tiempo y decidir qué delegar, qué compartir y qué conservar.
:::

:::{tip} Vocabulario clave
Los términos generales (LLM, herramienta, orquestador) están en la [lección 1](01-que-es-un-agente.md).

| Término | Significado |
|---|---|
| **Automatizar** | El sistema hace la tarea completa y la persona recibe el resultado. |
| **Aumentar** | El sistema apoya a una persona, que conserva la decisión y el producto. |
| **Ensayo aleatorizado** | Experimento que reparte al azar quién usa la herramienta, para atribuirle el efecto. |
| **Tasa de automatización** | Proporción de encargos en los que el producto del sistema se juzga al menos tan bueno como el de un profesional. |
| **Horizonte temporal** | Duración, medida en tiempo humano, de las tareas que un sistema completa con cierta probabilidad de éxito. |
| **Frontera irregular** (*jagged frontier*) | Límite desigual entre lo que la IA hace bien y mal, aun en tareas que parecen igual de difíciles. |
| **Sinergia** | La persona con IA supera tanto a la persona sola como a la IA sola. |
| **Efecto de selección** | Sesgo que aparece cuando quienes participan difieren de quienes no lo hacen. |
| **Intervalo de confianza** | Rango de valores compatibles con los datos. Si incluye el cero, no se descarta que no haya efecto. |
| **Costo de verificar** | Tiempo y conocimiento necesarios para saber si el resultado está bien. |
:::

(usos-introduccion)=
## Introducción

Hay demostraciones de agentes para casi todo: diseñar moléculas, escribir programas, ordenar el correo. Una demostración prueba que algo **puede** salir bien una vez. No dice con qué frecuencia ocurre, cuánto cuesta revisarlo ni si la persona habría terminado antes por su cuenta.

Este artículo pregunta **en qué tareas ayuda de verdad un agente, con qué evidencia, y cuándo conviene no delegar**. Es una revisión narrativa con búsqueda documentada, no una revisión sistemática. Varios trabajos son prepublicaciones, es decir, no han pasado por revisión de pares; se indica en cada caso.

Conviene una advertencia desde el inicio. La mayor parte de los experimentos con personas estudió **asistentes** que sugieren y responden, no **agentes** que planean y actúan por su cuenta. Lo que se sabe de los primeros no se traslada sin más a los segundos.

(usos-fundamentos)=
## Fundamentos conceptuales

### Qué significa «ayudar»

Una herramienta puede mejorar una dimensión y empeorar otra. Por eso conviene separar cuatro:

| Dimensión | Pregunta | Error frecuente |
|---|---|---|
| **Tiempo** | ¿Se termina antes, contando la revisión? | Medir solo lo que tarda el agente |
| **Calidad** | ¿El producto es mejor o peor, según alguien que conoce el tema? | Confundir un texto fluido con uno correcto |
| **Costo** | ¿Cuánto valen el uso, la revisión y los errores que se escapan? | Contar solo la suscripción |
| **Aprendizaje** | ¿La persona sabrá hacerlo sin ayuda? | Suponer que un buen producto prueba que aprendió |

### La impresión del usuario no es una medición

En un ensayo de METR, 16 programadores expertos resolvieron 246 tareas, unas con IA y otras sin ella, según el azar. Esperaban tardar 24 % menos. Al terminar creían haber tardado 20 % menos. En realidad tardaron **19 % más** (Becker et al., 2025, prepublicación).

Algo parecido ocurrió con el aprendizaje. Estudiantes de secundaria que practicaron matemáticas con un chat sin restricciones rindieron peor en el examen, pero no percibieron que hubieran aprendido menos (Bastani et al., 2025).

De estos dos casos se infiere una regla práctica: «siento que voy más rápido» sirve para proponer una hipótesis, no para confirmarla.

### Delegar tiene un costo que no se ve

Delegar ahorra tiempo solo si se cumple esta condición (planteamiento propio, simplificado):

$$
T_{\text{encargar}} + T_{\text{revisar}} + (1-p)\,T_{\text{rehacer}} < T_{\text{hacer}}
$$

donde $p$ es la probabilidad de que el resultado sirva. Suponga una tarea de 60 minutos, 5 para escribir el encargo, $p = 0{,}6$ y 60 minutos para rehacerla si falla:

- con 15 minutos de revisión, el costo esperado es $5 + 15 + 0{,}4 \times 60 = 44$ minutos: **conviene**;
- con 40 minutos de revisión, sube a $5 + 40 + 24 = 69$ minutos: **no conviene**.

El agente es el mismo en los dos casos. Lo que cambia es el **costo de verificar**. La fórmula supone que la revisión detecta todas las fallas; si alguna se escapa, hay que sumar el daño que cause.

(usos-estado)=
## Estado del conocimiento

### Con asistentes, las mejoras existen y suelen favorecer a quien tiene menos experiencia

En un centro de atención al cliente con 5172 agentes humanos, un asistente conversacional elevó en promedio **15 %** los casos resueltos por hora. Los menos experimentados mejoraron en velocidad y calidad. Los más expertos ganaron poca velocidad y perdieron un poco de calidad (Brynjolfsson et al., 2025).

En programación, tres experimentos en empresas, con 4867 desarrolladores, midieron en conjunto **26 %** más tareas completadas, con un error estándar grande (10,3 puntos). También ganaron más los de menor experiencia (Cui et al., 2026).

La mejora depende de que la tarea esté dentro de lo que el modelo hace bien. Con 758 consultores, el acceso a GPT-4 aumentó las tareas completadas y su calidad en una serie de encargos. En otro, elegido por estar fuera de esa frontera, quienes usaron IA tuvieron **19 % menos** probabilidad de llegar a la respuesta correcta (Dell'Acqua et al., 2026).

### En programación, el resultado cambia con el contexto y con la fecha

El retraso que midió METR en 2025 no contradice las mejoras anteriores: estudió otra situación. Eran expertos que trabajaban en proyectos grandes y antiguos que conocían muy bien. Los autores advierten que no debe generalizarse.

Su experimento siguiente, con herramientas más recientes, apunta en la dirección contraria, sin confirmarla. Quienes ya habían participado tardaron 18 % menos (intervalo de −38 % a +9 %) y los nuevos, 4 % menos (de −15 % a +9 %). Los propios autores consideran esos datos una señal poco fiable: muchos programadores ya no quisieron participar porque no deseaban trabajar sin IA (METR, 2026).

Terminar más no significa entender más. En un experimento con 69 participantes, quienes usaron IA completaron más del doble de la tarea, en la mediana, pero respondieron peor las preguntas sobre su propio código: **12,5 % menos** (Martin-Lopez et al., 2026).

### Los agentes que trabajan solos completan pocos encargos, pero avanzan rápido

Dos bancos de pruebas se acercan al trabajo real:

- *TheAgentCompany* simula una pequeña empresa de software. El mejor agente evaluado completó solo el **30 %** de las tareas; las más largas quedaron fuera de su alcance (Xu, F. F., et al., 2025).
- El *Remote Labor Index* usa 240 encargos reales de trabajadores independientes: diseño, video, arquitectura, datos, audio. En octubre de 2025, el mejor agente logró calidad aceptable en **2,5 %** (Mazeika et al., 2025, prepublicación). El 1 de julio de 2026 la cifra era de **15,8 %** (Center for AI Safety [CAIS], 2026).

Ese aumento combina modelos nuevos con mejores condiciones: más herramientas, más presupuesto y un segundo agente que critica el trabajo del primero. En la primera medición, los defectos más comunes fueron calidad pobre (45,6 % de las entregas) y trabajo incompleto (35,7 %).

:::{note} Qué tan rápido envejece la evidencia
Entre las dos mediciones del *Remote Labor Index* pasaron ocho meses. Al leer cualquier cifra de rendimiento, busque la fecha, el sistema evaluado y las condiciones de la prueba.
:::

### En ciencia, los éxitos tienen una prueba externa

Los casos más sólidos comparten un rasgo: algo **ajeno al agente** decidió si había acertado.

- **Química.** *Coscientist*, basado en GPT-4, buscó documentación, escribió código y controló equipos para planear y ejecutar experimentos, entre ellos la optimización de reacciones catalizadas por paladio (Boiko et al., 2023).
- **Biología.** En el *Virtual Lab*, un agente «investigador principal» coordinó a otros con orientación humana. Diseñaron 92 nanocuerpos contra variantes del SARS-CoV-2, que se probaron en un laboratorio real (Swanson et al., 2025).
- **Reutilización de métodos.** *Paper2Agent* convierte un artículo y su código en herramientas que se usan conversando (Miao et al., 2026). Es el [caso aplicado](06-articulo-agente.md) de esta sección.

Cuando el agente también interpreta sus resultados, la fiabilidad baja. Científicos independientes revisaron afirmaciones de *Kosmos*, un sistema comercial evaluado por sus creadores. Fueron correctas el 85,5 % de las basadas en análisis de datos y el 82,1 % de las tomadas de la literatura, pero solo el **57,9 %** de las de síntesis (Mitchener et al., 2025, prepublicación).

Los intentos de principio a fin fallan a menudo. En un estudio de caso, tres de cuatro investigaciones autónomas fracasaron al ejecutarse o evaluarse; entre las fallas recurrentes estuvo **declarar éxito** pese a errores evidentes (Trehan & Chopra, 2026, prepublicación). Son cuatro intentos en un solo campo: ilustran cómo se falla, no cada cuánto.

### Aprender con IA depende de quién hace el esfuerzo

Con casi mil estudiantes de secundaria, un chat sin restricciones mejoró 48 % las notas de los ejercicios. Al retirarlo, esos estudiantes obtuvieron **17 % menos** que quienes nunca lo tuvieron. Una versión diseñada para dar pistas evitó casi todo el daño (Bastani et al., 2025).

Un experimento posterior con universitarios encontró lo contrario: el acceso a la IA mejoró los resultados, y una parte de la mejora seguía una semana después. La ventaja se mantuvo en quienes la usaron como tutor y se desvaneció en quienes le pidieron **escribir por ellos** (Contractor & Reyes, 2026, prepublicación). Cada estudiante eligió cómo usarla, así que esa última diferencia no prueba causa.

Los dos estudios coinciden en algo: importa menos tener IA que quién hace el trabajo mental.

### ¿Las tareas largas fallan más?

Si cada paso sale bien 95 de cada 100 veces, una tarea de veinte pasos rara vez termina perfecta. Mueva los controles:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "errores", "titulo": "De 100 tareas, ¿cuántas terminan sin errores?", "nota": "Cálculo simplificado: supone que cada paso falla por separado y con la misma probabilidad. En la práctica los errores se relacionan entre sí y el agente puede corregir algunos."}
:::

El cálculo explica por qué conviene comprobar en el camino, pero no debe tomarse como una ley. En software, el éxito sí baja con la duración de la tarea (Kwa et al., 2026, prepublicación). En los encargos del *Remote Labor Index*, en cambio, el éxito **no** disminuyó con las horas que le tomaron a un profesional (CAIS, 2026).

Lo que cuenta, entonces, no son las horas humanas, sino cuántos pasos **dependen de otros** y si el agente recibe una señal clara cuando se equivoca. Esta interpretación es del autor.

(usos-perspectivas)=
## Perspectivas en contraste

### ¿Automatizar la tarea o apoyar a la persona?

**Automatizar.** El *Remote Labor Index* mide cuántos encargos completos resuelve un agente sin ayuda. Para quienes siguen este enfoque, el aumento de 2,5 % a 15,8 % muestra que el límite se mueve rápido.

**Aumentar.** Otros estudios preguntan cuánto mejora una persona acompañada. En un experimento con 2234 participantes, los equipos de una persona y un agente produjeron 50 % más anuncios por trabajador y mejores textos. Los equipos de dos personas hicieron mejores imágenes, y los anuncios hechos con IA se parecieron más entre sí (Ju & Aral, 2026, prepublicación).

Son capacidades distintas. En *CentaurBench*, el modelo que mejor hacía la tarea solo **no** fue el que mejor ayudaba a otro en cinco de siete tareas. En tres, trabajar sin ayuda superó a todas las formas de asistencia (Wongchamcharoen et al., 2026, documento de trabajo). El «trabajador» de esa prueba era otro modelo, no una persona.

### ¿Una persona con IA siempre supera a la IA sola?

La idea de que «humano más máquina» es lo mejor de ambos mundos no se cumple en promedio. Un metaanálisis de 106 experimentos encontró que la combinación rindió **peor** que el mejor de los dos por separado (*g* = −0,23). Hubo pérdidas en tareas de decisión y resultados mejores en las de creación. Cuando la persona era mejor que la IA, combinarlas ayudó; cuando la IA era mejor, perjudicó (Vaccaro et al., 2024).

Esto matiza un consejo habitual, también en este libro: poner a una persona a revisar **no garantiza** un mejor resultado. Aun así, la revisión humana puede ser necesaria por otras razones: responder ante la ley, proteger derechos o detener una acción dañina. Los estudios incluidos llegan hasta junio de 2023, antes de los agentes actuales.

### ¿Científicos autónomos o copilotos?

**A favor de más autonomía.** Los creadores de *Kosmos* informan que sus colaboradores estimaron en unos seis meses de trabajo propio lo que produjo una sola ejecución. Es una estimación de siete grupos, no una medición (Mitchener et al., 2025).

**En contra.** Bisht et al. (2026, prepublicación) sostienen que los agentes ya sirven como colaboradores, pero que su diseño no es apto para descubrir de forma autónoma. Entre otras razones, los textos con que se entrenan omiten el conocimiento práctico y los fracasos del laboratorio.

**El problema de fondo es verificar.** De 24 sistemas revisados, el 83 % publicó su código, pero solo el 38 % entregó lo necesario para reproducir una ejecución (Ding et al., 2026, prepublicación). Además, leer solo el artículo final sirve poco para detectar fallas: un evaluador automático acertó 55 % de las veces con el artículo y 82 % al recibir también los registros y el código (Luo et al., 2025, prepublicación).

(usos-comparativo)=
## Análisis comparativo

### Qué midió cada estudio

| Estudio | Qué se probó | Resultado principal | Límite |
|---|---|---|---|
| Brynjolfsson et al. (2025) | Asistente, con personas | +15 % de casos por hora | Una empresa, una tarea |
| Cui et al. (2026) | Asistente, con personas | +26 % de tareas | Resultados variables entre empresas |
| Dell'Acqua et al. (2026) | Asistente, con personas | Mejora dentro de la frontera; −19 % fuera | GPT-4; una consultora |
| Becker et al. (2025) | Asistente y agente, con personas | +19 % de tiempo | 16 expertos en proyectos propios |
| Ju y Aral (2026) | Agente, con personas | +50 % de anuncios por trabajador | Una sola clase de tarea |
| Bastani et al. (2025) | Asistente, con estudiantes | −17 % en el examen sin ayuda | Matemáticas de secundaria |
| Mazeika et al. (2025); CAIS (2026) | Agente solo | De 2,5 % a 15,8 % de encargos | Excluye trato con clientes |
| Xu, F. F., et al. (2025) | Agente solo | 30 % de tareas | Empresa simulada |
| Trehan y Chopra (2026) | Agentes solos, en ciencia | 1 de 4 intentos completos | Estudio de caso |

### Tareas con los mismos criterios

Se aplicaron cuatro criterios a todas las tareas: si el resultado se puede **comprobar**, si el error se puede **deshacer**, cuánto **cuesta revisar** y qué **evidencia** hay. Las tres primeras columnas y la recomendación son juicio del autor.

| Tarea | ¿Se comprueba? | ¿Se deshace? | Costo de revisar | Evidencia | Recomendación |
|---|---|---|---|---|---|
| Programa corto con pruebas | Sí, ejecutándolo | Sí | Bajo | Moderada, con resultados mixtos | Delegar |
| Limpieza de una base de datos | Sí, con conteos | Sí, sobre una copia | Bajo | Indirecta | Delegar |
| Tabla de literatura | Sí, fuente por fuente | Sí | Medio | Limitada (*Kosmos*) | Compartir |
| Resumen periódico de noticias | En parte | Sí | Medio | No se encontró | Compartir |
| Borrador de un texto | En parte | Sí, antes de enviarlo | Medio | Moderada, con asistentes | Compartir |
| Interpretación de resultados | Poco | Depende | Alto | Desfavorable a delegar | Conservar |
| Aprender un tema | Sí, con un examen sin ayuda | No del todo | Bajo | Moderada | Compartir, como tutor |
| Enviar una alerta a la población | Tarde | **No** | Alto | No se encontró | Conservar |

Lo barato de revisar suele ser lo que ya tenía una prueba objetiva: un programa que corre, un total que debe cuadrar. Lo caro es el juicio. Allí un texto convincente puede ocultar el error, y quien revisa necesita saber tanto como quien lo habría escrito.

(usos-sintesis)=
## Síntesis crítica

### Respuesta a la pregunta

Un agente ayuda de verdad cuando la tarea tiene **una prueba externa y barata**, cuando el error **se puede deshacer** y cuando la persona no domina ya el trabajo hasta el punto de hacerlo más rápido sola. Conviene no delegar si el error es grave o irreversible, si nadie puede verificar el resultado o si el propósito es que la persona aprenda.

:::{important} Regla de trabajo (propuesta propia)
Antes de delegar, diga **cómo sabrá que está bien**. Si no puede responder en una frase, comparta la tarea con el agente o hágala usted.
:::

### Qué está claro y qué sigue en disputa

| Afirmación | Confianza | Por qué |
|---|---|---|
| Los asistentes aumentan la producción en algunas tareas de oficina y programación | Alta | Varios experimentos grandes, en empresas distintas |
| Suelen ganar más las personas con menos experiencia | Media | Coinciden dos estudios grandes; faltan otros oficios |
| La percepción de ahorro es un mal indicador | Media | Un ensayo pequeño en programación; un patrón afín en educación |
| Los agentes solos no alcanzan calidad profesional en la mayoría de los encargos | Alta, a julio de 2026 | Dos bancos de pruebas; la cifra cambia rápido |
| Usar IA sin límites puede perjudicar el aprendizaje | Media | Un experimento grande; otro más reciente halló mejoras |
| Los agentes aceleran la investigación científica | Baja | Casos valiosos, pocos y evaluados a menudo por sus creadores |
| Los agentes ahorran tiempo en entidades públicas de Colombia | Sin evidencia | No se encontraron estudios |

### Vacíos

- **Agentes en el trabajo real.** Casi toda la evidencia experimental con personas es de asistentes. Faltan ensayos con agentes que actúen varios días en una organización.
- **Costo de revisar.** Pocos estudios informan cuánto tiempo se dedica a verificar ni cuántos errores se escapan.
- **Efectos a largo plazo.** No se sabe qué pasa con las habilidades de un equipo después de años de delegar.
- **Español y América Latina.** La búsqueda no encontró experimentos de productividad con agentes en la región.
- **Gestión del riesgo.** Una revisión de 70 estudios sobre modelos de lenguaje en desastres señala que se concentran en la respuesta y descuidan la preparación, la recuperación y la mitigación (Xu, F., et al., 2025).

:::{note} Cómo se hizo la búsqueda
:class: dropdown

Se buscó el 29 de diciembre de 2026 en OpenAlex (siete consultas en inglés sobre productividad, agentes en ciencia, bancos de pruebas, programación, desastres y aprendizaje), Scopus (una consulta) y la web (cuatro consultas). Para Colombia se consultaron la hoja de vigilancia científica del autor y su base local de textos completos sobre gestión del riesgo.

Se incluyeron experimentos con personas, metaanálisis, bancos de pruebas con encargos realistas y casos de ciencia con validación externa, desde 2023. Se excluyeron encuestas de opinión, informes comerciales sin método y estudios reemplazados por otros más recientes. De unos 140 registros, con repeticiones, se revisaron 30 y se incluyeron 26. La [tabla de fuentes](data/usos-agentes-fuentes.csv) indica cuáles se leyeron en texto completo, cuáles en parte y de cuáles solo se leyó el resumen.

**Límites.** Una sola persona, con apoyo de IA, seleccionó los estudios, sin doble revisión. La búsqueda fue sobre todo en inglés. Los experimentos con resultados nulos se publican menos, así que las mejoras pueden estar sobrestimadas.
:::

(usos-implicaciones)=
## Implicaciones y uso

### Guía: delegar, compartir o conservar

| Decisión | Cuándo | Quién responde por el resultado | Ejemplos en gestión del riesgo |
|---|---|---|---|
| **Delegar** | Se comprueba rápido y se puede deshacer | Usted, tras una prueba objetiva | Buscar duplicados y fechas imposibles en una base de emergencias; convertir formatos; escribir un programa que repita un informe |
| **Compartir** | Exige juicio, pero usted puede evaluar cada parte | Usted, tras leer y corregir | Reunir literatura sobre deslizamientos; redactar el borrador de un informe; explorar varios modelos con los mismos datos de prueba |
| **Conservar** | El error es grave, irreversible o nadie puede verificarlo | Usted, de principio a fin | Emitir una alerta; asignar ayudas; declarar habitable una vivienda; interpretar resultados para una decisión pública |

En los tres casos la responsabilidad es de una persona. Conservar una tarea no impide usar un agente para reunir insumos; impide que decida.

### Un caso cercano: los consejos de seguridad

Un grupo internacional de especialistas, con participación de la Universidad del Norte, evaluó las respuestas de ChatGPT 3.5 en nueve temas de seguridad, como supervisar niños cerca del agua o manejar multitudes. Encontró afirmaciones incorrectas o potencialmente dañinas y recomendó la verificación por expertos, en especial en países de ingresos bajos y medios (Oviedo-Trespalacios et al., 2023). El modelo ya es antiguo, y el estudio no evaluó agentes. La lección que sigue vigente es que, en seguridad, un consejo verosímil no basta.

Una perspectiva reciente sobre IA generativa en la gestión del riesgo llega a una conclusión compatible: puede apoyar el trabajo operativo, con supervisión humana y transparencia (Rafiezadeh Shahi et al., 2026, prepublicación).

### Trabajos repetitivos: ¿agente o programa?

Los asistentes ya permiten **programar** encargos que se repiten (cómo hacerlo, en la [lección 4](04-agente-sin-codigo.md)). Antes de hacerlo, elija la herramienta:

| Situación | Conviene |
|---|---|
| Los pasos no cambian nunca | Un programa corriente: hace siempre lo mismo y no cobra por cada uso |
| Los pasos no cambian, pero usted no sabe programar | Pedirle al agente que **escriba** el programa, probarlo y dejar al agente fuera de la rutina |
| La entrada varía y hay que interpretarla: correos, noticias, documentos | Un agente, con una muestra revisada cada cierto tiempo |

### En lo individual

| Uso | Por qué ayuda | Cuidado |
|---|---|---|
| Aprender un tema | Arma un plan, pone ejercicios y los corrige | Pida pistas antes que respuestas |
| Trámites y viajes | Compara opciones en varias páginas | Revise y pague usted |
| Archivos personales | Ordena, renombra y busca | Trabaje sobre una copia |
| Escritura | Reúne material y propone una estructura | Las ideas y la versión final son suyas |
| Salud, dinero, asuntos legales | Ayuda a preparar preguntas | No reemplaza al profesional |

No le entregue contraseñas ni datos de otras personas. Conecte solo la cuenta o la carpeta que la tarea necesita; los motivos están en [Agentes y ciberseguridad](03-agentes-ciberseguridad.md).

### Escribir un buen encargo

Un encargo útil dice qué quiere, con qué, hasta dónde y cómo se comprueba:

```text
Objetivo:   Tabla con las emergencias reportadas en Putumayo en 2024, por municipio.
Fuentes:    Solo el archivo emergencias.csv de esta carpeta.
Límites:    No modifique el archivo. No use cifras de memoria.
Entrega:    Una tabla y tres frases. Diga qué no pudo resolver.
Comprobar:  La suma de los municipios debe ser igual al total del departamento.
```

La última línea es la regla de trabajo puesta en práctica. Si no sabe qué escribir en ella, quizá la tarea no se deba delegar.

:::{warning} Las referencias se verifican una por una
Un modelo puede inventar un artículo con autores y DOI verosímiles. Pida siempre el enlace, ábralo y confirme que dice lo que el agente afirma.
:::

### Medir si a usted le sirve

Una prueba pequeña vale más que una impresión (propuesta propia):

1. Elija diez tareas parecidas y anote cuánto cree que tardará en cada una.
2. Decida al azar, con una moneda, cuáles hará con el agente.
3. Mida el tiempo total, **incluida la revisión**, y cuente los errores que encuentre una semana después.
4. Compare. Con diez tareas no obtendrá una prueba estadística, pero sí un control de su propia percepción.

### Práctica

1. En la gráfica, deje 20 pasos. ¿Qué acierto por paso necesita para que 90 de 100 tareas terminen bien?
2. Una tarea le toma 30 minutos. Escribir el encargo toma 5, revisar 10, y el agente acierta la mitad de las veces. Si falla, usted la rehace completa. ¿Conviene delegarla?
3. Reescriba como encargo, con las cinco líneas, esta petición: «hágame un resumen de las lluvias».

:::{dropdown} Respuestas
1. Alrededor del **99,5 %**: $0{,}995^{20} \approx 0{,}90$. Con 99 % se llega a 82 de 100. Con 95 % y la comprobación activada se pasa de 36 a cerca de 86: comprobar ayuda más que subir unos puntos el acierto.
2. Queda **empatada**: $5 + 10 + 0{,}5 \times 30 = 30$ minutos. Convendría si la revisión fuera más rápida o el acierto mayor.
3. Por ejemplo. *Objetivo:* un párrafo sobre la lluvia de noviembre de 2025 en Mocoa frente al promedio histórico. *Fuentes:* la serie del IDEAM que adjunto. *Límites:* sin atribuir causas. *Entrega:* un párrafo y una tabla de dos filas. *Comprobar:* el promedio debe usar los mismos años que dice la tabla.
:::

(usos-recursos)=
## Recursos y ruta de aprendizaje

Nivel de fuente: **A**, canónica; **B**, de apoyo; **C**, de consulta, sin revisión por pares.

| Recurso | Autor | Tipo | Nivel | Para qué sirve | Acceso | Verificado |
|---|---|---|---|---|---|---|
| [When combinations of humans and AI are useful](https://www.nature.com/articles/s41562-024-02024-1) | Vaccaro et al. | Metaanálisis | A | Saber cuándo combinar persona e IA | Abierto | 2026-12-29 |
| [Generative AI at work](https://arxiv.org/abs/2304.11771) | Brynjolfsson et al. | Artículo (versión abierta) | A | Ver un efecto medido en una empresa | Abierto | 2026-12-29 |
| [Generative AI without guardrails can harm learning](https://pmc.ncbi.nlm.nih.gov/articles/PMC12232635/) | Bastani et al. | Artículo | A | Diseñar el uso educativo | Abierto | 2026-12-29 |
| [Remote Labor Index, actualización](https://safe.ai/blog/significant-increase-in-digital-labor-automation) | CAIS | Informe | C | Seguir lo que hacen los agentes solos | Abierto | 2026-12-29 |
| [Early-2025 AI and developer productivity](https://arxiv.org/abs/2507.09089) | Becker et al. | Prepublicación | C | Aprender a medir sin confiar en la impresión | Abierto | 2026-12-29 |
| [Why LLMs aren't scientists yet](https://arxiv.org/abs/2601.03315) | Trehan y Chopra | Prepublicación | C | Reconocer cómo falla un agente | Abierto | 2026-12-29 |

**Ruta de aprendizaje** (tiempos estimados por el autor)

1. **Empiece aquí.** La actualización del *Remote Labor Index*, con ejemplos visibles de trabajos aceptables y fallidos. 20 minutos.
2. **Aplique.** Escriba un encargo de cinco líneas y pruébelo en [un agente sin código](04-agente-sin-codigo.md). 30 minutos.
3. **Mida.** Las diez tareas de «Medir si a usted le sirve». Una semana.
4. **Vea un caso completo.** [Un artículo convertido en agente](06-articulo-agente.md). 1 hora.
5. **Profundice.** El metaanálisis de Vaccaro et al. y el ensayo de Becker et al., en ese orden. 4 horas.

**Ver también:** [¿Qué es un agente?](01-que-es-un-agente.md) · [Agentes y ciberseguridad](03-agentes-ciberseguridad.md) · [Ética de la IA](../aprendizaje/10-etica-ia.ipynb)

(usos-conclusiones)=
## Conclusiones

Los asistentes de IA mejoran el rendimiento en varias tareas medidas, sobre todo el de personas con menos experiencia. Los agentes que trabajan solos todavía fallan en la mayoría de los encargos profesionales completos, aunque el límite se mueve en meses.

Lo que separa un buen uso de uno malo no es el tema, sino la **verificación**: si hay una prueba externa, cuánto cuesta aplicarla y si el error se puede deshacer. Por eso el mismo agente puede ahorrar tiempo con una base de datos y hacerlo perder con una interpretación.

Falta evidencia sobre agentes en organizaciones reales, en español y en gestión del riesgo. Mientras llega, lo prudente es medir en el propio trabajo, empezar por lo reversible y conservar las decisiones que afectan a otras personas.

(usos-referencias)=
## Referencias

- Bastani, H., Bastani, O., Sungu, A., Ge, H., Kabakcı, Ö., & Mariman, R. (2025). Generative AI without guardrails can harm learning: Evidence from high school mathematics. *Proceedings of the National Academy of Sciences, 122*(26), e2422633122. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12232635/>
- Becker, J., Rush, N., Barnes, E., & Rein, D. (2025). *Measuring the impact of early-2025 AI on experienced open-source developer productivity* (prepublicación). <https://arxiv.org/abs/2507.09089>
- Bisht, H., et al. (2026). *Agentic AI scientists are not built for autonomous scientific discovery* (prepublicación). <https://arxiv.org/abs/2605.08956>
- Boiko, D. A., MacKnight, R., Kline, B., & Gomes, G. (2023). Autonomous chemical research with large language models. *Nature, 624*, 570–578. <https://www.nature.com/articles/s41586-023-06792-0>
- Brynjolfsson, E., Li, D., & Raymond, L. (2025). Generative AI at work. *The Quarterly Journal of Economics, 140*(2), 889–942. <https://academic.oup.com/qje/article/140/2/889/7990658>
- Center for AI Safety [CAIS]. (2026, 1 de julio). *A significant increase in digital labor automation*. <https://safe.ai/blog/significant-increase-in-digital-labor-automation>
- Contractor, Z., & Reyes, G. (2026). *Experimental evidence on the learning impact of generative AI* (prepublicación). <https://arxiv.org/abs/2607.08849>
- Cui, Z. K., et al. (2026). The effects of generative AI on high-skilled work: Evidence from three field experiments with software developers. *Management Science*. <https://pubsonline.informs.org/doi/10.1287/mnsc.2025.00535>
- Dell'Acqua, F., et al. (2026). Navigating the jagged technological frontier: Field experimental evidence of the effects of artificial intelligence on knowledge worker productivity and quality. *Organization Science, 37*(2), 403–423. <https://pubsonline.informs.org/doi/10.1287/orsc.2025.21838>
- Ding, T., Nannapaneni, A., Liu, B., & Zhang, L. (2026). *Autonomous research agents: A survey of AI scientists and the verification gap* (prepublicación). <https://arxiv.org/abs/2608.05179>
- Ju, H., & Aral, S. (2026). *Collaborating with AI agents: A field experiment on teamwork, productivity, and performance* (prepublicación, versión 4). <https://arxiv.org/abs/2503.18238>
- Kwa, T., et al. (2026). *Measuring AI ability to complete long software tasks* (prepublicación, versión 4). <https://arxiv.org/abs/2503.14499>
- Luo, Z., Kasirzadeh, A., & Shah, N. B. (2025). *The more you automate, the less you see: Hidden pitfalls of AI scientist systems* (prepublicación). <https://arxiv.org/abs/2509.08713>
- Martin-Lopez, A., et al. (2026). More code, less understanding? On the impact of AI assistants on developers' productivity and code ownership. *IEEE Transactions on Software Engineering, 52*(7), 2173–2187. <https://ieeexplore.ieee.org/document/11458664/>
- Mazeika, M., et al. (2025). *Remote Labor Index: Measuring AI automation of remote work* (prepublicación). <https://arxiv.org/abs/2510.26787>
- METR. (2026, 24 de febrero). *We are changing our developer productivity experiment design*. <https://metr.org/blog/2026-02-24-uplift-update/>
- Miao, J., Davis, J. R., Zhang, Y., Pritchard, J. K., & Zou, J. (2026). Reimagining research papers as interactive and reliable AI agents. *Nature, 658*(8138), 1272–1280. <https://www.nature.com/articles/s41586-026-11044-y>
- Mitchener, L., et al. (2025). *Kosmos: An AI scientist for autonomous discovery* (prepublicación). <https://arxiv.org/abs/2511.02824>
- Oviedo-Trespalacios, Ó., et al. (2023). The risks of using ChatGPT to obtain common safety-related information and advice. *Safety Science, 167*, 106244. <https://www.sciencedirect.com/science/article/pii/S0925753523001868>
- Rafiezadeh Shahi, K., Kuglitsch, M. M., Bove, J.-B., Ronco, M., & Ghamisi, P. (2026). *Governing generative AI in disaster risk management* (prepublicación). <https://eartharxiv.org/repository/view/11940/>
- Swanson, K., Wu, W., Bulaong, N. L., Pak, J. E., & Zou, J. (2025). The Virtual Lab of AI agents designs new SARS-CoV-2 nanobodies. *Nature, 646*, 716–723. <https://www.nature.com/articles/s41586-025-09442-9>
- Trehan, D., & Chopra, P. (2026). *Why LLMs aren't scientists yet: Lessons from four autonomous research attempts* (prepublicación). <https://arxiv.org/abs/2601.03315>
- Vaccaro, M., Almaatouq, A., & Malone, T. (2024). When combinations of humans and AI are useful: A systematic review and meta-analysis. *Nature Human Behaviour, 8*(12), 2293–2303. <https://www.nature.com/articles/s41562-024-02024-1>
- Wongchamcharoen, P. K., Gulati, K., Fong, M. M., & Nagaraj, A. (2026). *CentaurBench: Benchmarking LLM capabilities on augmenting vs. automating real-world work tasks* (documento de trabajo 35663). NBER. <https://www.nber.org/papers/w35663>
- Xu, F., Ma, J., Li, N., & Cheng, J. C. P. (2025). Large language model applications in disaster management: An interdisciplinary review. *International Journal of Disaster Risk Reduction, 127*, 105642. <https://www.sciencedirect.com/science/article/pii/S2212420925004662>
- Xu, F. F., et al. (2025). TheAgentCompany: Benchmarking LLM agents on consequential real world tasks. *Advances in Neural Information Processing Systems*. <https://arxiv.org/abs/2412.14161>

:::{note} Registro de actualización
:class: dropdown

| Fecha | Cambio | Alcance |
|---|---|---|
| 2026-12-28 | Primera versión, introductoria | Completo |
| 2026-12-29 | Convertido a estructura KN-REV, con evidencia experimental, fracasos documentados, comparación de tareas, guía «delegar, compartir o conservar», resumen visual y pódcast. Se corrigió la idea de que las tareas largas siempre fallan más | Completo |

**Uso de IA:** Claude (Opus 5.6, diciembre de 2026) apoyó la búsqueda, la verificación de fuentes y la redacción, a partir de la pregunta y el esquema aprobados por el autor. Claude es un producto de Anthropic, y algunos de los sistemas evaluados en los estudios citados también lo son. Requieren revisión humana la fórmula de costo, la regla de trabajo, los juicios de confianza, la tabla de tareas y los ejemplos de gestión del riesgo.
:::
