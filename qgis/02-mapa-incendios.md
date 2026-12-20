---
title: "Práctica: un mapa de incendios forestales"
short_title: 2. Práctica con emergencias
subtitle: De una tabla y unos polígonos a un mapa publicable, primero con clics y después con Python
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Objetivos
Al terminar esta práctica podrá unir una tabla con una capa de polígonos, tratar correctamente los códigos y los valores nulos, calcular una tasa comparable entre municipios, elegir las clases de un mapa coroplético, componer una hoja con leyenda y escala, y repetir el proceso con PyQGIS.
:::

**La pregunta.** 2024, con El Niño en su primer semestre, fue un año extraordinario de incendios forestales. ¿Dónde se concentraron los reportes? Usaremos los datos de la UNGRD y los límites municipales en QGIS 3.44.

## 1. Los datos

Cree una carpeta y descargue en ella estos dos archivos:

- [`municipios.gpkg`](https://raw.githubusercontent.com/mromerot/data.science/main/qgis/datos/municipios.gpkg): 1 121 municipios con su código DIVIPOLA y su área, en `EPSG:9377`. Los límites están simplificados para que el archivo sea liviano. Sirven para mapas nacionales, **no** para medir predios ni cruzar con amenazas locales.
- [`emergencias_2024.csv`](https://raw.githubusercontent.com/mromerot/data.science/main/qgis/datos/emergencias_2024.csv): reportes de 2024 por municipio: total, incendios forestales, inundaciones y movimientos en masa. Si el navegador lo muestra como texto, guárdelo con *Archivo → Guardar como*.

Abra QGIS, guarde un proyecto nuevo en la misma carpeta y arrastre los dos archivos a la ventana.

:::{warning} El cero que desaparece
Abra la tabla de atributos del CSV (tecla F6). El código de Medellín debe ser `05001`. Al **arrastrar** el archivo, QGIS lee todas las columnas como texto y el cero se conserva. Si lo carga con *Añadir capa de texto delimitado*, la opción de **detectar tipos de campo** convierte el código en el número `5001`. Al unirlo con una columna de texto **no coincide ningún municipio**, y QGIS no muestra un error, solo una capa llena de valores nulos. Desactívela.
:::

## 2. Unir la tabla a los polígonos

En la Caja de herramientas de Procesos (Ctrl+Alt+T) busque **Unir atributos por valor de campo**:

| Parámetro | Valor |
| --- | --- |
| Capa de entrada | `municipios` |
| Campo de la tabla | `divipola` |
| Capa de entrada 2 | `emergencias_2024` |
| Campo de la tabla 2 | `divipola` |
| Tipo de unión | Tomar solo los atributos del primer objeto coincidente (uno a uno) |
| Descartar registros que no se pudieron unir | **desactivado** |

El registro debe informar **1 040** objetos unidos y **81** sin correspondencia. Revise siempre esos dos números. Aquí, los 81 son municipios sin ningún reporte en 2024, y en el mapa deben aparecer, no desaparecer.

## 3. Calcular una tasa

Un municipio grande tiene más incendios solo por ser grande. Para comparar, dividimos por el área. En la capa *Capa unida*, abra la **Calculadora de campos** de la Caja de herramientas (crea una capa nueva y no toca el original):

- **Nombre del campo:** `inc_1000km2`
- **Tipo:** decimal, longitud 10, precisión 1
- **Expresión:**

```text
coalesce(to_int("incendios"), 0) * 1000 / "area_km2"
```

- **Calculado:** guárdelo como `incendios_2024.gpkg`.

La expresión resuelve dos detalles. `to_int` convierte en número la columna que llegó como texto, y `coalesce` cambia el valor nulo de los 81 municipios por cero. Las comillas **dobles** indican una columna; las simples, un texto.

:::{note} ¿Cero o sin dato?
Cambiar nulo por cero es una **decisión**: afirma que no reportar equivale a que no hubo incendios. Para un mapa de *reportes* es correcto. Para uno de *incendios* no lo sería, porque hay municipios que reportan poco (vea el cuaderno de [ética](../aprendizaje/10-etica-ia.ipynb)). Por eso el título del mapa dirá «reportados».
:::

## 4. Elegir las clases

Haga doble clic en la capa nueva, vaya a *Simbología*, elija **Graduado**, el valor `inc_1000km2` y una rampa secuencial como *YlOrRd*. Pruebe los modos de clasificación con cinco clases:

:::{figure} images/clasificaciones.png
:alt: Tres mapas de Colombia con los mismos datos. Con intervalos iguales casi todo es amarillo, con cuantiles la zona andina es roja y con cortes naturales solo destacan algunos municipios.
:width: 100%

Los mismos datos con tres clasificaciones automáticas de cinco clases.
:::

Los tres mapas dicen la verdad y cuentan historias distintas:

- **Intervalos iguales:** un solo municipio pequeño, con 1 336 reportes por 1 000 km², estira la escala, y casi todo el país cae en la primera clase.
- **Cuantiles:** cada clase tiene el mismo número de municipios. Hay contraste, pero la última clase mezcla 40 con 1 336.
- **Cortes naturales (Jenks):** busca grupos en los datos. Aquí, 833 de los 1 121 municipios quedan en la primera clase.

Con datos tan asimétricos conviene definir los cortes **a mano**, con números redondos y una clase aparte para el cero. Edite los valores en la lista de clases:

| Desde | Hasta | Etiqueta | Color | Municipios |
| --- | --- | --- | --- | --- |
| 0 | 0 | sin reportes | `#f0f0f0` | 287 |
| 0,05 | 5 | hasta 5 | `#ffffb2` | 198 |
| 5 | 20 | 5 a 20 | `#fecc5c` | 255 |
| 20 | 60 | 20 a 60 | `#fd8d3c` | 252 |
| 60 | 2000 | más de 60 | `#bd0026` | 129 |

Para aligerar el mapa, seleccione el símbolo y baje el grosor del borde a 0,05 mm con un gris claro.

## 5. Componer la hoja

1. *Proyecto → Nueva composición de impresión…* (Ctrl+P). Póngale nombre.
2. Clic derecho en la página → *Propiedades de la página* → A4 vertical.
3. *Añadir elemento → Añadir mapa* y dibuje el rectángulo.
4. Agregue la **leyenda**, la **barra de escala** (en kilómetros), la **flecha de norte** y tres **etiquetas**: título, unidad y fuente.
5. *Composición → Exportar como imagen…* (300 ppp para imprimir) o *como PDF…*

:::{figure} images/mapa-incendios-2024.png
:alt: Mapa de Colombia con los incendios forestales reportados en 2024 por cada mil kilómetros cuadrados, con las tasas más altas en la zona andina y cerca de Barranquilla.
:width: 75%

El resultado, compuesto y exportado con QGIS 3.44.
:::

Las tasas más altas están en los municipios pequeños de la zona andina, desde Nariño hasta Boyacá y Santander, y alrededor de Barranquilla. En la Amazonia y buena parte del Chocó no hay reportes, lo que **no** prueba que no hubiera fuego. Para comprobarlo habría que cruzar con los [focos de calor de FIRMS](https://firms.modaps.eosdis.nasa.gov/), de la NASA.

## 6. Lo mismo con Python

Todo lo que hizo con clics queda en *Procesos → Historial*, desde donde se copia como código. Abra *Complementos → Consola de Python* (Ctrl+Alt+P), muestre el editor, pegue este programa, cambie la ruta y ejecútelo:

```python
import processing
from qgis.core import QgsGraduatedSymbolRenderer, QgsProject, QgsRendererRange, QgsSymbol, QgsVectorLayer
from qgis.PyQt.QtGui import QColor

CARPETA = "/ruta/a/su/carpeta/"                        # termina en /
municipios = CARPETA + "municipios.gpkg|layername=municipios"
tabla = QgsVectorLayer(CARPETA + "emergencias_2024.csv", "emergencias_2024", "ogr")

# 1. Unir la tabla a los polígonos por el código DIVIPOLA
union = processing.run("native:joinattributestable", {
    "INPUT": municipios, "FIELD": "divipola", "INPUT_2": tabla, "FIELD_2": "divipola",
    "METHOD": 1, "DISCARD_NONMATCHING": False, "PREFIX": "", "OUTPUT": "TEMPORARY_OUTPUT"})
print("Municipios unidos:", union["JOINED_COUNT"], "· sin datos:", union["UNJOINABLE_COUNT"])

# 2. Calcular los incendios por cada 1 000 km²
processing.run("native:fieldcalculator", {
    "INPUT": union["OUTPUT"], "FIELD_NAME": "inc_1000km2", "FIELD_TYPE": 0, "FIELD_LENGTH": 10, "FIELD_PRECISION": 1,
    "FORMULA": "coalesce(to_int(\"incendios\"), 0) * 1000 / \"area_km2\"", "OUTPUT": CARPETA + "incendios_2024.gpkg"})

# 3. Cargar el resultado y darle simbología graduada con cortes elegidos a mano
capa = QgsVectorLayer(CARPETA + "incendios_2024.gpkg", "Incendios por 1 000 km²", "ogr")
clases = [(0, 0, "sin reportes", "#f0f0f0"), (0.05, 5, "hasta 5", "#ffffb2"), (5, 20, "5 a 20", "#fecc5c"),
          (20, 60, "20 a 60", "#fd8d3c"), (60, 2000, "más de 60", "#bd0026")]
rangos = []
for minimo, maximo, etiqueta, color in clases:
    simbolo = QgsSymbol.defaultSymbol(capa.geometryType())
    simbolo.setColor(QColor(color))
    rangos.append(QgsRendererRange(minimo, maximo, simbolo, etiqueta))
capa.setRenderer(QgsGraduatedSymbolRenderer("inc_1000km2", rangos))
QgsProject.instance().addMapLayer(capa)
```

Para repetirlo con las inundaciones solo hay que cambiar el nombre de la columna. Ese es el momento de pasar de los clics al código: cuando el mapa se va a hacer **por segunda vez**.

Los algoritmos también se usan sin abrir QGIS, desde la terminal, con `qgis_process`. Esta orden une los municipios en departamentos:

```bash
qgis_process run native:dissolve \
  --INPUT="municipios.gpkg|layername=municipios" \
  --FIELD=departamento --OUTPUT=departamentos.gpkg
```

En Windows se ejecuta desde *OSGeo4W Shell*. En macOS el programa está dentro de la aplicación, en `QGIS.app/Contents/MacOS/bin/`.

## Ejercicios

1. Haga el mapa de **movimientos en masa**. ¿Sirven los mismos cortes? ¿Por qué?
2. Cargue el CSV con *Añadir capa de texto delimitado* y la detección de tipos activada. ¿Cuántos objetos se unen ahora?
3. Con **Disolver** y la tabla de atributos, encuentre qué departamento tuvo más incendios por cada 1 000 km². Pista: no promedie las tasas de los municipios.

:::{dropdown} Pistas de solución
1. No: son diez veces menos reportes (735 frente a 7 368). Con los cortes de incendios, casi todo quedaría en las dos primeras clases.
2. Ninguno: 0 unidos y 1 121 sin correspondencia, porque compara un texto con un número. Convertir el código a texto no basta: los de Antioquia (05) y Atlántico (08) siguen sin el cero. La expresión `lpad("divipola", 5, '0')` repara las dos cosas.
3. Use el algoritmo **Agregar** por `departamento`, **sumando** los incendios y las áreas, y divida al final. El primero es Atlántico, con unos 112 incendios por cada 1 000 km². El promedio de las tasas municipales le da el mismo peso a un municipio de 20 km² que a uno de 20 000.
:::

## Fuentes

- UNGRD. *Emergencias UNGRD 2024*. datos.gov.co.
- DANE. *Marco Geoestadístico Nacional 2020*, distribuido por [geoBoundaries](https://www.geoboundaries.org/) con licencia CC BY 4.0. Runfola, D. et al. (2020). <https://doi.org/10.1371/journal.pone.0231866>
- QGIS. *Simbología graduada* y *composición de mapas*, en el manual de usuario 3.44. <https://docs.qgis.org/3.44/es/docs/user_manual/>
- QGIS. *PyQGIS Developer Cookbook*. <https://docs.qgis.org/3.44/en/docs/pyqgis_developer_cookbook/>
- Los datos se generan con `qgis/_fuentes/datos_practica.py`, en el repositorio del libro.
