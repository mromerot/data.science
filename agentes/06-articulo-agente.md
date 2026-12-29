---
title: "Caso aplicado: un artículo que se convierte en agente"
short_title: "6. Caso aplicado"
subtitle: "Paper2Agent: usar el método de un artículo conversando con él"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá explicar cómo un artículo científico se convierte en agente, leer con criterio la evidencia que lo respalda y publicar un análisis propio como un servidor con herramientas comprobadas.
:::

Este caso resume, con palabras y gráficas propias, un estudio de Stanford de acceso abierto: *Reimagining research papers as interactive and reliable AI agents* (Miao et al., 2026), publicado en *Nature*. Las cifras son las que informan sus autores.

## El problema

Un artículo describe un método, pero usarlo es otra historia: hay que encontrar el código, instalarlo, entender sus parámetros y adaptarlo. Muchos métodos buenos se quedan sin usar por ese trabajo.

La propuesta es que el artículo venga acompañado de un **agente** que conoce el método y puede **ejecutarlo**. En lugar de leer el manual, usted pregunta: «aplique este análisis a mis datos».

## Cómo funciona

Varios agentes especializados leen el repositorio del artículo y construyen un servidor **MCP**, que después se conecta a un asistente como Claude Code. Pulse cada paso:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "flujo", "titulo": "Del artículo al agente", "pasos": [
 {"t": "Encontrar", "quien": "Código del artículo", "d": "Se ubica el repositorio y se identifican sus tutoriales: ejemplos que ya funcionan y tienen un resultado conocido."},
 {"t": "Instalar", "quien": "Agente de entorno", "d": "Prepara un ambiente con las versiones correctas para que el código corra. Aquí se quedan muchos artículos."},
 {"t": "Extraer", "quien": "Agente de extracción", "d": "Convierte cada tutorial en una función reutilizable: los valores fijos del ejemplo pasan a ser parámetros."},
 {"t": "Probar", "quien": "Agente de pruebas", "d": "Ejecuta cada función y la compara con el resultado de referencia. Si no coincide, diagnostica, corrige y repite. <b>Si sigue fallando, la función se descarta.</b>"},
 {"t": "Publicar", "quien": "Servidor MCP", "d": "Reúne tres cosas: <b>herramientas</b> (funciones), <b>recursos</b> (texto, datos y código) e <b>instrucciones</b> para análisis de varios pasos."},
 {"t": "Conversar", "quien": "Asistente", "d": "La persona pregunta en lenguaje corriente. El asistente elige la herramienta probada, en vez de escribir código nuevo cada vez."}],
 "vuelve": "El paso 4 se repite hasta coincidir con la referencia, dentro de una tolerancia."}
:::

La idea clave es la cuarta. El modelo puede equivocarse al escribir código, así que se le hace escribirlo **una vez**, se comprueba y se congela. Después solo decide **cuándo** usarlo.

## ¿Funciona?

El ejemplo principal es AlphaGenome, un modelo que predice efectos de cambios en el ADN. El sistema creó 22 herramientas en unos 45 minutos, con un costo cercano a 14 dólares, y todas pasaron la prueba. Luego se comparó con dos alternativas:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "barras", "titulo": "Respuestas correctas sobre AlphaGenome (%)", "sub": "Promedio de cinco repeticiones. La línea fina marca el error estándar.",
 "series": ["Paper2Agent", "Claude + código", "Biomni"],
 "grupos": [
  {"t": "Preguntas como las del tutorial (15)", "v": [[98.7, 1.3], [82.7, 3.4], [37.3, 4.0]]},
  {"t": "Preguntas nuevas (15)", "v": [[100, 0], [78.7, 4.4], [56.0, 3.4]]},
  {"t": "Preguntas abiertas (30)", "v": [[82.7, 2.4], [56.7, 2.3], [72.2, 2.2]]}],
 "nota": "«Claude + código» es el mismo asistente con acceso al repositorio, sin las herramientas probadas. Biomni es un agente general de biomedicina. Datos: Miao et al. (2026); gráfica propia."}
:::

Los autores repitieron el proceso a mayor escala:

| Prueba | Resultado |
| --- | --- |
| Artículos de biología computacional convertidos | 74 de 100 |
| Herramientas que pasaron la validación | 593 de 599 |
| Respuestas correctas, 300 preguntas | 91,2 % |
| Claude Code con el repositorio, mismas preguntas | 80,3 % con Sonnet 4; 86,3 % con Sonnet 4.6 |
| Costo por pregunta | 0,20 dólares, frente a 0,38 |
| Tiempo por pregunta | 1,6 minutos, frente a 4,3 |

Dos detalles merecen atención. La ventaja **se reduce** cuando el modelo de comparación es más nuevo: de 11 puntos a 5. Y 26 artículos **no** se pudieron convertir, por código o datos ausentes, ambientes imposibles de instalar o programas que solo servían para un caso.

:::{tip} Una medida de reproducibilidad
Si un agente no logra ejecutar el código de un artículo, probablemente a una persona también le cueste. Los autores proponen usar esa dificultad como señal de qué tan reutilizable es una investigación.
:::

## Dónde sigue mandando la persona

Tres momentos del estudio lo muestran:

- **Resultados que se contradicen.** Al revisar una variante genética ligada al colesterol, el agente señaló como principal el gen *SORT1*, mientras el artículo original destacaba *CELSR2* y *PSRC1*. Los tres tienen evidencia a favor. El agente no «corrigió» al artículo: dejó a la vista una duda que debe resolver un especialista.
- **Elegir el camino.** En un estudio sobre psoriasis, agentes de tres artículos trabajaron juntos y propusieron diez estrategias. **Una persona escogió** cuál seguir. El análisis apoyó un gen candidato, *GPR137*, como hipótesis por investigar, no como tratamiento.
- **Preguntas abiertas.** Es donde más falla: cerca de 17 de cada 100 respuestas fueron incorrectas, aun con herramientas validadas.

También quedan problemas por resolver: mantener los agentes cuando cambian los programas, la seguridad de ejecutar código ajeno, la propiedad intelectual y el crédito a los autores. Y una herramienta validada garantiza que **reproduce el ejemplo**, no que el método sea adecuado para sus datos.

## Hágalo con un análisis suyo

No necesita un artículo en *Nature*. Convertiremos el conteo de emergencias de la [lección anterior](05-agente-con-codigo.md) en un servidor con las mismas tres piezas: herramienta, recurso e instrucciones.

:::{literalinclude} codigo/servidor_mcp.py
:language: python
:::

{download}`Descargar el código <mi-agente.zip>` · Es el mismo ZIP de la lección anterior.

### Pruébelo antes de conectarlo

Este es el paso 4 del estudio. Las referencias, 1 y 8 reportes, se contaron aparte en la tabla original:

:::{literalinclude} codigo/test_servidor.py
:language: python
:::

```bash
pip install "mcp[cli]" pandas pytest        # Python 3.11 o superior
python -m pytest -q
```

Ejecútelo dentro de la carpeta `mi-agente`. Si alguna prueba falla, la herramienta no se publica.

### Conéctelo

Con [Claude Code](https://code.claude.com/docs/en/mcp), indique la ruta completa del Python donde instaló los paquetes y la del servidor:

```bash
claude mcp add emergencias -- /ruta/a/python /ruta/a/servidor_mcp.py
claude mcp list
```

Luego pregunte: «Compare los reportes de Mocoa, Putumayo, en 2023 y 2024». Por ser MCP un estándar abierto, el mismo servidor sirve para otros asistentes que lo admitan; cada uno explica cómo agregarlo.

### ¿Y con un artículo real?

El código de Paper2Agent es público: <https://github.com/jmiao24/Paper2Agent>. Antes de usarlo, tenga en cuenta que ejecuta programas de terceros en su equipo: hágalo en un [contenedor](../docker/01-introduccion-docker.md) o en una máquina sin datos delicados, revise la licencia del artículo y vigile el gasto.

## Práctica

1. Elija un artículo de su campo con código público. ¿Encuentra un ejemplo con un resultado conocido? Sin eso no hay cómo validar una herramienta.
2. ¿Qué agregaría al recurso `emergencias://metodologia` para que un agente no concluya que un municipio sin reportes es seguro?
3. Cambie en la prueba el 8 por un 9 y ejecútela. ¿Por qué conviene ver fallar una prueba?

:::{dropdown} Respuestas
1. Busque una carpeta de ejemplos o un cuaderno con las salidas guardadas, y compruebe que al ejecutarlo obtiene los mismos números.
2. Que la ausencia de reportes puede deberse a falta de reporte, y que compare con otras fuentes, como el IDEAM o la prensa local. El servidor ya lo advierte en la nota de cada respuesta.
3. Porque confirma que la prueba de verdad compara algo. Una prueba que nunca falla no protege de nada.
:::

## Fuentes

- Miao, J., Davis, J. R., Zhang, Y., Pritchard, J. K., & Zou, J. (2026). Reimagining research papers as interactive and reliable AI agents. *Nature, 658*(8138), 1272–1280. <https://www.nature.com/articles/s41586-026-11044-y>
- Model Context Protocol. (2026). *Python SDK*. <https://github.com/modelcontextprotocol/python-sdk>
