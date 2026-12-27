---
title: Python para clima, datos geoespaciales y riesgo
short_title: Cursos recomendados y ruta
subtitle: Cursos abiertos hechos con MyST, ordenados de mejor a peor, y la ruta de cuadernos de esta sección
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Para quién es esta sección
Para quien ya sabe lo básico de Python y quiere pasar a datos climáticos, geoespaciales y de gestión del riesgo: xarray, NetCDF, ráster, Dask y datos en la nube. La sección tiene dos partes:

- **Cursos recomendados:** una selección de cursos abiertos, publicados con MyST y verificados en diciembre de 2026.
- **Cuadernos propios:** quince cuadernos que se abren en Google Colab y van de lo básico a lo avanzado, con datos de Colombia.
:::

## Cómo se eligieron los cursos

Esta página responde a una pregunta concreta: ¿qué curso de Python conviene a un perfil que trabaja con pandas, geopandas, Jupyter, Quarto y MyST, y que hace cuadernos reproducibles de riesgo climático? Los criterios fueron:

1. **Publicado con MyST** (mystmd o Jupyter Book 2), no con Sphinx ni Jupyter Book 1.
2. **En español**; si no hay uno de buena calidad, en inglés.
3. **Nivel intermedio-avanzado.**
4. **Temas de clima, datos geoespaciales o gestión del riesgo** (xarray, NetCDF, ráster, Dask, datos en la nube).
5. **Abierto, gratuito y mantenido**, con cambios en 2025–2026.

**Cómo se verificó.** El generador de cada sitio se comprobó en su código fuente (la etiqueta `<meta name="generator" content="mystmd">`) y en el archivo `myst.yml` de su repositorio. La fecha de mantenimiento es la del último commit hecho por una persona, sin contar los bots. Los datos son del 12 de diciembre de 2026.

## Los cursos, de mejor a peor

### 1. Ciencia de Datos Hidrometeorológicos con Python (Project Pythia)

| | |
| --- | --- |
| **Enlace** | <https://projectpythia.org/AtmosCol-2023/> · [repositorio](https://github.com/ProjectPythia/AtmosCol-2023) |
| **Idioma y nivel** | Español · básico a intermedio-avanzado |
| **Autores** | Alfonso Ladino, Nicole Rivera-Parra, Leonardo Ruales-Hernández y Max Grover, a partir del taller AtmosCol 2023 |
| **Despliegue** | GitHub Pages bajo projectpythia.org, con los flujos compartidos de Pythia (`cookbook-actions`). Una compilación nocturna ejecuta los cuadernos; también se puede abrir en el Binder de Pythia. |
| **Licencia y mantenimiento** | Apache-2.0 · último commit humano: 21 sep. 2026 |

**Por qué es el primero.** Es el único curso que cumple los cinco criterios a la vez. Además usa **datos de Colombia**: estaciones del IDEAM, radares meteorológicos, GFS y ERA5, y trata ENSO y cambio climático con CMIP.

**Módulos para priorizar** (si ya domina lo básico, sáltese del 1.0 al 1.3):

| Módulo | Por qué |
| --- | --- |
| 1.4 Xarray · 1.6 NetCDF y GRIB | La base de todo el trabajo con datos climáticos |
| 1.7 ARCO · 1.8 Zarr | Datos listos para el análisis en la nube, sin descargar archivos |
| 2.1 Estaciones (IDEAM) · 2.3 GFS | Acceso a datos nacionales y de pronóstico |
| 3.1 ENSO · 3.3 ERA5 | Aplicaciones directas al riesgo climático en Colombia |
| 2.2 Radares · 3.4 QVP · 3.5 QPE | Opcionales: estimación de lluvia con radar |

**¿Sirve como plantilla?** Sí. Es un *cookbook* de Pythia: `myst.yml` con índice por bloques, cuadernos en `notebooks/`, `environment.yml`, `CITATION.cff` y DOI en Zenodo. Para un proyecto propio conviene partir de la plantilla oficial [`ProjectPythia/cookbook-template`](https://github.com/ProjectPythia/cookbook-template), y reemplazar los flujos de `cookbook-actions` por un flujo propio de GitHub Pages si el proyecto no va a estar en Pythia.

### 2. Pythia Foundations

| | |
| --- | --- |
| **Enlace** | <https://foundations.projectpythia.org/> · [repositorio](https://github.com/ProjectPythia/pythia-foundations) |
| **Idioma y nivel** | Inglés · de cero a intermedio |
| **Despliegue** | GitHub Pages (foundations.projectpythia.org). Pasó a MyST / Jupyter Book 2 en junio de 2025. |
| **Licencia y mantenimiento** | Apache-2.0 · último commit humano: 5 oct. 2026 |

**Módulos para priorizar:**

- *NetCDF and CF*;
- los cuatro de *Xarray*: *intro*, *computation and masking*, *ENSO* y *Dask arrays with Xarray*;
- *Intermediate NumPy* y *broadcasting*;
- *Cartopy*.

La parte de Git y GitHub es muy buena para formar a un equipo.

**¿Sirve como plantilla?** Como referencia de un libro grande en MyST: tiene glosario, bibliografía (`references.bib`), apéndices y artículo JOSE (`paper.md`). Es más complejo de lo necesario para empezar.

### 3. Geospatial Scientific Computing (Universidad de Bristol)

| | |
| --- | --- |
| **Enlace** | <https://trchudley.github.io/geospatial-scientific-computing/> · [repositorio](https://github.com/trchudley/geospatial-scientific-computing) |
| **Idioma y nivel** | Inglés · intermedio |
| **Autor** | Tom Chudley, curso GEOGM0081 |
| **Despliegue** | GitHub Pages con Jupyter Book 2 |
| **Licencia y mantenimiento** | CC BY 4.0 · último commit humano: 30 nov. 2026 |

**Módulos para priorizar:**

- semana 4: arreglos, xarray y rioxarray;
- semana 7: combinar datos vectoriales y ráster, muestreo y cambio temporal;
- las *recetas* de descarga por STAC: Landsat, Sentinel-2 y el DEM de Copernicus;
- semana 10: flujos de procesamiento y aprendizaje automático.

**¿Sirve como plantilla?** Sí, para un **curso semanal**: cada semana tiene su página índice, sus cuadernos y un cuaderno de ejercicios, más una sección de recetas reutilizables. Es la estructura más clara de esta lista para materiales de docencia.

### 4. Cookbooks temáticos de Project Pythia

No son cursos completos, sino recetarios cortos sobre un tema. Todos están en inglés, publicados con MyST y desplegados en projectpythia.org con los mismos flujos que el curso 1.

| Cookbook | Tema | Último commit humano |
| --- | --- | --- |
| [Dask](https://projectpythia.org/dask-cookbook/) | Dask Array, DataFrame, clústeres y Dask con xarray | 30 mar. 2026 |
| [CMIP6](https://projectpythia.org/cmip6-cookbook/) | CMIP6 en Google Cloud con intake-esm; frecuencia de precipitación | 20 jul. 2026 |
| [ERA5 interactive](https://projectpythia.org/ERA5_interactive-cookbook/) | ERA5 con visualización interactiva | 14 may. 2026 |
| [EO Data Science](https://projectpythia.org/eo-datascience-cookbook/) (TU Wien) | Teledetección por microondas, sequía y mapeo de inundaciones | 23 jun. 2026 |
| [Radar](https://projectpythia.org/radar-cookbook/) | Py-ART, correcciones e interpolación | 11 nov. 2026 |

Úselos como complemento: el de Dask después del cuaderno 11 de esta sección; el de EO para amenazas (sequía e inundación).

### 5. Introduction to GIS Programming (Qiusheng Wu)

| | |
| --- | --- |
| **Enlace** | <https://gispro.gishub.org/> · [repositorio](https://github.com/giswqs/intro-gispro) |
| **Idioma y nivel** | Inglés · de básico a intermedio |
| **Despliegue** | GitHub Pages (con vistas previas en Netlify) |
| **Licencia y mantenimiento** | CC0 · último commit humano: 10 nov. 2026 |

**Módulos para priorizar:** la parte *Geospatial Programming*: geopandas, rasterio, xarray, rioxarray, leafmap, DuckDB y GDAL. Sáltese los fundamentos de Python.

**¿Sirve como plantilla?** Sí, y su licencia CC0 permite reutilizarlo sin restricciones. La versión del semestre ([gispro-fall26](https://github.com/giswqs/gispro-fall26)) muestra cómo separar el **libro** de la **edición de un curso**, con programa, calendario y videos.

:::{note} Una versión antigua no cumple
La versión anterior de este curso, `geog-312.gishub.org`, sigue en línea, pero está hecha con Sphinx. Use la nueva.
:::

### 6. Más especializados

Ambos están en inglés y publicados con MyST:

- **EOPF Sample Notebooks** (ESA): <https://eopf-sample-service.github.io/eopf-sample-notebooks/>. Cuadernos con datos Sentinel en formato **Zarr**. Incluye mapeo de deslizamientos con NDVI y de olas de calor con Sentinel-3, útiles para gestión del riesgo. Es una galería, no un curso. Último commit humano: 19 oct. 2026.
- **ECMWF earthkit training 2026**: <https://ecmwf-training.github.io/2026-earthkit-training/>. Lectura y graficación de GRIB, NetCDF y BUFR con *earthkit*, con soluciones. Útil si trabaja con productos del ECMWF. Último commit humano: 14 oct. 2026.

## Buenos cursos que no cumplen el criterio de MyST

Quedan fuera de la lista por la herramienta de publicación, no por su calidad:

| Curso | Por qué queda fuera |
| --- | --- |
| [Xarray Tutorial](https://tutorial.xarray.dev/) | Jupyter Book 1 (`_config.yml` y `_toc.yml`). Excelente y mantenido. |
| [Quantifying Climate Risks](https://fabienmaussion.info/climate_risks/) (Fabien Maussion) | Jupyter Book 1. Muy cercano al riesgo climático. |
| [Geographic Data Science with Python](https://geographicdata.science/book/) | Quarto |
| [Climatematch Academy](https://comptools.climatematch.io/) | Jupyter Book 1, sin cambios desde diciembre de 2024 |

## Ruta de cuadernos de esta sección

Los cuadernos siguen la progresión del [Curso de R](https://mromerot.github.io/curso-de-r/): fundamentos, programación, datos, visualización, estadística, análisis espacial y aplicaciones. Terminan en clima, datos geoespaciales y riesgo. Cada uno se abre en Colab con el botón **Open in Colab** y trae ejercicios con la solución oculta: en Colab, pulse el título **Solución** para verla.

| Bloque | Cuadernos |
| --- | --- |
| **1. Fundamentos** | [01 Fundamentos de Python](01-fundamentos.ipynb) · [02 Programación](02-programacion.ipynb) · [02.1 Paquetes, ayuda y estilo](02-1-paquetes-ayuda-estilo.ipynb) · [03 NumPy](03-numpy.ipynb) |
| **2. Datos tabulares** | [04 pandas I: leer, explorar y limpiar](04-pandas-leer-limpiar.ipynb) · [05 pandas II: transformar y combinar](05-pandas-transformar-combinar.ipynb) · [06 Visualización](06-visualizacion.ipynb) · [07 Estadística y modelos](07-estadistica-modelos.ipynb) · [07.1 Límite central e intervalos de confianza](07-1-inferencia.ipynb) |
| **3. Geoespacial y clima** | [08 Datos vectoriales con geopandas](08-geopandas.ipynb) · [09 Ráster con rasterio y rioxarray](09-raster.ipynb) · [10 xarray y NetCDF](10-xarray-netcdf.ipynb) · [11 Dask y datos en la nube](11-dask-nube.ipynb) · [12 Índices de extremos climáticos con xclim](12-xclim-extremos.ipynb) |
| **4. Proyecto** | [13 Proyecto reproducible](13-proyecto-reproducible.ipynb) |

**Cómo combinar los cuadernos con los cursos:** haga el bloque 1 de esta sección y luego el curso 1 (Pythia, en español). Los bloques 2 y 3 de esta sección siguen el orden de los cursos 2 y 3, con datos de Colombia.

## Fuentes

Cada curso se consultó en su sitio y en su repositorio de GitHub el 12 de diciembre de 2026 (enlaces arriba). Sobre la migración de Pythia a MyST:

- Executable Books. (2024, 14 de junio). *Project Pythia hackathon: Transitioning from JupyterBook to MyST Markdown*. <https://ebp.jupyterbook.org/en/latest/blog/2024-06-14-project-pythia-mystmd/>
- 2i2c. (2026). *Rebuilding Project Pythia's gallery on reusable MyST tooling*. <https://2i2c.org/blog/pythia-cookoff-myst-tooling/>
