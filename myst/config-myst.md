---
title: Configurar MyST
date: 2025-01-11
authors:
  - name: Mauricio Romero T.
    github: mauriciort
exports:
  - format: pdf
---

:::{important} Objetivos
Al terminar esta página podrá instalar MyST, crear un proyecto, entender su archivo `myst.yml`, verlo en el navegador y publicarlo en GitHub Pages.
:::

La documentación oficial está en <https://mystmd.org> y es muy completa, en inglés. La traducción del navegador ayuda bastante.

## Instalar MyST

MyST es un programa de línea de comandos. Se instala con `pip` o con `npm`, y basta con uno de los dos:

```bash
pip install mystmd          # si trabaja con Python
npm install -g mystmd       # si trabaja con Node.js
myst -v                     # comprueba la instalación
```

El [tutorial de instalación](https://mystmd.org/guide/quickstart) lo explica paso a paso. Para escribir recomiendo VS Code o JupyterLab.

## Probar con un ejemplo

```bash
git clone https://github.com/jupyter-book/mystmd-quickstart.git
cd mystmd-quickstart
myst
```

La primera vez, `myst` crea el archivo `myst.yml` y pregunta si quiere iniciar el servidor: *Would you like to run myst start now? (Y/n)*. Responda `Y` y abra en el navegador la dirección que aparece, normalmente <http://localhost:3000>.

## El archivo `myst.yml`

Está en la raíz del proyecto y tiene dos partes: `project`, con lo que **es** el libro, y `site`, con cómo **se ve** la página web.

```yaml
version: 1
project:
  title: Mi libro
  authors:
    - name: Su nombre
  license: CC-BY-4.0
  toc:                          # tabla de contenido: qué archivos y en qué orden
    - file: README.md
    - title: Primera parte
      children:
        - file: introduccion.md
        - file: analisis.ipynb
site:
  template: book-theme          # o article-theme
  options:
    logo: images/logo.svg
```

| Sección | Para qué sirve | Documentación |
| --- | --- | --- |
| `project.toc` | Orden y jerarquía de las páginas. Un archivo que no esté aquí no aparece en el menú | [Tabla de contenido](https://mystmd.org/guide/table-of-contents) |
| `project.title`, `authors`, `license` | Metadatos que heredan todas las páginas | [Frontmatter](https://mystmd.org/guide/frontmatter) |
| `project.exclude` | Archivos que no se deben procesar | [Configuración](https://mystmd.org/guide/configuration) |
| `site.template`, `site.options` | Plantilla, logo e íconos | [Plantillas web](https://mystmd.org/guide/website-templates) |

El [`myst.yml` de este libro](https://github.com/mromerot/data.science/blob/main/myst.yml) es un ejemplo completo y comentado.

:::{tip} Errores que cuestan tiempo
En YAML la sangría se hace con **espacios**, nunca con tabulaciones. Si un título lleva dos puntos, póngalo entre comillas: `title: "Práctica: un mapa"`.
:::

## Ver y construir

| Quiero… | Comando |
| --- | --- |
| Ver el libro mientras escribo (se actualiza solo) | `myst start` |
| Generar la página web en `_build/html` | `myst build --html` |
| Generar los documentos descritos en `exports` (PDF, Word) | `myst build --all` |
| Borrar lo generado, si algo quedó viejo | `myst clean` |

Lea siempre los avisos de la terminal: ahí aparecen los enlaces rotos y las referencias que no existen.

## Publicar en GitHub Pages

```bash
myst init --gh-pages
```

El comando crea el archivo de **GitHub Actions** que construye y publica el libro cada vez que usted sube cambios. Luego, en GitHub, entre a *Settings → Pages* y elija *GitHub Actions* como fuente. La [guía oficial](https://mystmd.org/guide/deployment-github-pages) muestra cada pantalla.

## ¿Instalar `jupyterlab-myst`?

Es una extensión que muestra MyST **dentro** de JupyterLab, parecido a como se verá en la web. Permite:

- ver avisos, figuras numeradas y referencias cruzadas en las celdas de texto;
- usar `{eval}` para mostrar el valor de una variable en una frase;
- incluir controles interactivos (`ipywidgets`);
- marcar listas de tareas sin editar el texto.

```bash
pip install jupyterlab_myst
```

Vale la pena si escribe en JupyterLab. Colab y VS Code no la usan.

![Demostración de jupyterlab-myst](https://raw.githubusercontent.com/jupyter-book/jupyterlab-myst/main/images/walkthrough.gif)

**Siguiente:** [Editar archivos Markdown](editar-markdown.md)
