---
title: "Para qué sirven los agentes"
short_title: "2. Usos"
subtitle: "Ciencia, trabajos repetitivos y vida diaria: qué delegar y qué no"
authors:
  - name: Mauricio Romero T.
date: 2026-12-28
---

:::{important} Objetivos
Al terminar esta página podrá reconocer usos en los que un agente ayuda, estimar por qué las tareas largas fallan más y escribir un encargo que se pueda comprobar.
:::

Un agente rinde cuando la tarea tiene **varios pasos**, exige **ir y volver entre fuentes** y deja un resultado que alguien **puede comprobar**.

## En ciencias

En investigación, los agentes se usan para conectar herramientas que antes obligaban a cambiar de programa muchas veces:

- **Química.** *Coscientist*, un sistema basado en GPT-4, buscó en documentación, escribió código y controló equipos de laboratorio para planear y ejecutar experimentos. Entre sus tareas estuvo optimizar reacciones catalizadas por paladio (Boiko et al., 2023).
- **Biología.** En el *Virtual Lab*, un agente «investigador principal» coordinó a otros especializados, con una persona que daba orientación. Montaron un proceso de cómputo que diseñó 92 nanocuerpos contra variantes del SARS-CoV-2, y esos diseños se probaron en un laboratorio real (Swanson et al., 2025).
- **Reutilizar métodos.** *Paper2Agent* convierte un artículo y su código en herramientas que se usan conversando (Miao et al., 2026). Es el [caso aplicado](06-articulo-agente.md) de esta sección.

En los tres hay un patrón: el agente propone y ejecuta, y la prueba viene **de afuera**, sea un experimento, un resultado ya publicado o una persona experta.

Para un equipo que trabaja con datos, clima o gestión del riesgo, estas son ideas a su alcance:

| Etapa | Encargo posible | Cómo se comprueba |
| --- | --- | --- |
| Literatura | Buscar artículos con criterios escritos y llenar una tabla con método, lugar y datos | Abrir cada fuente y verificar una muestra de filas |
| Datos | Revisar una base: faltantes, duplicados, fechas imposibles | Repetir los conteos con código |
| Análisis | Probar varios modelos contra la misma línea base | Datos de prueba que el agente nunca vio |
| Código | Volver a ejecutar un análisis antiguo y anotar qué falla | Comparar con las cifras publicadas |
| Escritura | Revisar que las cifras del texto coincidan con las tablas | Lista de diferencias, no texto corregido |

:::{warning} Las referencias se verifican una por una
Un modelo puede inventar un artículo con autores y DOI verosímiles. Pida siempre el enlace, ábralo y confirme que dice lo que el agente afirma.
:::

## En trabajos repetitivos

Los asistentes de los tres proveedores ya permiten **programar** un encargo para que se repita (cómo hacerlo, en la [lección 4](04-agente-sin-codigo.md)). Funciona bien con:

- un resumen matinal de correos, calendario o noticias de un tema;
- un informe semanal a partir de las mismas hojas de cálculo;
- la vigilancia de una página: convocatorias, normas, precios;
- la clasificación de solicitudes o documentos en categorías definidas.

Si los pasos no cambian nunca, un programa corriente es mejor: hace siempre lo mismo y no cobra por cada uso. Un buen truco es pedirle al agente que **escriba ese programa**, revisarlo y dejar el agente fuera de la rutina.

### Por qué las tareas largas fallan más

Los errores se acumulan. Si cada paso sale bien 95 de cada 100 veces, una tarea de veinte pasos rara vez termina perfecta. Mueva los controles:

:::{anywidget} interactivos/agentes.mjs
{"tipo": "errores", "titulo": "De 100 tareas, ¿cuántas terminan sin errores?", "nota": "Cálculo simplificado: supone que cada paso falla por separado y con la misma probabilidad. En la práctica los errores se relacionan entre sí."}
:::

De ahí salen tres reglas: encargos **cortos**, **comprobaciones** en el camino y un punto en el que una persona mira antes de seguir.

## En lo individual

| Uso | Por qué ayuda | Cuidado |
| --- | --- | --- |
| Aprender un tema | Arma un plan, pone ejercicios y los corrige | Pida pistas antes que respuestas: si él resuelve, usted no aprende |
| Trámites y viajes | Compara opciones en varias páginas | Revise y pague usted |
| Archivos personales | Ordena, renombra y busca | Trabaje sobre una copia |
| Escritura | Reúne material y propone una estructura | Las ideas y la versión final son suyas |
| Salud, dinero, asuntos legales | Ayuda a preparar preguntas | No reemplaza al profesional |

No le entregue contraseñas ni datos de otras personas. Conecte solo la cuenta o la carpeta que la tarea necesita, y desconéctela al terminar.

## Escribir un buen encargo

Un encargo útil dice qué quiere, con qué, hasta dónde y cómo se comprueba:

```text
Objetivo:   Tabla con las emergencias reportadas en Putumayo en 2024, por municipio.
Fuentes:    Solo el archivo emergencias.csv de esta carpeta.
Límites:    No modifique el archivo. No use cifras de memoria.
Entrega:    Una tabla y tres frases. Diga qué no pudo resolver.
Comprobar:  La suma de los municipios debe ser igual al total del departamento.
```

La última línea es la que más se olvida y la que más ayuda: le da al agente, y a usted, una forma de saber si terminó bien.

## Práctica

1. En la gráfica, deje 20 pasos. ¿Qué acierto por paso necesita para que 90 de 100 tareas terminen bien?
2. Reescriba como encargo, con las cinco líneas, esta petición: «hágame un resumen de las lluvias».

:::{dropdown} Respuestas
1. Alrededor del **99,5 %**: $0{,}995^{20} \approx 0{,}90$. Con 99 % se llega a 82 de 100. Con 95 % y la comprobación activada se pasa de 36 a cerca de 86: comprobar ayuda más que subir unos puntos el acierto.
2. Por ejemplo. *Objetivo:* un párrafo sobre la lluvia de noviembre de 2025 en Mocoa frente al promedio histórico. *Fuentes:* la serie del IDEAM que adjunto. *Límites:* sin atribuir causas. *Entrega:* un párrafo y una tabla de dos filas. *Comprobar:* el promedio debe usar los mismos años que dice la tabla.
:::

## Fuentes

- Boiko, D. A., MacKnight, R., Kline, B., & Gomes, G. (2023). Autonomous chemical research with large language models. *Nature, 624*, 570–578. <https://www.nature.com/articles/s41586-023-06792-0>
- Miao, J., Davis, J. R., Zhang, Y., Pritchard, J. K., & Zou, J. (2026). Reimagining research papers as interactive and reliable AI agents. *Nature, 658*(8138), 1272–1280. <https://www.nature.com/articles/s41586-026-11044-y>
- Swanson, K., Wu, W., Bulaong, N. L., Pak, J. E., & Zou, J. (2025). The Virtual Lab of AI agents designs new SARS-CoV-2 nanobodies. *Nature, 646*, 716–723. <https://www.nature.com/articles/s41586-025-09442-9>
