# Herramientas de ciencia de datos

Este proyecto es un libro reproducible que compila recursos y tutoriales relacionados con la ciencia de datos.

Está hecho con [MyST Markdown](https://mystmd.org/) empleando herramientas basadas en Python, Markdown, Google Colab, Jupyter Notebook, VS Code, Antigravity, Docker, Streamlit, Hugging Face, GitHub, bases de datos, MyST, Quarto y QGIS.

Tiene el propósito de documentar y compartir recursos, ejercicios y pruebas con estas herramientas aplicadas a analizar y visualizar datos, potenciadas con el uso de asistentes de IA. Para aprender R, vea el [Curso de R](https://mromerot.github.io/curso-de-r/), que se publica aparte.

Si tienes alguna duda, sugerencia o quieres contribuir, no dudes en contactarme o abrir un issue en el repositorio.

## Escuche de qué trata

:::{anywidget} interactivos/podcast.mjs
{"archivo": "podcast-libro", "titulo": "¿Para qué aprender ciencia de datos si ya existe la IA?", "nota": "Pódcast de presentación del libro. Voces sintéticas (Gemini); guion preparado con ayuda de IA."}
:::

Descargar: {download}`el audio (MP3) <audio/podcast-libro.mp3>` · {download}`el guion (texto) <audio/podcast-libro-guion.md>`

:::{dropdown} Fuentes de las cifras del pódcast
- **Empleo de científicos de datos (35 % frente a 3 %, 2025–2035, Estados Unidos):** U.S. Bureau of Labor Statistics. (2026). *Occupational Outlook Handbook: Data Scientists*. <https://www.bls.gov/ooh/math/data-scientists.htm>
- **170 millones de empleos nuevos y 92 millones desplazados a 2030:** World Economic Forum. (2025). *The Future of Jobs Report 2025*. <https://www.weforum.org/publications/the-future-of-jobs-report-2025/>
- **Adopción (88 % y 53 %), empleo de desarrolladores jóvenes, relojes, agentes e incidentes (233 y 362):** Stanford HAI. (2026). *The 2026 AI Index Report*. <https://hai.stanford.edu/ai-index/2026-ai-index-report>
- **Empleos expuestos en América Latina y el Caribe (26 % a 38 %; automatización total, 2 % a 5 %):** OIT y Banco Mundial. (2024). *La IA generativa y los empleos en América Latina y el Caribe: ¿La brecha digital es un amortiguador o un cuello de botella?* <https://www.ilo.org/es/node/664436>
- **Confianza de los desarrolladores (46 %, 33 % y 66 %):** Stack Overflow. (2025). *2025 Developer Survey: AI*. <https://survey.stackoverflow.co/2025/ai>
- **Supervisión humana:** Unión Europea. (2024). *Reglamento de Inteligencia Artificial*, artículo 14. <https://artificialintelligenceact.eu/article/14/>
- **Ejemplos del libro:** cuaderno [Ética de la IA](aprendizaje/10-etica-ia.ipynb).

Cifras consultadas el 28 de diciembre de 2026.
:::

## Secciones

::::{grid} 1 2 2 3

:::{card} 📊 Google Colab
:link: google-colab/01-Introduccion-Colab.ipynb
:footer: 7 capítulos

Cuadernos Jupyter en la nube, asistentes de IA, Colab desde VS Code y Kaggle Notebooks.
:::

:::{card} 🧑‍💻 VS Code
:link: vscode/01-vscode.md
:footer: 8 capítulos

Editor, extensiones, Python y Jupyter, depuración, Git y escritura.
:::

:::{card} 🚀 Antigravity
:link: antigravity/01-antigravity.md
:footer: 5 capítulos y 1 práctica

Agentes de IA para analizar datos: planes, artefactos, reglas, MCP, CLI y SDK.
:::

:::{card} 🐳 Docker
:link: docker/01-introduccion-docker.md
:footer: 3 capítulos

Contenedores reproducibles: qué es Docker, comparación con máquinas virtuales y uso en ciencia de datos.
:::

:::{card} 🐍 Python
:link: python/00-python.md
:footer: Cursos recomendados y 15 cuadernos

De los fundamentos a pandas y estadística, y de ahí a datos geoespaciales, xarray, Dask y extremos climáticos, hasta cerrar con un proyecto reproducible.
:::

:::{card} 🧩 Fundamentos de programación y datos
:link: fundamentos/00-programacion-y-datos.md
:footer: 10 cuadernos

Línea de comandos, estructuras de datos, POO y SQL; recopilación, limpieza, ETL, almacenamiento e ingeniería de características, con ilustraciones interactivas.
:::

:::{card} 🤖 Aprendizaje automático e IA
:link: aprendizaje/00-aprendizaje-automatico-e-ia.md
:footer: 12 cuadernos

De la regresión a los agentes: evaluación rigurosa, clasificación, árboles y boosting, agrupamiento, redes y grafos, series de tiempo, redes neuronales y visión, recomendación, RAG y ética, y de ahí a la API de Claude y a poner un modelo en producción, con datos de emergencias de Colombia.
:::

:::{card} 🤖 Agentes
:link: agentes/01-que-es-un-agente.md
:footer: 6 lecciones

Qué es un agente, para qué sirve en ciencias, trabajos repetitivos y uso individual, y qué riesgos trae en ciberseguridad. Cómo construirlo con Claude, ChatGPT y Gemini, con y sin código, y un caso aplicado: un artículo de Nature convertido en agente.
:::

:::{card} 🎈 Streamlit
:link: streamlit/01-introduccion-streamlit.md
:footer: 7 lecciones

Convertir un análisis en una aplicación web solo con Python: cifras, mapas, filtros, estado y caché, un tablero completo de emergencias de Colombia y cómo probarlo y publicarlo, con apps que corren en la misma página.
:::

:::{card} 📝 MyST Markdown
:link: myst/config-myst.md
:footer: 9 capítulos

Configurar, escribir y publicar libros y cuadernos reproducibles.
:::

:::{card} 🤗 Hugging Face
:link: hugging-face/01-hugging-face.md
:footer: 4 capítulos

Modelos, datasets y Spaces de IA abiertos, con un caso aplicado.
:::

:::{card} 🛰️ Google Earth Engine
:link: gee/gee.md
:footer: 20 videos y 1 práctica

Gestión y análisis de datos espaciales en la nube con GEE y geemap, y una práctica en Colombia: medir la cicatriz de un incendio.
:::

:::{card} 🗺️ QGIS
:link: qgis/qgis.md
:footer: 2 capítulos

Instalación, sistemas de referencia de Colombia y una práctica completa: de una tabla a un mapa publicable, con clics y con PyQGIS.
:::

::::

**Mauricio Romero**

<https://mromerot.github.io/>
