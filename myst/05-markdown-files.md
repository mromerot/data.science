---
title: Previsualizar archivos Markdown
short_title: Previsualizar Markdown
subtitle: Ver el resultado mientras escribe, en JupyterLab
license: CC-BY-4.0
subject: Tutorial
venue:
  title: MyST Markdown
open_access: true
authors:
  - name: Rowan Cockett
    orcid: 0000-0002-7859-8394
date: 2023-07-05
---

Con la extensión de MyST para JupyterLab también puede abrir un archivo Markdown (`.md`) y ver el resultado mientras escribe. Haga clic derecho en el archivo y elija *Open With → Markdown Preview*. La vista se actualiza sola. 🎉

:::{important} Si no aparece el encabezado
JupyterLab quita el *frontmatter* antes de mostrar el archivo ([#14772](https://github.com/jupyterlab/jupyterlab/issues/14772)). Para verlo:

🛠 Abra *Settings*, busque `Frontmatter` y actívelo.
:::

En un archivo `.md` funcionan los mismos roles y directivas que en un cuaderno, con sus vistas previas. Cualquier documento, también un cuaderno, se puede exportar a PDF.

## ¿Archivo `.md` o cuaderno?

| | Archivo `.md` | Cuaderno `.ipynb` |
| --- | --- | --- |
| Sirve para | Texto, tablas, figuras ya hechas | Texto con código y sus resultados |
| Cambios en Git | Se leen línea por línea | Difíciles de leer: guarda también las salidas |
| Editor | Cualquiera | Jupyter, Colab, VS Code |
| Abrir en Colab | No | Sí |

Si la página no ejecuta código, prefiera `.md`.

:::{card} 📜 Trabajar con documentos de MyST
:link: https://mystmd.org/guide/quickstart-myst-documents

Tutorial oficial, en inglés, para exportar a Microsoft Word 📄 y a varias plantillas científicas en PDF.
:::

:::{note} Autoría
Traducción y adaptación al español de [*Previewing Markdown Files*](https://github.com/jupyter-book/jupyterlab-myst-quickstart), de Rowan Cockett, publicado con licencia [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/deed.es). La tabla comparativa es propia.
:::

**Siguiente:** [Cómo usar MyST sin enredarse](06-HowtoMyST.md)
