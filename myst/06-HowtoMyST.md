---
title: Cómo usar MyST sin enredarse 🧙
short_title: Cómo usar MyST
subtitle: De documentos Markdown y cuadernos a datos estructurados
license: CC-BY-4.0
authors:
  - name: Rowan Cockett
    orcid: 0000-0002-7859-8394
    affiliations:
      - Executable Books
      - Curvenote
date: 2023-01-23
---

:::{note} Autoría y fecha
Traducción al español de [*How to MyST, without being mystified*](https://github.com/jupyter-book/mystmd-quickstart), de Rowan Cockett, con licencia [CC-BY](https://creativecommons.org/licenses/by/4.0/deed.es). El artículo es de **2023** y habla en presente de ese momento: lo que llama `mystjs` hoy se llama [`mystmd`](https://mystmd.org), y el equipo Executable Books trabaja ahora en la organización [Jupyter Book](https://jupyterbook.org). Se actualizaron los enlaces que ya no funcionaban.
:::

**Resumen.** Presentamos un conjunto de herramientas abiertas, impulsadas por la comunidad, para MyST Markdown ([mystmd.org](https://mystmd.org)). Están pensadas para la comunicación científica e incluyen un sistema de escritura para blogs, libros en línea, artículos, informes y revistas.

## Contexto

La comunicación científica actual está diseñada alrededor del papel y del contenido de pago. En la última década, el movimiento de ciencia abierta aceleró el uso de repositorios de prepublicaciones y de datos, que mejoran mucho el acceso. Sin embargo, esos sistemas no están hechos para comunicar los resultados científicos de hoy, que abarcan **mucho más** que un artículo en papel.

> Creemos que la forma de compartir y comunicar el conocimiento científico debe ir más allá de la publicación impresa y de todas las limitaciones del papel.

Las herramientas de comunicación y colaboración que construimos en el Proyecto Jupyter siguen las recomendaciones de FORCE11 (Bourne *et al.*, 2012). En concreto:

1.  repensar la unidad y la forma de la publicación académica;
2.  desarrollar herramientas y tecnologías que apoyen mejor el ciclo de vida académico; y
3.  incluir los datos, el software y los flujos de trabajo como objetos de investigación de primera clase.

Al llevar herramientas profesionales al ciclo de la investigación, podemos mejorar la recolección y la conservación de los metadatos académicos (citas, referencias cruzadas, anotaciones). También abrimos nuevas maneras de comunicar ciencia, con figuras y ecuaciones interactivas y cómputo dentro del documento.

El trabajo se centra en un lenguaje de marcado nuevo, MyST (*Markedly Structured Text*), que se integra con la comunidad de Jupyter y ofrece otro camino para crear y publicar libros de texto, blogs y clases. El equipo recibe apoyo de la [Fundación Sloan](https://sloan.org) ([subvención 9231](https://sloan.org/grant-detail/9231)).

MyST permite generar contenido enriquecido y es un formato potente para la comunicación científica y técnica. Jupyter Book usa MyST y está muy extendido en tutoriales y materiales educativos basados en cuadernos de Jupyter.

> Los componentes de Jupyter Book se descargan 30 000 veces al día, con 750 000 descargas en el último mes. *(Cifras de 2023.)*

Las herramientas que usa hoy [Jupyter Book](https://jupyterbook.org/) se basan en [Sphinx](https://www.sphinx-doc.org/), un sistema abierto de documentación usado en muchos proyectos de software, sobre todo de Python. `mystjs` es una herramienta parecida a Sphinx, pero diseñada para la comunicación científica. Además de sitios web, ayuda a crear PDF científicos, documentos de Microsoft Word y JATS XML, el formato de las revistas científicas.

`mystjs` usa tecnologías web modernas en lugar del sistema de Sphinx. Traen de fábrica la carga anticipada de páginas, archivos más livianos, optimización de imágenes y actualización parcial de la página. Muchas de esas mejoras de funciones, rendimiento y accesibilidad son difíciles, si no imposibles, de lograr dentro de Sphinx.

En 2022, el equipo Executable Books empezó a documentar la especificación del lenguaje, llamada [myst-spec](https://github.com/jupyter-book/myst-spec). Ese trabajo permitió que otras herramientas del mundo científico se construyeran sobre MyST, como [editores de textos científicos](https://curvenote.com/for/writing) y [sistemas de documentación](https://blog.readthedocs.com/jupyter-book-read-the-docs/).

El ecosistema de `mystjs` nació de la colaboración entre [Curvenote](https://curvenote.com), [2i2c](https://2i2c.org/) y el equipo [Executable Books](https://executablebooks.org/). La primera versión la publicó Curvenote como [Curvenote CLI](https://curvenote.com/docs/cli), con licencia MIT, y pasó a Executable Books en octubre de 2022. La meta es ofrecer la misma riqueza que Sphinx da a la documentación de software, con énfasis en tecnologías web (JavaScript), interactividad, accesibilidad, referencias científicas (DOI y otros identificadores persistentes), PDF profesionales y documentos JATS XML para el archivo científico.

## El proyecto MyST

En este artículo presentamos `mystjs`, que ejecuta la sintaxis de MyST Markdown directamente en el navegador. Eso permite usar sus componentes en editores web, [dentro de Jupyter](https://github.com/jupyter-book/jupyterlab-myst) y en JupyterLite. Las bibliotecas funcionan con los documentos y proyectos de MyST que ya existen, y exportan a [LaTeX y PDF](https://mystmd.org/guide/creating-pdf-documents), a [Microsoft Word](https://mystmd.org/guide/creating-word-documents) y a [JATS](https://mystmd.org/guide/creating-jats-xml), además de varias plantillas de sitios web que usan un [visualizador moderno](https://mystmd.org/guide/accessibility-and-performance) basado en React. Hay más de 400 revistas científicas cubiertas por [plantillas](https://github.com/myst-templates), y se pueden [agregar otras](https://mystmd.org/jtex/create-a-latex-template) con un sistema basado en Jinja llamado [jtex](https://mystmd.org/jtex).

Damos un panorama del ecosistema y mostramos cómo usarlo con cuadernos de Jupyter, documentos Markdown y libros de Jupyter Book para crear PDF profesionales, sitios web interactivos, libros, blogs y artículos. Ponemos atención especial en los datos estructurados, en los estándares de publicación (por ejemplo, representar cuadernos en JATS XML), en un [*frontmatter*](https://mystmd.org/guide/frontmatter) completo y en dar vida a las [referencias cruzadas](https://mystmd.org/guide/cross-references) y los [identificadores persistentes](https://mystmd.org/guide/external-references) con vistas previas al pasar el cursor: ORCID, ROR, RRID, [DOI](https://mystmd.org/guide/citations), Wikipedia, código de GitHub y otros. Esos metadatos sirven tanto para libros, blogs y sitios de laboratorio como para revistas que incorporan cuadernos de Jupyter.

## Características de MyST

MyST se centra en la escritura científica. Las citas son de primera clase, tanto al escribir como al leer ([](#fig-citas)).

:::{figure} images/citations.png
:label: fig-citas
:alt: Página de MyST con una ventana emergente que muestra los datos de una cita.
Las citas se muestran en una ventana emergente, en la misma línea.
:::

MyST busca mostrar toda la información posible en su contexto. En la [](#fig-ecuaciones) alguien lee una referencia a una ecuación, **hace clic en ella** y la ve, sin perder el hilo. Head *et al.* (2021) encontraron que estas ideas mejoran la experiencia de lectura y permiten responder preguntas sobre un artículo un **26 % más rápido** que con un PDF tradicional.

:::{figure} images/equations.gif
:label: fig-ecuaciones
:alt: Animación en la que se abre la vista previa de una ecuación citada en el texto.
Las referencias cruzadas en contexto mejoran la lectura.
:::

Una meta de fondo es la reproducibilidad: compartir más de los métodos y los datos de un trabajo para que otras personas puedan verificarlo y continuarlo. Una forma atractiva de lograrlo es conectar el documento con los datos y el cómputo. En la [](#fig-interactivo), los resultados de un cuaderno de Jupyter son parte del artículo publicado.

:::{figure} images/interactive.gif
:label: fig-interactivo
:alt: Animación de un gráfico interactivo dentro de un artículo.
Datos, interactividad y cómputo dentro de un artículo de MyST.
:::

Para lograr todo esto, el contenido de un documento de MyST debe estar bien definido. De eso dependen las vistas previas, las citas enlazadas y la compatibilidad con estándares como JATS (*Journal Article Tag Suite*). La especificación [`myst-spec`](https://mystmd.org/spec) recoge esa información y permite transformarla entre formatos como PDF, Word, JSON y JATS XML ([](#fig-estructura)). Los cambios se acuerdan en comunidad, con [propuestas de mejora (MEP)](https://mep.mystmd.org).

:::{figure} images/structured-data.gif
:label: fig-estructura
:alt: Animación que muestra un mismo documento convertido en varios formatos.
Los datos detrás de MyST son **estructurados**, y por eso se convierten en muchos tipos de documento.
:::

El PDF sigue siendo una de las formas más comunes de comunicar ciencia. MyST lo crea muy bien, con una biblioteca de plantillas llamada `jtex`. El documento de la [](#fig-pdf) se hizo con MyST.

:::{figure} images/pdf-two-column.png
:label: fig-pdf
:alt: Artículo en PDF a dos columnas.
Un PDF generado con MyST.
:::

## Conclusión

Hay muchas oportunidades de mejorar la comunicación de la ciencia abierta: que sea más interactiva, accesible y reproducible, y que produzca y use datos estructurados durante toda la investigación. El ecosistema de `mystjs` tiene esos datos en su centro. Nos encantaría que lo probara: empiece en <https://mystmd.org>.

## Referencias

Bourne, P. E., Clark, T. W., Dale, R., De Waard, A., Herman, I., Hovy, E. H. y Shotton, D. (2012). *Improving The Future of Research Communications and e-Scholarship*. FORCE11. doi:10.4230/DAGMAN.1.1.41

Head, A., Lo, K., Kang, D., Fok, R., Skjonsberg, S., Weld, D. S. y Hearst, M. A. (2021). Augmenting Scientific Papers with Just-in-Time, Position-Sensitive Definitions of Terms and Symbols. *Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems*. doi:10.1145/3411764.3445648

**Siguiente:** [Publicar cuadernos interactivos](07-notebook.ipynb)
