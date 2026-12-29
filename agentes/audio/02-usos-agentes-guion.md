# Guion del pódcast de «Para qué sirven los agentes» (agentes/02-usos-agentes.md). Aprobado por Mauricio, con sus cifras, el 2026-12-29.
# Solo contiene lo que dice el artículo. Sin conteos del libro ni de la búsqueda, porque pueden cambiar.
# Regrabar: python3 ../../mromerot.github.io/scripts/podcast.py audio agentes/02-usos-agentes.md

Ana: Hola, y bienvenidos. Todo el mundo dice que la inteligencia artificial le ahorra tiempo. Pero ¿lo ha medido? De eso trata el artículo Para qué sirven los agentes, del libro Herramientas de ciencia de datos, de Mauricio Romero. Yo soy Ana.
Tomás: Y yo soy Tomás. La aclaración de siempre: somos voces sintéticas, y este guion se preparó con ayuda de inteligencia artificial, a partir del artículo.
Ana: Empecemos por esa pregunta. ¿Uno no se da cuenta de si va más rápido?
Tomás: Parece que no siempre. En un ensayo publicado en dos mil veinticinco por la organización METR, programadores expertos hicieron unas tareas con inteligencia artificial y otras sin ella, al azar. Al terminar creían haber tardado veinte por ciento menos. En realidad tardaron diecinueve por ciento más.
Ana: ¿Entonces no sirve?
Tomás: No es eso. Eran personas muy expertas, en proyectos grandes que conocían de memoria. Los propios autores piden no generalizar. Y en su experimento siguiente, con herramientas más nuevas, los datos apuntan a que se tarda menos, aunque ellos mismos los consideran poco fiables.
Ana: ¿Y hay casos donde sí se midió una mejora?
Tomás: Sí, varios. En un estudio publicado en dos mil veinticinco, en un centro de atención al cliente, un asistente aumentó en promedio quince por ciento los casos resueltos por hora. Y ganaron más las personas con menos experiencia. Los más expertos ganaron poca velocidad y perdieron un poco de calidad.
Ana: Dijiste asistente, no agente.
Tomás: Y es una diferencia clave. Un asistente sugiere, y la persona decide. Un agente planea y actúa por su cuenta. Casi todos los experimentos con personas estudiaron asistentes. Lo que sabemos de unos no se traslada sin más a los otros.
Ana: ¿Y qué se sabe de los agentes que trabajan solos?
Tomás: Hay una prueba con encargos reales de trabajadores independientes: diseño, video, arquitectura, datos. En octubre de dos mil veinticinco, el mejor agente lograba calidad aceptable en dos coma cinco por ciento de los encargos. En julio de dos mil veintiséis, en quince coma ocho por ciento.
Ana: O sea que falla en la mayoría, pero avanza muy rápido.
Tomás: Exacto. Las dos cosas son ciertas. Y una precisión: también mejoraron las condiciones de la prueba, no solo los modelos. Por eso, ante cualquier cifra de estas, hay que mirar la fecha.
Ana: Hablemos de ciencia. He leído que hay agentes que hacen descubrimientos.
Tomás: Hay casos valiosos. Uno planeó y ejecutó experimentos de química. Otro equipo de agentes, con orientación humana, diseñó pequeñas proteínas contra variantes del virus de la covid, y se probaron en un laboratorio real. Lo que tienen en común es que algo externo al agente decidió si había acertado.
Ana: ¿Y cuando el agente interpreta sus propios resultados?
Tomás: Ahí baja la fiabilidad. En un sistema llamado Kosmos, evaluado por sus creadores en dos mil veinticinco, fueron correctas cerca de ochenta y cinco de cada cien afirmaciones basadas en datos. Pero cuando se trataba de sintetizar, solo unas cincuenta y ocho de cada cien.
Ana: Es decir, calcula bien y concluye regular.
Tomás: Así se comportó ese sistema. Y hay otra falla documentada en un estudio de caso: agentes que declaran éxito a pesar de errores evidentes.
Ana: Entonces la solución es que una persona revise.
Tomás: Ayuda, pero no es una garantía. Un análisis de más de cien experimentos, publicado en dos mil veinticuatro, encontró que la combinación de persona e inteligencia artificial rindió, en promedio, peor que el mejor de los dos por separado. Sobre todo cuando había que tomar decisiones.
Ana: Eso sorprende.
Tomás: Mucho. Aun así, la revisión humana puede hacer falta por otras razones: responder ante la ley, proteger derechos o detener una acción dañina.
Ana: ¿Y para aprender? Muchos estudiantes la usan.
Tomás: Depende de quién hace el esfuerzo. En un experimento con estudiantes de secundaria, publicado en dos mil veinticinco, un chat sin restricciones mejoró las notas de los ejercicios. Pero cuando se lo quitaron, sacaron diecisiete por ciento menos que quienes nunca lo tuvieron. Con una versión que daba pistas, casi todo ese daño desapareció.
Ana: Pistas, no respuestas.
Tomás: Esa es la idea. Aunque un experimento más reciente, con universitarios, sí encontró mejoras. La discusión sigue abierta.
Ana: Vamos a lo práctico. ¿Cómo decido si delego una tarea?
Tomás: El artículo propone una cuenta sencilla. Sume lo que tarda en escribir el encargo, lo que tarda en revisar y lo que tardaría en rehacerlo si sale mal. Si eso da menos que hacerlo usted, conviene.
Ana: Dame un ejemplo.
Tomás: Una tarea de una hora. Si revisar toma quince minutos, delegar le cuesta en total unos cuarenta y cuatro. Ahorra. Si revisar toma cuarenta, le cuesta sesenta y nueve. Pierde. Es el mismo agente. Lo que cambió fue el costo de revisar. Los números son un ejemplo del autor, no una medición.
Ana: ¿Y hay una guía más corta?
Tomás: Tres palabras: delegar, compartir o conservar. Delegue lo que se comprueba rápido y se puede deshacer, como buscar duplicados en una base de emergencias. Comparta lo que exige juicio, pero usted puede evaluar, como el borrador de un informe. Y conserve lo que es grave, irreversible o nadie puede verificar.
Ana: Por ejemplo, emitir una alerta a la población.
Tomás: O asignar ayudas, o decir si una vivienda es habitable. El agente puede reunir información. No decide. Y en los tres casos la responsabilidad es de una persona.
Ana: ¿Hay evidencia para Colombia?
Tomás: De agentes, la búsqueda del artículo no encontró experimentos en el país. Sí hay un estudio de dos mil veintitrés, con participación de la Universidad del Norte, sobre los consejos de seguridad que daba una versión antigua de ChatGPT. Encontró respuestas incorrectas o potencialmente dañinas. No evaluó agentes, pero deja una lección: en seguridad, que algo suene bien no basta.
Ana: Entonces, ¿qué hago mañana en mi oficina?
Tomás: Una prueba pequeña. Tome tareas parecidas, decida con una moneda cuáles hace con el agente y mida el tiempo total, incluida la revisión. No será una prueba estadística, pero le dirá si su impresión coincide con el reloj.
Ana: Si me quedo con una sola idea, ¿cuál sería?
Tomás: Antes de delegar, diga cómo sabrá que está bien. Si no puede responder en una frase, comparta la tarea o hágala usted.
Ana: En el artículo están las fuentes, una gráfica para ver cómo se acumulan los errores y una plantilla para escribir un buen encargo. Gracias por escucharnos.
