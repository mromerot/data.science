# Guion del pódcast de presentación del libro «Herramientas de ciencia de datos» (portada).
# Cifras contrastadas con sus fuentes el 2026-12-28; las fuentes están en la portada (README.md), bajo el reproductor.
# No decir conteos del libro que puedan cambiar (secciones, cuadernos, ilustraciones, municipios de un ejemplo).
# Regrabar: python3 ../../mromerot.github.io/scripts/podcast.py audio podcast-libro.md   (y copiar el título con ffmpeg)

Ana: Hola, y bienvenidos. Hoy vamos a hablar de un libro que se lee, pero que sobre todo se ejecuta. Se llama Herramientas de ciencia de datos, lo publica Mauricio Romero en internet, y se puede leer completo sin pagar. Yo soy Ana.
Tomás: Y yo soy Tomás. Una aclaración antes de empezar: Ana y yo somos voces sintéticas, y este guion se preparó con ayuda de inteligencia artificial. Lo decimos de entrada porque tiene mucho que ver con la pregunta de hoy.
Ana: ¿Y cuál es la pregunta?
Tomás: Si una inteligencia artificial ya escribe código, limpia tablas y dibuja gráficos, ¿para qué aprender ciencia de datos?
Ana: Buena pregunta. Pero vamos por partes. ¿De qué trata el libro?
Tomás: Del recorrido completo de un dato. De dónde sale, cómo se limpia, cómo se analiza, cómo se convierte en un mapa o en un modelo, y cómo se publica para que otra persona lo pueda usar y revisar. Hay secciones que enseñan a usar el taller, como Google Colab, Visual Studio Code, Antigravity y Docker. Otras enseñan el oficio: Python, fundamentos de programación y aprendizaje automático, hasta los agentes de inteligencia artificial y la ética.
Ana: Y otras enseñan a mostrar el resultado, ¿verdad?
Tomás: Exacto. Streamlit, para convertir un análisis en una aplicación web. MyST, para escribir documentos reproducibles; con eso está hecho el propio libro. Hugging Face, para usar modelos abiertos. Y Google Earth Engine y QGIS, para trabajar con imágenes de satélite y mapas.
Ana: Algo que me gusta es que no usa los ejemplos de siempre.
Tomás: No. Muchos cuadernos trabajan con datos abiertos de Colombia, sobre todo con los reportes de emergencias de la Unidad Nacional para la Gestión del Riesgo de Desastres. Inundaciones, deslizamientos, incendios forestales. Uno aprende a programar con preguntas que importan: qué municipios se parecen, cuántas emergencias se pueden esperar el próximo mes, qué tan confiable es ese pronóstico.
Ana: ¿Y a quién se dirige?
Tomás: A varios públicos. A estudiantes que empiezan, porque la sección de Python arranca en los fundamentos. A profesionales e investigadores que ya manejan datos en una hoja de cálculo y quieren un trabajo que se pueda repetir y comprobar. Y a quienes trabajan en clima, territorio y gestión del riesgo, porque de ahí vienen los casos. También le sirve a quien ya programa y quiere entrar en modelos y agentes.
Ana: ¿Hay que instalar muchas cosas?
Tomás: Para empezar, no. Los cuadernos de Python, de fundamentos y de aprendizaje automático se abren en Google Colab, en el navegador. Y hay ilustraciones interactivas que se manipulan en la misma página.
Ana: Hablemos de por qué importa. Trajiste cifras.
Tomás: Traje unas pocas, y todas tienen su fuente debajo de este reproductor. La primera es sobre el oficio. La Oficina de Estadísticas Laborales de Estados Unidos proyecta que el empleo de científicos de datos crecerá treinta y cinco por ciento entre dos mil veinticinco y dos mil treinta y cinco. Para el conjunto de las ocupaciones, la proyección es de tres por ciento.
Ana: Es una diferencia enorme. Aunque es Estados Unidos, y es una proyección.
Tomás: Así es, y conviene decirlo: no es una promesa, ni es Colombia. La segunda cifra es mundial. El Foro Económico Mundial, en su informe de dos mil veinticinco, estima que para dos mil treinta se crearán ciento setenta millones de empleos y desaparecerán noventa y dos millones. Entre los que más rápido crecen están los especialistas en grandes volúmenes de datos y en inteligencia artificial.
Ana: ¿Y la inteligencia artificial, cuánto ha avanzado?
Tomás: Muchísimo. Según el Índice de Inteligencia Artificial de la Universidad de Stanford, edición dos mil veintiséis, ochenta y ocho por ciento de las organizaciones encuestadas ya la usa. Y la inteligencia artificial generativa llegó a cincuenta y tres por ciento de adopción en tres años, más rápido que el computador personal y que internet.
Ana: Entonces no exagera quien siente que su trabajo está amenazado.
Tomás: No exagera, y sería deshonesto decirle que no pasa nada. El mismo índice reporta que el empleo de los desarrolladores de software de veintidós a veinticinco años cayó cerca de veinte por ciento desde dos mil veinticuatro. Es decir, el golpe se está sintiendo primero en los más jóvenes, en la puerta de entrada.
Ana: ¿Y en América Latina?
Tomás: La Organización Internacional del Trabajo y el Banco Mundial calcularon que entre veintiséis y treinta y ocho por ciento de los empleos de la región están expuestos a la inteligencia artificial generativa. Pero expuesto no quiere decir eliminado. Los que podrían automatizarse por completo están entre dos y cinco por ciento. Es más probable que el trabajo cambie a que desaparezca.
Ana: Ahí está el corazón de la discusión. Si la máquina hace las tareas, ¿qué queda para la persona?
Tomás: Queda decidir. Mira qué curioso. Según Stanford, uno de los mejores modelos ganó una medalla de oro en la olimpiada internacional de matemáticas. Y, sin embargo, el mejor modelo en leer relojes de aguja acierta apenas la mitad de las veces.
Ana: ¿Gana la olimpiada y no sabe qué hora es?
Tomás: Algo así. Es muy capaz en unas cosas y frágil en otras, y no siempre avisa en cuál de las dos está. Los agentes que manejan un computador todavía fallan más o menos uno de cada tres intentos en las pruebas. Y los incidentes documentados con inteligencia artificial pasaron de doscientos treinta y tres en dos mil veinticuatro a trescientos sesenta y dos en el año siguiente.
Ana: ¿Y quienes la usan todos los días confían en ella?
Tomás: Con reservas. En la encuesta de Stack Overflow de dos mil veinticinco, cuarenta y seis por ciento de los desarrolladores desconfía de la exactitud de estas herramientas, y treinta y tres por ciento confía. La queja más común, con sesenta y seis por ciento, es recibir soluciones casi correctas, pero no del todo.
Ana: Casi correctas. Eso es peor que un error evidente.
Tomás: Mucho peor, porque un error evidente se corrige, y uno casi correcto se publica. El libro trae un ejemplo muy bueno en el cuaderno de ética. Es una simulación con municipios ficticios y un programa de capacitación que sí funciona: reduce las emergencias. Pero si uno compara, sin más, los municipios que lo recibieron con los que no, los números dicen lo contrario: que el programa las aumenta.
Ana: ¿Cómo puede ser?
Tomás: Porque el programa se llevó a los lugares con más amenaza. El cálculo está bien hecho; la pregunta está mal hecha. Una herramienta automática puede entregar esa comparación en segundos, con un gráfico impecable. Y alguien podría cancelar un programa que protege a la gente.
Ana: Y para notarlo hay que conocer el territorio y saber cómo se decidió.
Tomás: Exactamente. Otro caso, este con datos reales: en los reportes de emergencias hay municipios que no tienen un solo registro en varios años. Para un modelo son los lugares más seguros del país. Una persona se pregunta: ¿de verdad no pasó nada, o nadie lo reportó?
Ana: Esa duda no sale sola de la tabla.
Tomás: No. Por eso decimos que las cosas no se hacen solas. Alguien elige el problema. Alguien decide qué dato sirve y cuál no. Alguien define qué error es más grave: no avisar de una emergencia, o dar una falsa alarma. Y alguien responde por la decisión. Un modelo no le puede dar la cara a una comunidad.
Ana: ¿Eso es solo una opinión, o ya está en las normas?
Tomás: Ya hay normas. La ley de inteligencia artificial de la Unión Europea exige que los sistemas de alto riesgo se diseñen para que una persona los pueda supervisar mientras se usan. Esa obligación todavía no se aplica: empezará a regir por etapas, desde diciembre de dos mil veintisiete. Pero la dirección es clara.
Ana: Ahora, un humano al mando que no entiende lo que aprueba tampoco sirve de mucho.
Tomás: Ese es el punto más importante de hoy. Estar al mando no es oprimir el botón de aceptar. Es poder leer el código, repetir el cálculo, comparar con una línea base, y decir: esto no me cuadra. Para eso hay que saber. Por eso, cuanto más capaz es la herramienta, más vale el criterio de quien la dirige.
Ana: O sea que el libro no compite con la inteligencia artificial.
Tomás: Al contrario, enseña a usarla. Hay secciones sobre asistentes en Colab, sobre agentes y sobre cómo conectar un modelo de lenguaje a un programa propio. Pero siempre con la misma regla: el agente propone, y usted verifica.
Ana: Para cerrar, ¿por dónde empezar?
Tomás: Si nunca ha programado, por Google Colab y luego Python. Si ya programa, por fundamentos o por aprendizaje automático. Y si quiere mostrar un trabajo que ya tiene, por Streamlit o por MyST. No hay que leerlo en orden: elija una pregunta suya y busque la herramienta.
Ana: Me quedo con una idea. La inteligencia artificial puede hacer muchas tareas, pero no puede hacerse responsable de ellas. Eso sigue siendo nuestro.
Tomás: Y para asumirlo hay que entender. Abra un cuaderno, ejecute la primera celda, cambie un número y mire qué pasa. Así se empieza.
Ana: El libro está en esta misma página. Gracias por escucharnos, y que lo disfruten.
