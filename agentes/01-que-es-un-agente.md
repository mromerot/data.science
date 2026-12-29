---
title: "¿Qué es un agente?"
short_title: "1. Qué es un agente"
subtitle: "Qué convierte a un sistema basado en un LLM en un agente, en qué coinciden y difieren Anthropic, OpenAI y Google, y cuándo se justifica usar uno"
author: "Mauricio Romero T."
date: 2026-12-28
date-modified: 2026-12-28
lang: es
keywords: [agentes de IA, LLM, autonomía, orquestación, herramientas, sistemas multiagente]
kn:
  tipo: REV
  pregunta: "¿Qué hace que un sistema basado en un LLM sea un agente, en qué coinciden y difieren Anthropic, OpenAI y Google, y cuándo se justifica usar uno?"
  proposito: "Fijar una definición operativa de agente y un criterio para decidir su uso"
  audiencia: "Profesionales e investigadores que analizan datos o diseñan sistemas con LLM"
  nivel: avanzado
  alcance: "Agentes de software basados en LLM; 1995-2026; ejemplos de gestión del riesgo en Colombia"
  estado: consolidado
  fuentes-verificadas: 2026-12-28
  metodo-busqueda: "Revisión narrativa con búsqueda documentada"
  hermanos: [agentes/06-articulo-agente.md]
---

:::{anywidget} ../interactivos/podcast.mjs
{"archivo": "01-que-es-un-agente", "titulo": "Escuche el artículo: ¿Qué es un agente?", "nota": "Voces sintéticas (Gemini); guion preparado con ayuda de IA y aprobado por el autor."}
:::

Descargar: {download}`el audio (MP3) <audio/01-que-es-un-agente.mp3>` · {download}`el guion (texto) <audio/01-que-es-un-agente-guion.md>`

:::{note} Ficha del artículo
**Tipo:** KN-REV · Revisión de conocimiento · **Nivel:** avanzado · **Estado:** consolidado

**Pregunta central:** ¿Qué hace que un sistema basado en un LLM sea un agente, en qué coinciden y difieren Anthropic, OpenAI y Google, y cuándo se justifica usar uno?

**Resumen:** Un sistema basado en un LLM es un agente cuando el modelo, y no el código, decide en ejecución la secuencia de acciones con las que persigue un objetivo. Se contrastan las definiciones de tres proveedores con la tradición académica y con dos posturas críticas. Los tres coinciden en objetivo, herramientas y autonomía; difieren en si lo esencial es quién controla la ejecución o qué capacidades tiene el sistema. Se recomienda usar la arquitectura más simple que resuelva la tarea y tratar la autonomía como una decisión de diseño.

**Fuentes verificadas el:** 2026-12-28
:::

:::{anywidget} interactivos/resumen-agente.mjs
{}
:::

:::{important} Objetivos
Al terminar esta página podrá distinguir un agente de una llamada a un LLM, de un flujo y de un sistema multiagente; explicar su arquitectura; y justificar qué grado de autonomía conviene a una tarea.
:::

:::{tip} Vocabulario clave
Los términos que se usan en toda la sección:

| Término | Significado |
|---|---|
| **LLM** (*large language model*) | Modelo de lenguaje de gran escala. Genera texto, o llamadas estructuradas, a partir de una secuencia de entrada. |
| **Token** | Unidad en que el modelo divide el texto. Determina el costo y el límite de entrada. |
| **Inferencia** | Una ejecución del modelo: entra un contexto, sale una respuesta. |
| **Ventana de contexto** | Máximo de tokens que el modelo puede considerar en una inferencia. |
| **Herramienta** (*tool*) | Función externa que el modelo puede solicitar: consultar una base, ejecutar código, enviar un mensaje. |
| **Esquema** (*schema*) | Descripción formal de una herramienta: nombre, propósito y tipo de cada argumento. |
| **Llamada a herramienta** (*tool call*) | Petición estructurada del modelo. Nombra la herramienta y sus argumentos; no la ejecuta. |
| **Orquestador** | Programa que recibe las peticiones, las valida, las ejecuta y vuelve a invocar al modelo. |
| ***Harness*** | Toda la infraestructura que rodea al modelo: orquestador, herramientas, permisos, memoria y registro. |
| **Flujo** (*workflow*) | Secuencia de pasos fijada en el código, aunque algunos los resuelva un LLM. |
| **Trayectoria** | Serie de acciones y observaciones que un agente recorre en una tarea. |
| **Barrera de control** (*guardrail*) | Comprobación que limita lo que el agente puede recibir, hacer o responder. |
| **Aprobación humana** (*human in the loop*) | Pausa en la que una persona autoriza, corrige o rechaza una acción. |
| **MCP** (*Model Context Protocol*) | Protocolo abierto para conectar aplicaciones de LLM con herramientas y datos externos. |
| **Inyección de instrucciones** (*prompt injection*) | Órdenes escondidas en los datos que el agente lee, para desviarlo de su objetivo. |
:::

(agente-introduccion)=
## Introducción

El término *agente* carece de una definición única. Anthropic (2024) reconoce que algunos lo aplican a sistemas autónomos que operan durante periodos prolongados y otros a implementaciones que siguen flujos predefinidos. La ambigüedad tiene consecuencias prácticas: dos productos llamados «agente» pueden diferir en costo, riesgo, forma de evaluarse y grado de supervisión que exigen.

Este artículo responde tres preguntas encadenadas: qué hace que un sistema basado en un LLM sea un agente, en qué coinciden y difieren las definiciones de Anthropic, OpenAI y Google, y cuándo se justifica construir uno. Se limita a agentes de **software** basados en LLM; no cubre robots ni agentes entrenados solo por refuerzo.

Es una **revisión narrativa con búsqueda documentada**, hecha por un autor con apoyo de IA. No es una revisión sistemática. El detalle de la búsqueda está en [Síntesis crítica](#agente-sintesis).

(agente-fundamentos)=
## Fundamentos conceptuales

### El agente en la IA clásica

El concepto es muy anterior a los LLM. Russell y Norvig (1995) lo definen de forma amplia: es agente todo aquello que percibe su entorno mediante sensores y actúa sobre él mediante efectores. Con ese criterio, un termostato también lo es.

Wooldridge y Jennings (1995) proponen una noción más exigente, con cuatro propiedades:

| Propiedad | Qué exige | Equivalente en un agente con LLM |
|---|---|---|
| **Autonomía** | Operar sin intervención directa y controlar sus acciones y su estado | El modelo elige el siguiente paso |
| **Capacidad social** | Interactuar con otros agentes o personas | Conversación, delegación a otros agentes |
| **Reactividad** | Percibir el entorno y responder a sus cambios | Lectura de los resultados de las herramientas |
| **Proactividad** | Tomar la iniciativa para cumplir objetivos | Planeación y corrección sin que se le indique cada paso |

La tercera columna es una interpretación propia: el texto de 1995 no se refería a modelos de lenguaje.

:::{warning} Otro sentido del término en gestión del riesgo
En simulación, un **modelo basado en agentes** representa personas u organizaciones con reglas propias para estudiar el comportamiento colectivo. Es el sentido usado, por ejemplo, en el estudio colombiano del comportamiento social ante un sismo de Pérez-Orozco et al. (2023) y en la revisión sobre resiliencia comunitaria de Melendez et al. (2021). Allí el agente es una **entidad simulada**; aquí es un **sistema que ejecuta tareas**.
:::

### Del modelo al sistema

Un **agente** es un sistema de software en el que un modelo de lenguaje de gran escala (LLM) actúa como **controlador del flujo de ejecución**: en cada iteración, y a partir del estado acumulado en su contexto, selecciona la siguiente acción, sea invocar una herramienta con determinados argumentos, revisar su plan ante un error o dar por terminada la tarea. Se le especifica un **objetivo** y unas restricciones, no una secuencia de instrucciones; la trayectoria se determina en tiempo de ejecución.

El modelo, de forma aislada, es una función sin estado que genera texto a partir de una secuencia de entrada: no ejecuta código ni modifica sistemas externos. La capacidad de actuar proviene de la infraestructura que lo rodea (*harness*): un conjunto de **herramientas** declaradas mediante esquemas y un **orquestador** que valida cada llamada solicitada, la ejecuta, incorpora el resultado al contexto y vuelve a invocar al modelo hasta cumplir una condición de parada.

### Formulación mínima

El comportamiento puede escribirse como un proceso iterativo. Si $h_t$ es el historial hasta el paso $t$, $\mathcal{T}$ el conjunto de herramientas y $\pi_\theta$ la política que implementa el LLM:

$$
a_t \sim \pi_\theta(\,\cdot \mid h_t, \mathcal{T}), \qquad o_t = E(a_t), \qquad h_{t+1} = h_t \oplus (a_t, o_t)
$$

Aquí $a_t$ es la acción elegida, $E$ la ejecución en el entorno, $o_t$ la observación y $\oplus$ la incorporación al historial. De esta notación, que es una simplificación propia, se desprenden tres hechos:

- **La acción se muestrea.** La misma tarea puede producir trayectorias distintas, de modo que una sola ejecución exitosa no demuestra fiabilidad.
- **El estado vive en $h_t$, no en el modelo.** Lo que no entra al contexto, no existe para la decisión.
- **$E$ está fuera del modelo.** Es el lugar para validar, autorizar y registrar.

(agente-estado)=
## Estado del conocimiento

### De responder a actuar

El paso decisivo fue **intercalar razonamiento y acción**. ReAct mostró que un LLM que alterna trazas de razonamiento con acciones puede actualizar su plan y manejar excepciones con información externa. En dos entornos de decisión, ALFWorld y WebShop, superó a métodos de imitación y de aprendizaje por refuerzo en 34 y 10 puntos porcentuales de éxito, con uno o dos ejemplos en la instrucción (Yao et al., 2023).

Los agentes actuales conservan ese patrón. Anthropic (2025a) lo reduce a su mínima expresión: un LLM que usa herramientas de forma autónoma, en un ciclo. Pulse cada paso:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "flujo", "titulo": "El ciclo de un agente", "pasos": [
 {"t": "Objetivo", "quien": "Persona", "d": "Se especifican el resultado esperado, las restricciones y el criterio de aceptación. Por ejemplo: «Compare los reportes de emergencias de Mocoa en 2023 y 2024; no atribuya causas»."},
 {"t": "Decidir", "quien": "Modelo", "d": "Con el historial y los esquemas de las herramientas, el modelo emite una <b>llamada estructurada</b>: nombre de la herramienta y argumentos. No ejecuta nada."},
 {"t": "Validar y ejecutar", "quien": "Orquestador", "d": "Comprueba la llamada contra el esquema y los permisos, pide aprobación si corresponde y ejecuta. Es el punto donde se aplica el control."},
 {"t": "Observar", "quien": "Orquestador", "d": "El resultado o el error se agrega al contexto. Esa <b>evidencia del entorno</b> permite evaluar el avance y corregir el plan."},
 {"t": "Terminar", "quien": "Modelo", "d": "El modelo responde sin solicitar más herramientas, o el orquestador detiene la ejecución por límite de pasos, de gasto o por error."}],
 "vuelve": "Los pasos 2 a 4 se repiten hasta cumplir una condición de parada."}
:::

### La anatomía es estable

Las descripciones de la industria y de la academia convergen en los mismos componentes, con nombres distintos. OpenAI (2025) enumera modelo, herramientas e instrucciones. Google (Wiesinger et al., 2024) habla de modelo, herramientas y una capa de orquestación. La revisión de Wang et al. (2024) organiza la arquitectura en perfil, memoria, planeación y acción.

| Componente | Función | Decisión de diseño | Ejemplo |
|---|---|---|---|
| **Modelo** | Interpretar el estado y elegir la acción | Capacidad frente a costo y latencia | Claude, GPT o Gemini |
| **Instrucciones** | Fijar papel, reglas y criterio de aceptación | Precisión sin convertirlas en un guion | «Toda cifra debe provenir de una herramienta» |
| **Herramientas** | Leer y modificar el entorno | Pocas, con esquemas inequívocos; separar lectura de escritura | `contar_reportes`, `guardar_resumen` |
| **Memoria y contexto** | Conservar el estado útil | Qué entra, qué se resume y qué se guarda fuera | Conteos ya consultados |
| **Orquestación** | Repetir el ciclo y decidir cuándo parar | Límite de pasos, tiempo y gasto | Máximo de ocho iteraciones |
| **Control** | Autorizar, aislar y registrar | Qué acciones requieren aprobación | Guardar un archivo pide permiso |

### El contexto es un recurso escaso

Agregar información no siempre mejora la decisión. Anthropic (2025a) describe la degradación del contexto (*context rot*): a medida que crece el número de tokens, disminuye la capacidad del modelo para recuperar con exactitud lo que contienen. Como el historial $h_t$ aumenta en cada paso, las tareas largas exigen seleccionar, resumir y almacenar fuera del contexto.

### La fiabilidad va detrás de la capacidad

Que un agente resuelva una tarea una vez no implica que la resuelva siempre. En τ-bench, una prueba con usuarios simulados, herramientas y reglas de un dominio, los mejores agentes evaluados en 2024 resolvían menos del 50 % de las tareas. La proporción que acertaba en **ocho intentos seguidos** era inferior al 25 % en el dominio de comercio (Yao et al., 2024). Los modelos han cambiado desde entonces, por lo que las cifras no describen el estado actual; el método, medir la consistencia y no solo el acierto, sigue vigente.

(agente-perspectivas)=
## Perspectivas en contraste

### Tres proveedores, dos énfasis

| Proveedor | Qué es un agente | Qué lo distingue | Qué excluye |
|---|---|---|---|
| **Anthropic** (2024, 2025a) | Un sistema en el que el LLM dirige dinámicamente su proceso y su uso de herramientas; en versión breve, un LLM que usa herramientas con autonomía en un ciclo | **Quién controla** el cómo | Los flujos, donde el código define el camino. Ambos son «sistemas agénticos» |
| **OpenAI** (2025) | Un sistema que cumple tareas en nombre del usuario de forma independiente | El LLM **gestiona la ejecución**: reconoce cuándo terminó, corrige y devuelve el control si falla | *Chatbots* simples, LLM de un solo turno y clasificadores |
| **Google** (Wiesinger et al., 2024; Google Cloud, 2026) | Una aplicación que busca un objetivo observando el mundo y actuando con sus herramientas; software que persigue objetivos en nombre del usuario | **Qué capacidades** tiene: razonamiento, planeación, memoria, autonomía | Los *bots* de reglas. El asistente es un agente que colabora bajo supervisión |

**Coinciden** en tres elementos: hay un objetivo delegado, hay herramientas para actuar y hay algún grado de autonomía.

**Difieren** en el criterio que delimita la categoría. Anthropic y OpenAI usan uno **arquitectónico**: importa quién controla la ejecución, y eso se puede comprobar leyendo el código. Google usa uno **funcional**, basado en capacidades, más cercano a la tradición académica y más difícil de verificar, porque razonar o planear admiten grados.

La definición de Google también es la más extensa: incluye aprender y adaptarse. Conviene leerla con cuidado. Un agente con memoria puede usar en una sesión lo que guardó en otra, pero eso no modifica los parámetros del modelo.

:::{note} Quién define también vende
Las tres empresas comercializan modelos y plataformas de agentes. Sus documentos son la fuente primaria de cómo usan el término, no una evaluación independiente de su utilidad.
:::

### La academia: una cuestión de grado

Kapoor et al. (2025) no proponen otra definición: tratan lo *agéntico* como un **espectro**. Un sistema lo es más cuanto más complejos sean su entorno y sus objetivos, menos supervisión requiera y más dependa del LLM su flujo de control. Desde esa óptica, preguntar si algo «es o no» un agente resulta menos útil que preguntar **cuánto** lo es y en qué dimensión.

### La crítica: ni tanta utilidad ni tanta autonomía

Dos objeciones independientes matizan el entusiasmo:

- **Evaluación deficiente.** Kapoor et al. (2025) sostienen que muchas pruebas miden solo el acierto e ignoran el costo, lo que favorece agentes innecesariamente complejos y caros. También señalan falta de estandarización y de reproducibilidad.
- **Riesgo creciente con la autonomía.** Mitchell et al. (2025), de Hugging Face, argumentan que los riesgos para las personas aumentan con el control que se cede, y que no deberían desarrollarse agentes **plenamente** autónomos. Es una posición normativa publicada como prepublicación, no un resultado experimental.

(agente-comparativo)=
## Análisis comparativo

La pregunta de diseño no es «¿agente o no?», sino qué arquitectura corresponde a la tarea. Se comparan cuatro con los mismos criterios: quién controla el flujo, qué tan predecible es, cuánto cuesta, cómo se evalúa y cómo falla.

| Criterio | Llamada única a un LLM | Flujo | Agente | Multiagente |
|---|---|---|---|---|
| **Control del flujo** | No hay flujo | El código | El LLM | Varios LLM coordinados |
| **Predictibilidad** | Alta en la forma, variable en el contenido | Alta | Media o baja | Baja |
| **Costo y latencia** | Mínimos | Acotados y conocidos | Variables: dependen de la trayectoria | Los más altos |
| **Evaluación** | Comparar la respuesta | Probar cada paso | Resultado, trayectoria y consistencia | Lo anterior y la coordinación |
| **Fallo típico** | Respuesta sin sustento | Un caso no previsto | Acumulación de errores, desvío del objetivo | Descoordinación entre agentes |
| **Úsela si…** | Basta con transformar un texto | Los pasos se conocen de antemano | El camino depende de lo que se encuentre | Hay partes realmente paralelas |

La valoración es una síntesis propia a partir de Anthropic (2024, 2025b), OpenAI (2025) y Cemri et al. (2025). La misma tarea muestra la diferencia:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "comparar", "titulo": "¿Quién decide el siguiente paso?", "sub": "Resumen mensual de emergencias. En azul, lo que decide o redacta el modelo. Los pasos son un ejemplo."}
:::

Cada escalón compra flexibilidad con costo y con incertidumbre. Anthropic (2025b) informa que, en sus datos, los agentes consumen cerca de **4 veces** más tokens que un chat, y los sistemas multiagente cerca de **15 veces** más. En la misma publicación, un sistema multiagente superó en 90,2 % a un agente único en una evaluación interna de investigación. Son cifras reportadas por la propia empresa, sobre tareas que se prestan a dividirse.

La evidencia independiente es menos favorable. Cemri et al. (2025) encuentran que las ganancias de los sistemas multiagente en pruebas conocidas suelen ser mínimas. Identifican 14 modos de fallo, agrupados en diseño del sistema, desalineación entre agentes y verificación de la tarea. OpenAI (2025) aconseja, por su parte, agotar primero las capacidades de un solo agente.

(agente-sintesis)=
## Síntesis crítica

### Una definición operativa

De las fuentes revisadas se desprende la siguiente definición, que es una **propuesta propia**:

:::{important} Definición integrada
Un **agente basado en un LLM** es un sistema de software que persigue un objetivo delegado actuando sobre un entorno mediante herramientas, y en el que el modelo determina en tiempo de ejecución la secuencia de acciones a partir de lo que observa, dentro de los límites que impone el software que lo contiene.
:::

De ella salen cuatro condiciones comprobables. Si falta una, conviene usar otro nombre:

| Condición | Pregunta de verificación | Si falta, es… |
|---|---|---|
| **Objetivo delegado** | ¿Recibe un resultado por lograr y no una lista de pasos? | Una automatización |
| **Acción** | ¿Puede consultar o modificar algo fuera del modelo? | Un generador de texto |
| **Realimentación** | ¿El resultado de una acción influye en la siguiente? | Una ejecución a ciegas |
| **Control del flujo** | ¿El modelo decide qué sigue y cuándo parar? | Un flujo |

Los **límites** no hacen que un sistema sea agente, pero sí que sea utilizable. Por eso aparecen en la definición como propiedad del software y no del modelo.

### Qué está claro y qué sigue en disputa

| Asunto | Estado | Confianza |
|---|---|---|
| Un agente combina modelo, herramientas y un ciclo con realimentación | Consenso entre proveedores y academia | Alta |
| Conviene empezar por la arquitectura más simple | Consenso entre Anthropic y OpenAI, coherente con la crítica académica | Alta |
| La autonomía puede diseñarse con independencia de la capacidad | Bien argumentado (Feng et al., 2025), con poca prueba empírica | Media |
| Los sistemas multiagente superan a uno solo | Resultados contradictorios; depende de la tarea | Baja |
| Los agentes son fiables en tareas largas sin supervisión | Evidencia limitada, y las pruebas envejecen rápido | Baja |

La confianza es un juicio del autor sobre las fuentes revisadas, no una medición.

### Vacíos

- **Evaluación en español y en contextos locales.** Entre las fuentes revisadas no apareció ninguna prueba de agentes basados en LLM en gestión del riesgo en Colombia. Es un vacío de esta búsqueda, no una demostración de que no existan.
- **Costo por tarea resuelta.** Se informa poco, aunque es el dato que decide si un agente es viable.
- **Responsabilidad.** Las fuentes técnicas describen cómo detener a un agente, no quién responde por sus actos.

:::{note} Cómo se hizo la búsqueda
:class: dropdown

Consulta del 2026-12-28 en documentos oficiales de los tres proveedores, OpenAlex, arXiv y dos fuentes colombianas del autor: la hoja Vigilancia-CTeI y la base de texto completo RAG-GRD. Se revisaron 40 documentos y se incluyeron 18. La tabla completa, con el motivo de cada exclusión, está en {download}`fuentes en bruto <data/que-es-un-agente-fuentes.csv>`.

**Criterios de inclusión:** define el término, describe la arquitectura, aporta evidencia sobre desempeño o critica el concepto. **Límites:** un solo revisor; OpenAlex se consultó con dos cadenas en inglés y se revisaron solo los primeros resultados de cada una; varios artículos se leyeron en resumen y no completos, como indica la tabla. Estos atajos pueden haber dejado por fuera trabajos relevantes, sobre todo los que no están en inglés.
:::

(agente-implicaciones)=
## Implicaciones y uso

### Guía de decisión

Responda en orden y deténgase en la primera que se cumpla:

1. **¿Se resuelve con reglas o una consulta a la base de datos?** Escriba un programa sin IA.
2. **¿Basta con transformar, resumir o clasificar un texto?** Use una llamada única.
3. **¿Los pasos se conocen de antemano?** Construya un flujo.
4. **¿El camino depende de lo que se encuentre?** Considere un agente, si además se cumplen estas condiciones:
   - el valor del resultado justifica un costo variable;
   - el modelo ya resuelve bien los pasos por separado;
   - los errores se pueden **detectar y revertir**.
5. **¿Hay subtareas independientes que un solo agente no alcanza a cubrir?** Evalúe un sistema multiagente, comparándolo con uno solo.

OpenAI (2025) señala tres situaciones propicias para un agente: decisiones con matices y excepciones, conjuntos de reglas difíciles de mantener y dependencia de datos no estructurados.

### Cuánta autonomía conceder

La autonomía es una decisión de diseño distinta de la capacidad: un sistema muy capaz puede operar con poca. Feng et al. (2025) la gradúan según el **papel que conserva la persona**. Los ejemplos de gestión del riesgo son propuesta propia:

| Nivel | La persona es… | Qué hace el agente | Ejemplo razonable |
|---|---|---|---|
| 1 | **Operadora** | Actúa cuando se le ordena | Buscar un artículo en un reglamento |
| 2 | **Colaboradora** | Planea y ejecuta a la par | Depurar juntos una base de emergencias |
| 3 | **Consultada** | Lleva la iniciativa y pide criterio | Proponer cómo clasificar reportes ambiguos |
| 4 | **Aprobadora** | Solo interrumpe en casos riesgosos o previstos | Preparar un boletín y esperar la firma |
| 5 | **Observadora** | Opera solo, bajo monitoreo | Vigilar una página y anotar los cambios |

Suba de nivel solo con evidencia de que el anterior funciona, y reserve el quinto para tareas de **solo lectura o reversibles**. Una alerta a la población, una orden de evacuación o un giro de recursos requieren decisión humana, por precisa que parezca la recomendación.

### Mínimos antes de poner uno en uso

- Un conjunto de casos con respuesta conocida, ejecutado **varias veces** para medir la consistencia.
- Costo y tiempo por tarea **resuelta**, no por llamada.
- Límite de pasos, de tiempo y de gasto.
- Aprobación humana para enviar, borrar, publicar y pagar.
- Registro completo de cada trayectoria.

La seguridad se trata en [Agentes y ciberseguridad](03-agentes-ciberseguridad.md).

### Práctica

1. Tome un producto que se anuncie como «agente» y aplíquele las cuatro condiciones de la definición integrada. ¿Las cumple?
2. Clasifique estas tareas en una de las cuatro arquitecturas: *(a)* extraer tres cifras de un boletín con formato fijo; *(b)* averiguar por qué una cifra no coincide con la del mes anterior; *(c)* traducir un comunicado.
3. Para la tarea *(b)*, ¿qué nivel de autonomía concedería y qué herramientas pedirían permiso?

:::{dropdown} Respuestas
1. La condición que más suele faltar es el **control del flujo**. Pregunte al proveedor si los pasos están fijos en el código y quién decide cuándo termina.
2. *(a)* **Flujo**, o un programa sin IA si el formato nunca cambia. *(b)* **Agente**: cada hallazgo determina la siguiente consulta. *(c)* **Llamada única**.
3. Un nivel 3 es razonable: el agente investiga y consulta ante la duda. Le bastan herramientas de lectura; corregir la cifra en la base debería requerir aprobación.
:::

(agente-recursos)=
## Recursos y ruta de aprendizaje

Nivel de fuente: **A**, canónica; **B**, de apoyo; **C**, de consulta, sin revisión por pares. Los documentos de los proveedores son A para definir su propio uso del término y C para afirmaciones sobre desempeño.

| Recurso | Autor | Tipo | Nivel | Para qué sirve | Acceso | Verificado |
|---|---|---|---|---|---|---|
| [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Anthropic | Guía técnica | A / C | Flujos frente a agentes | Abierto | 2026-12-28 |
| [A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) | OpenAI | Guía técnica | A / C | Componentes y cuándo construir | Abierto | 2026-12-28 |
| [What are AI agents?](https://cloud.google.com/discover/what-are-ai-agents) | Google Cloud | Documentación | A / C | Capacidades; agente, asistente y *bot* | Abierto | 2026-12-28 |
| [Intelligent agents: theory and practice](https://www.cs.ox.ac.uk/people/michael.wooldridge/pubs/ker95.pdf) | Wooldridge y Jennings | Artículo | A | Origen del concepto | Abierto | 2026-12-28 |
| [ReAct](https://arxiv.org/abs/2210.03629) | Yao et al. | Artículo de congreso | A | Razonamiento y acción intercalados | Abierto | 2026-12-28 |
| [AI agents that matter](https://arxiv.org/abs/2407.01502) | Kapoor et al. | Artículo | A | Crítica de la evaluación | Abierto | 2026-12-28 |
| [Levels of autonomy for AI agents](https://arxiv.org/abs/2506.12469) | Feng et al. | Ensayo | B | Graduar la autonomía | Abierto | 2026-12-28 |
| [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic | Guía técnica | C | Gestión del contexto | Abierto | 2026-12-28 |

**Ruta de aprendizaje** (tiempos estimados por el autor)

1. **Empiece aquí.** Distinguir flujo de agente: *Building effective agents*. 40 minutos.
2. **Fundamentos.** Ver el ciclo funcionando con un modelo simulado: [Agentes y RAG](../aprendizaje/09-agentes-rag.ipynb). 1 hora.
3. **Construya.** El mismo agente en tres proveedores: [Construir un agente](05-agente-con-codigo.md). 2 horas.
4. **Estado del arte.** ReAct y *AI agents that matter*, en ese orden. 3 horas.
5. **Profundice.** *Levels of autonomy* y el [caso aplicado](06-articulo-agente.md). 2 horas.

**Ver también:** [Para qué sirven los agentes](02-usos-agentes.md) · [Agentes y ciberseguridad](03-agentes-ciberseguridad.md) · [Un artículo que se convierte en agente](06-articulo-agente.md)

(agente-conclusiones)=
## Conclusiones

Un sistema basado en un LLM es un agente cuando el modelo decide, en ejecución y según lo que observa, las acciones con las que persigue un objetivo delegado. Anthropic, OpenAI y Google coinciden en el objetivo, las herramientas y la autonomía. Los dos primeros delimitan el concepto por **quién controla la ejecución**; Google, por **las capacidades** del sistema. El primer criterio es más útil para diseñar y auditar, porque se puede comprobar.

Se justifica usar uno cuando el camino no se conoce de antemano, el resultado compensa un costo variable y los errores se pueden detectar y revertir. En los demás casos, un flujo o un programa corriente serán más baratos y predecibles.

Quedan abiertas la fiabilidad en tareas largas, la ventaja real de los sistemas multiagente y la responsabilidad por lo que un agente hace. Mientras tanto, la autonomía debe concederse por evidencia, no por defecto.

(agente-referencias)=
## Referencias

- Anthropic. (2024). *Building effective agents*. <https://www.anthropic.com/engineering/building-effective-agents>
- Anthropic. (2025a). *Effective context engineering for AI agents*. <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>
- Anthropic. (2025b). *How we built our multi-agent research system*. <https://www.anthropic.com/engineering/multi-agent-research-system>
- Cemri, M., et al. (2025). Why do multi-agent LLM systems fail? *Advances in Neural Information Processing Systems, 38*. <https://arxiv.org/abs/2503.13657>
- Feng, K. J. K., McDonald, D. W., & Zhang, A. X. (2025). *Levels of autonomy for AI agents*. Knight First Amendment Institute. <https://arxiv.org/abs/2506.12469>
- Google Cloud. (2026). *What are AI agents? Definition, examples, and types*. <https://cloud.google.com/discover/what-are-ai-agents>
- Kapoor, S., Stroebl, B., Siegel, Z. S., Nadgir, N., & Narayanan, A. (2025). AI agents that matter. *Transactions on Machine Learning Research*. <https://arxiv.org/abs/2407.01502>
- Melendez et al. (2021). Computational models of community resilience. *Natural Hazards*. <https://link.springer.com/article/10.1007/s11069-021-05118-5>
- Mitchell, M., Ghosh, A., Luccioni, A. S., & Pistilli, G. (2025). *Fully autonomous AI agents should not be developed* (prepublicación). <https://arxiv.org/abs/2502.02649>
- Model Context Protocol. (2026). *Specification*. <https://modelcontextprotocol.io/specification/latest>
- OpenAI. (2025). *A practical guide to building agents*. <https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf>
- Pérez-Orozco, A. B., Blanco-Carvajal, E., Pedraza-Ballén, J. R., & Galvis-Cuadrado, M. A. (2023). Sistema multiagente para el análisis del comportamiento social ante un acontecimiento sismológico. *AiBi Revista de Investigación, Administración e Ingeniería*. <https://revistas.udes.edu.co/aibi/article/view/3249>
- Russell, S., & Norvig, P. (1995). *Artificial intelligence: A modern approach* (cap. 2). Prentice Hall. <https://people.eecs.berkeley.edu/~russell/aima1e/chapter02.pdf>
- Wang, L., et al. (2024). A survey on large language model based autonomous agents. *Frontiers of Computer Science*. <https://link.springer.com/article/10.1007/s11704-024-40231-1>
- Wiesinger, J., Marlow, P., & Vuskovic, V. (2024). *Agents* (documento técnico de Google). Copia consultada: <https://ppc.land/content/files/2025/01/Newwhitepaper_Agents2.pdf>
- Wooldridge, M., & Jennings, N. R. (1995). Intelligent agents: Theory and practice. *The Knowledge Engineering Review, 10*(2). <https://www.cs.ox.ac.uk/people/michael.wooldridge/pubs/ker95.pdf>
- Yao, S., et al. (2023). ReAct: Synergizing reasoning and acting in language models. *ICLR 2023*. <https://arxiv.org/abs/2210.03629>
- Yao, S., Shinn, N., Razavi, P., & Narasimhan, K. (2024). *τ-bench: A benchmark for tool-agent-user interaction in real-world domains* (prepublicación). <https://arxiv.org/abs/2406.12045>

:::{note} Registro de actualización
:class: dropdown

| Fecha | Cambio | Alcance |
|---|---|---|
| 2026-12-28 | Primera versión, introductoria | Completo |
| 2026-12-28 | Convertido a estructura KN-REV, con nivel avanzado, vocabulario clave, resumen visual y pódcast | Completo |

**Uso de IA:** Claude (Opus 5.6, diciembre de 2026) apoyó la búsqueda, la verificación de fuentes y la redacción, a partir de la pregunta y el esquema aprobados por el autor. Requieren revisión humana la definición integrada, los juicios de confianza y los ejemplos de gestión del riesgo.
:::
