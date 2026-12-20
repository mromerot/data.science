---
title: Introducción a QGIS
short_title: 1. Qué es QGIS
subtitle: Instalación, interfaz, capas y sistemas de referencia para trabajar con datos de Colombia
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Objetivos
Al terminar esta página podrá explicar qué es QGIS y cuándo conviene usarlo en lugar de Python o Google Earth Engine, instalar la versión adecuada, reconocer las partes de la ventana, cargar capas vectoriales, ráster y servicios web, y elegir el sistema de referencia correcto para Colombia.
:::

## ¿Qué es QGIS?

**[QGIS](https://qgis.org/)** es un sistema de información geográfica (SIG) de escritorio, libre y gratuito. Sirve para ver, editar, analizar y cartografiar datos con ubicación. Lo mantiene una comunidad internacional, funciona en Windows, macOS y Linux, y lee casi cualquier formato geográfico porque se apoya en las mismas bibliotecas que usa Python: GDAL, GEOS y PROJ.

### ¿QGIS, Python o Earth Engine?

No compiten: se complementan, y los archivos pasan de uno a otro sin conversión.

| Si necesita… | Use | Porque… |
| --- | --- | --- |
| Explorar datos, digitalizar a mano, componer un mapa impreso | **QGIS** | Ve el resultado de cada ajuste de inmediato |
| Repetir un análisis, documentarlo, integrarlo con estadística | **[GeoPandas](../python/08-geopandas.ipynb)** y **[rasterio](../python/09-raster.ipynb)** | Todo queda escrito en código |
| Procesar años de imágenes de satélite de todo un país | **[Earth Engine](../gee/gee.md)** | El cálculo se hace en la nube |

## Instalación

QGIS publica dos versiones a la vez. En diciembre de 2026 son:

- **Versión de largo plazo (LTR), 3.44 «Solothurn»:** solo recibe correcciones. **Es la recomendada** para trabajar y es la que usa esta sección.
- **Última versión, 4.4 «Auckland»:** trae lo más nuevo. La serie 4 cambió la biblioteca gráfica a Qt 6, así que algunos complementos antiguos pueden no funcionar.

Descárguela de la [página oficial](https://qgis.org/download/):

::::{tab-set}
:::{tab-item} Windows
Descargue el instalador independiente (*Offline / Standalone*) de la versión **LTR**. Si quiere tener varias versiones y actualizarlas, use OSGeo4W.
:::
:::{tab-item} macOS
Descargue el `.dmg` de la versión **LTR** y arrastre QGIS a *Aplicaciones*. Si macOS bloquea la primera apertura, autorícela en *Ajustes del Sistema → Privacidad y seguridad*.
:::
:::{tab-item} Linux
Siga las instrucciones del [repositorio oficial](https://qgis.org/resources/installation-guide/) para su distribución. La versión que trae el sistema suele estar atrasada.
:::
::::

Para cambiar el idioma, vaya a *Configuración → Opciones → General*, active *Ignorar el idioma del sistema*, elija español y reinicie.

## La ventana de QGIS

| Parte | Para qué sirve |
| --- | --- |
| **Navegador** | Buscar archivos, bases de datos y servicios web, y arrastrarlos al mapa |
| **Capas** | Ver qué está cargado. El orden importa: la capa de arriba tapa a las de abajo |
| **Lienzo** | El mapa. Se acerca con la rueda del ratón y se mueve con la barra espaciadora |
| **Caja de herramientas de Procesos** | Cientos de algoritmos: uniones, recortes, áreas de influencia, estadísticas zonales |
| **Barra de estado** | Coordenadas, escala y, a la derecha, el **sistema de referencia del proyecto** |

Si un panel desaparece, vuelva a activarlo en *Ver → Paneles*.

Todo se guarda en un **proyecto** (`.qgz`). El proyecto **no contiene los datos**, solo la ruta a los archivos y el estilo de las capas. Para compartirlo, envíe la carpeta completa y conserve las rutas relativas, que es la opción predeterminada.

## Cargar datos

El camino más rápido es arrastrar el archivo a la ventana. El más completo es *Capa → Administrador de fuentes de datos*.

| Tipo | Formatos frecuentes | Observación |
| --- | --- | --- |
| Vectorial | **GeoPackage** (`.gpkg`), GeoJSON, Shapefile | Prefiera GeoPackage: un solo archivo, varias capas, nombres de columna largos |
| Ráster | GeoTIFF (`.tif`), NetCDF | Modelos de elevación, imágenes de satélite, clima |
| Tabla | CSV, hoja de cálculo | Cuidado con los códigos que empiezan por cero (lo verá en la práctica) |
| Servicio web | WMS/WMTS (imágenes), WFS (datos), XYZ (mapas de fondo) | No descargan el archivo: consultan al servidor |

Para poner un mapa de fondo, abra *XYZ Tiles* en el Navegador y haga doble clic en *OpenStreetMap*. Entidades como el [IGAC](https://geoportal.igac.gov.co/), el [IDEAM](http://www.ideam.gov.co/) o el [Servicio Geológico Colombiano](https://www.sgc.gov.co/) ofrecen servicios WMS y WFS. Copie la dirección del servicio y regístrela como conexión nueva en el Navegador.

:::{warning} Del Shapefile al GeoPackage
El Shapefile es de los años noventa: son varios archivos que deben viajar juntos, recorta los nombres de columna a 10 caracteres y suele dañar las tildes. Si recibe uno, ábralo y expórtelo con *clic derecho → Exportar → Guardar objetos como… → GeoPackage*.
:::

## Sistemas de referencia en Colombia

Un par de coordenadas no significa nada sin su **sistema de referencia** (SRC, o CRS en inglés). Los que encontrará más a menudo:

| Código | Nombre | Unidades | Uso |
| --- | --- | --- | --- |
| `EPSG:4326` | WGS 84 | grados | GPS, GeoJSON, intercambio |
| `EPSG:4686` | MAGNA-SIRGAS | grados | Datos oficiales en coordenadas geográficas |
| `EPSG:9377` | MAGNA-SIRGAS 2018 / **Origen-Nacional** | metros | **Medir** áreas y distancias en todo el país |
| `EPSG:3116` | MAGNA-SIRGAS / Colombia Bogotá zone | metros | Cartografía anterior a 2020, zona central |
| `EPSG:3857` | Pseudo-Mercator | metros falsos | Solo mapas de fondo: deforma las áreas |

Dos operaciones parecidas que se confunden a menudo:

- **Asignar** (*clic derecho → SRC de la capa → Establecer SRC de la capa…*) solo cambia la **etiqueta**. Se usa cuando el archivo no dice en qué sistema está y usted lo sabe.
- **Reproyectar** (algoritmo *Reproyectar capa*) **recalcula** las coordenadas. Se usa para pasar de un sistema a otro.

Asignar cuando había que reproyectar es la causa habitual de que una capa aparezca en el océano.

:::{tip} Regla práctica
Trabaje con el proyecto en `EPSG:9377`. Haga clic en el código de la esquina inferior derecha y escriba `9377`. QGIS alinea en pantalla las capas que estén en otros sistemas, pero para **calcular** distancias o cruzar capas, reproyéctelas antes.
:::

## Para seguir

En la [práctica](02-mapa-incendios.md) hará un mapa completo: unir una tabla con polígonos, calcular una tasa, elegir las clases, componer la hoja y automatizarlo con Python.

## Fuentes

- QGIS. *Manual de usuario, versión 3.44*. <https://docs.qgis.org/3.44/es/docs/user_manual/>
- QGIS. *A gentle introduction to GIS*. <https://docs.qgis.org/3.44/en/docs/gentle_gis_introduction/>
- QGIS. *Calendario de versiones*. <https://qgis.org/resources/roadmap/>
- IGAC (2020). *Resolución 471 de 2020* y *Resolución 529 de 2020*, sobre el sistema de proyección cartográfica oficial con origen único nacional.
- Registro EPSG. *MAGNA-SIRGAS 2018 / Origen-Nacional*. <https://epsg.io/9377>
