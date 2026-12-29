# Guion del pódcast de «¿Qué es un agente?» (agentes/01-que-es-un-agente.md). Aprobado por Mauricio, con sus cifras, el 2026-12-28.
# Solo contiene lo que dice el artículo. Sin conteos del libro ni de la búsqueda, porque pueden cambiar.
# Regrabar: python3 ../../mromerot.github.io/scripts/podcast.py audio agentes/01-que-es-un-agente.md

Ana: Hola, y bienvenidos. Hoy vamos a responder una pregunta que parece sencilla y no lo es: ¿qué es un agente de inteligencia artificial? Es el tema del artículo que abre la sección de agentes del libro Herramientas de ciencia de datos, de Mauricio Romero. Yo soy Ana.
Tomás: Y yo soy Tomás. Como siempre, una aclaración: somos voces sintéticas, y este guion se preparó con ayuda de inteligencia artificial, a partir del artículo.
Ana: Tomás, hoy todo se vende como agente. ¿Hay una definición?
Tomás: No hay una sola. La propia empresa Anthropic reconoce que unos llaman agente a un sistema autónomo que trabaja durante mucho tiempo, y otros, a un programa que sigue pasos ya definidos. Y esa confusión tiene consecuencias: dos productos con el mismo nombre pueden ser muy distintos en costo, en riesgo y en la supervisión que necesitan.
Ana: ¿Es una idea nueva?
Tomás: No, es bastante anterior a estos modelos. En mil novecientos noventa y cinco, Russell y Norvig decían que un agente es todo aquello que percibe su entorno y actúa sobre él. Con esa definición, hasta un termostato es un agente.
Ana: Queda un poco amplia.
Tomás: Por eso, ese mismo año, Wooldridge y Jennings pidieron más: que sea autónomo, que se relacione con otros, que reaccione a los cambios y que tome la iniciativa para cumplir un objetivo.
Ana: Una duda, para quienes trabajan en gestión del riesgo. Allí también se habla de modelos basados en agentes.
Tomás: Y es otra cosa. En esas simulaciones, el agente es una persona o una organización representada con reglas, por ejemplo para estudiar cómo se comporta la gente ante un sismo. Aquí hablamos de un sistema que ejecuta tareas.
Ana: Entonces vamos al agente de hoy. ¿Qué tiene por dentro?
Tomás: Un modelo de lenguaje, que por sí solo únicamente genera texto. No ejecuta código ni envía correos. Lo que le permite actuar es lo que lo rodea: unas herramientas y un programa que hace de orquestador.
Ana: Dame un ejemplo de cómo trabajan juntos.
Tomás: Le pido comparar las emergencias reportadas en Mocoa en dos años. El modelo decide: necesito consultar los datos del primer año. Pero no los consulta; hace una petición. El orquestador revisa que esa petición sea válida y esté permitida, ejecuta la consulta y le devuelve el resultado. El modelo lo observa y decide qué sigue. Y así, hasta terminar.
Ana: O sea, un ciclo: decidir, ejecutar, observar.
Tomás: Exacto. Un trabajo de dos mil veintitrés, llamado ReAct, mostró el valor de intercalar el razonamiento con la acción. Y Anthropic hoy lo resume en muy pocas palabras: un modelo que usa herramientas, con autonomía, en un ciclo.
Ana: ¿Y las otras empresas dicen lo mismo?
Tomás: Coinciden en lo básico. Anthropic, OpenAI y Google hablan de un objetivo, de herramientas y de autonomía. La diferencia está en qué consideran esencial. Para Anthropic y OpenAI, lo que importa es quién controla la ejecución. Si los pasos están escritos en el código, eso es un flujo de trabajo. Si los decide el modelo, es un agente.
Ana: ¿Y para Google?
Tomás: Google lo describe por sus capacidades: que razone, que planee, que tenga memoria, que se adapte.
Ana: ¿Cuál es más útil?
Tomás: El artículo se inclina por la primera, por una razón práctica: quién controla la ejecución se puede comprobar mirando el código. En cambio, razonar o planear tienen grados, y son más difíciles de verificar.
Ana: Aunque las tres empresas venden agentes.
Tomás: Y conviene no olvidarlo. Sus documentos nos dicen cómo usan la palabra, pero no son una evaluación independiente. Por eso el artículo también consulta a la academia. Kapoor y sus colegas, por ejemplo, lo ven como un espectro: más que preguntar si algo es o no es un agente, conviene preguntar cuánto lo es.
Ana: Con todo eso, ¿a qué definición llega el artículo?
Tomás: A una propuesta propia, y lo dice claramente. Un agente es un sistema que persigue un objetivo que alguien le delegó, que actúa mediante herramientas, y en el que el modelo decide sobre la marcha qué hacer, según lo que observa y dentro de los límites que le pone el software.
Ana: ¿Cómo lo uso para saber si un producto es de verdad un agente?
Tomás: Con unas preguntas. ¿Recibe un resultado por lograr, o una lista de pasos? ¿Puede consultar o cambiar algo fuera de sí mismo? ¿Lo que encuentra influye en lo que hace después? Y la que más suele fallar: ¿es el modelo el que decide qué sigue y cuándo parar?
Ana: Si la respuesta es no, ¿es un mal producto?
Tomás: Para nada. Muchas veces es la mejor opción. Si los pasos se conocen de antemano, un flujo fijo es más barato y más predecible. Y si basta con unas reglas, ni siquiera hace falta inteligencia artificial.
Ana: Hablemos de costos.
Tomás: Anthropic informó en dos mil veinticinco que, en sus datos, un agente consume cerca de cuatro veces más texto procesado que un chat. Y un sistema con varios agentes, cerca de quince veces más. Es un dato de la propia empresa, así que hay que tomarlo como tal.
Ana: ¿Y varios agentes juntos trabajan mejor que uno?
Tomás: Depende. Anthropic reportó una mejora grande en una prueba interna. Pero un estudio de Cemri y sus colegas encontró que las ganancias suelen ser mínimas en pruebas conocidas, y que muchos fallos vienen de la descoordinación. OpenAI aconseja aprovechar primero un solo agente.
Ana: ¿Y son confiables?
Tomás: Aquí hay una idea clave: acertar una vez no es ser confiable. En una prueba de dos mil veinticuatro, llamada tau-bench, los mejores agentes resolvían menos de la mitad de las tareas. Y al pedirles acertar ocho veces seguidas, en tareas de comercio, lo lograban en menos de una de cada cuatro.
Ana: Pero eso fue en dos mil veinticuatro.
Tomás: Sí, y los modelos han cambiado. Esas cifras no describen lo que pasa hoy. Lo que sigue vigente es el método: hay que probar varias veces, no una sola.
Ana: Entonces, ¿cuánta libertad se le da a un agente?
Tomás: Esa es una decisión de diseño. Feng y sus colegas la gradúan según el papel que conserva la persona. Puede ser quien da cada orden, quien colabora, quien aconseja, quien aprueba o quien solo observa.
Ana: Llévalo a la gestión del riesgo.
Tomás: Un agente puede preparar un boletín y esperar la firma. Puede vigilar una página y anotar los cambios. Pero una alerta a la población, una orden de evacuación o un giro de recursos requieren la decisión de una persona, por precisa que parezca la recomendación.
Ana: Hay quienes van más lejos y dicen que no deberían existir agentes totalmente autónomos.
Tomás: Es la posición de Mitchell y sus colegas, de Hugging Face: a más control cedido, más riesgo para las personas. Es un argumento ético, publicado como prepublicación, no el resultado de un experimento. Pero vale la pena escucharlo.
Ana: Si alguien quiere usar uno mañana, ¿qué le decimos?
Tomás: Que empiece por lo más simple que resuelva el problema. Que use un agente cuando el camino no se conozca de antemano, cuando el resultado valga lo que cuesta y, sobre todo, cuando los errores se puedan detectar y deshacer. Que le ponga límites de pasos, de tiempo y de gasto. Y que una persona apruebe antes de enviar, borrar, publicar o pagar.
Ana: ¿Qué queda sin resolver?
Tomás: Qué tan confiables son en tareas largas, cuándo conviene de verdad usar varios, y quién responde por lo que hacen. Las guías técnicas explican cómo detener a un agente, pero no quién da la cara.
Ana: Me quedo con esto: la autonomía se concede por evidencia, no por defecto.
Tomás: Esa es la idea. En el artículo están las fuentes, un vocabulario para no perderse y una guía para decidir. Y después puede construir su propio agente en las lecciones que siguen. Gracias por escucharnos.
