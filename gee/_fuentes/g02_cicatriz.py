"""Genera gee/02-cicatriz-incendio.ipynb. NO se ejecuta: Earth Engine exige la cuenta de cada persona.

Las cifras del texto salen de verificar_cog.py. Validar el código sin conexión: python gee/_fuentes/validar_gee.py
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "python" / "_fuentes"))
from nb import Cuaderno  # noqa: E402

nb = Cuaderno("gee/02-cicatriz-incendio.ipynb", "2. Práctica: medir la cicatriz de un incendio")

nb.md(r"""
:::{important} Objetivos
Al terminar esta práctica podrá pedirle a Google Earth Engine imágenes de Sentinel-2 de un lugar y unas fechas, quitar las nubes, comparar el antes y el después de un incendio, medir el área quemada y reconocer cuándo el resultado es falso.
:::

**La pregunta.** El 23 de enero de 2024, en plena temporada de El Niño, empezó un incendio en los cerros de **Nemocón** (Cundinamarca). Los reportes de la UNGRD hablan de 208 hectáreas y, cuatro días después, de 180. ¿Qué se ve desde el satélite?

:::{note} Este cuaderno no trae resultados guardados
Earth Engine funciona con **su** cuenta de Google, así que las celdas aparecen sin salida. El código se revisó con la biblioteca oficial, sin conectarse. Las cifras y el mapa del texto se calcularon aparte, con las **mismas escenas** y los mismos pasos, desde la copia abierta de Sentinel-2 en AWS ([código](https://github.com/mromerot/data.science/blob/main/gee/_fuentes/verificar_cog.py)). Sus resultados deben ser muy parecidos, no idénticos.
:::

## 1. Qué hace diferente a Earth Engine

En QGIS o en pandas, los datos viajan hasta su computador. En Earth Engine viaja la **receta**: usted describe los pasos, Google los ejecuta junto a los datos y le devuelve solo el resultado.
""")
nb.md(":::{anywidget} interactivos/motor-gee.mjs\n:::")
nb._celda("code", '''# En Colab: ejecute para ver la ilustración
from IPython.display import HTML, display
_url = "https://cdn.jsdelivr.net/gh/mromerot/data.science@main/gee/interactivos/motor-gee.mjs"
display(HTML(f"""<div id="w-motor-gee"></div><script type="module">
import w from "{_url}";
w.render({{model: {{get: k => undefined, set() {{}}, on() {{}}, save_changes() {{}}}}, el: document.getElementById("w-motor-gee")}});
</script>"""))''', tags=["remove-cell"])
nb.md(r"""
Por eso casi nada ocurre hasta que usted **pide** un resultado con `getInfo()`, un mapa o una exportación.

## 2. Entrar

Necesita un proyecto de Google Cloud registrado para Earth Engine. El registro para uso no comercial (estudio, investigación) se hace una sola vez en la [página de acceso](https://developers.google.com/earth-engine/guides/access), y cada proyecto tiene una cuota mensual de cómputo.
""")
nb.code('''
# En su computador: pip install earthengine-api geemap   (Colab ya trae los dos)
import ee
import geemap

PROYECTO = "su-proyecto"   # el identificador de su proyecto de Google Cloud
ee.Authenticate()
ee.Initialize(project=PROYECTO)
''')
nb.md(r"""
## 3. El lugar y las fechas

La zona es un círculo de 1,5 km de radio sobre la cicatriz. El recuadro, más grande, sirve para ver el contexto.
""")
nb.code('''
zona = ee.Geometry.Point([-73.8931, 5.0537]).buffer(1500)
recuadro = ee.Geometry.Rectangle([-73.95, 5.00, -73.80, 5.12])

ANTES = ("2024-01-01", "2024-01-22")
DESPUES = ("2024-01-27", "2024-02-28")   # Earth Engine no incluye la fecha final

def escenas(fechas):
    """Imágenes de Sentinel-2 que tocan la zona, en esas fechas y con menos de 60 % de nubes."""
    return (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(zona)
            .filterDate(*fechas)
            .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60)))

print("antes:", escenas(ANTES).size().getInfo(), "· después:", escenas(DESPUES).size().getInfo())
''')
nb.md(r"""
Deben ser unas 4 escenas antes y 3 después. Con esta zona y este límite de nubes no hay más: en los Andes, una sola fecha casi nunca alcanza.

## 4. Quitar las nubes y resumir

Cada escena trae la banda `SCL`, que clasifica cada píxel: vegetación (4), suelo (5), agua (6), sombra de nube (3), nube (8, 9 y 10)… Nos quedamos con los píxeles útiles y calculamos el **NBR** (*normalized burn ratio*):

$$\text{NBR} = \frac{\text{NIR} - \text{SWIR}}{\text{NIR} + \text{SWIR}}$$

La vegetación sana refleja mucho infrarrojo cercano (NIR, banda `B8A`) y poco infrarrojo de onda corta (SWIR, banda `B12`). Una zona quemada hace lo contrario, así que el NBR **cae**.
""")
nb.code('''
def nbr_limpio(imagen):
    scl = imagen.select("SCL")
    util = scl.remap([2, 4, 5, 6, 7], [1, 1, 1, 1, 1], 0)   # lo demás es nube, sombra o dato malo
    return imagen.normalizedDifference(["B8A", "B12"]).rename("NBR").updateMask(util)

nbr_antes = escenas(ANTES).map(nbr_limpio).median()
nbr_despues = escenas(DESPUES).map(nbr_limpio).median()
dnbr = nbr_antes.subtract(nbr_despues).rename("dNBR")     # positivo = perdió vegetación
''')
nb.md(r"""
La **mediana** toma, píxel por píxel, el valor central de las fechas despejadas. Una nube que se escapó del filtro rara vez queda en el centro.

## 5. Mirar antes de medir
""")
nb.code('''
colores = ["#f3f1ec", "#f6d9a8", "#e8a33d", "#b8641b", "#5e2a0c"]
clases = dnbr.gt(0.1).add(dnbr.gt(0.27)).add(dnbr.gt(0.44)).add(dnbr.gt(0.66))   # 0 a 4

mapa = geemap.Map()
mapa.centerObject(zona, 12)
mapa.addLayer(clases.clip(recuadro), {"min": 0, "max": 4, "palette": colores}, "severidad (dNBR)")
mapa.addLayer(ee.Image().paint(zona, 0, 2), {"palette": ["#14507a"]}, "zona")
mapa
''')
nb.md(r"""
:::{figure} images/cicatriz-nemocon.png
:alt: Dos mapas de severidad alrededor de Nemocón. En el primero hay una mancha oscura en Nemocón y otra, más grande, sobre el embalse de Tominé. En el segundo, el embalse queda en gris y la mancha de Nemocón sigue.
Cambio entre enero y febrero de 2024. Las clases son las de Key y Benson (2006). Datos modificados de Copernicus Sentinel-2, 2024; límites simplificados del DANE.
:::

La mancha más oscura del primer mapa **no es el incendio**. Está al sureste, y es el **embalse de Tominé**.

:::{warning} Un índice siempre da un número
El agua casi no refleja infrarrojo. En las escenas de febrero, los valores típicos sobre esa mancha eran 1 en `B8A` y 24 en `B12`, en una escala de 0 a 10 000. El cociente entre dos números casi nulos puede dar cualquier cosa, y aquí dio «quemado». Son 168 hectáreas de incendio que nunca existió, casi tantas como las del incendio real.
:::

Fíjese también en las manchas claras repartidas por todo el mapa: son potreros y cultivos que se secaron o se cosecharon. Con el umbral de 0,10 entraría todo eso. Por eso medimos desde **0,27**.

## 6. Quitar el agua y medir
""")
nb.code('''
def es_agua(imagen):
    return imagen.select("SCL").eq(6)

# Agua: los píxeles clasificados así en al menos el 30 % de las fechas
agua = escenas(ANTES).merge(escenas(DESPUES)).map(es_agua).mean().gte(0.3)
dnbr_tierra = dnbr.updateMask(agua.Not())

def hectareas(mascara, region):
    """Área de los píxeles con valor 1, en hectáreas."""
    area = ee.Image.pixelArea().updateMask(mascara).reduceRegion(
        reducer=ee.Reducer.sum(), geometry=region, scale=20, crs="EPSG:32618", maxPixels=1e9)
    return ee.Number(area.get("area")).divide(10_000)

for umbral in (0.10, 0.27, 0.44, 0.66):
    print(f"dNBR > {umbral:.2f}: {hectareas(dnbr_tierra.gt(umbral), zona).getInfo():.0f} ha")
''')
nb.md(r"""
Escriba siempre `scale` y `crs`. Si los omite, Earth Engine elige la resolución por usted, y con un compuesto como este puede ser de un grado por píxel: el área sale, pero no significa nada.

| Umbral | Área en la zona | Qué incluye |
| --- | ---: | --- |
| dNBR > 0,10 | 327 ha | Todo cambio, también pastos secos |
| **dNBR > 0,27** | **187 ha** | Severidad moderada o alta |
| dNBR > 0,44 | 120 ha | Moderada-alta o alta |
| dNBR > 0,66 | 48 ha | Alta |

Las **187 hectáreas** están entre los dos reportes, 180 y 208. Es una coincidencia tranquilizadora, no una prueba. Antes de citarla, diga lo que no sabe:

- **Faltan datos.** En 34 hectáreas de la zona no hubo una fecha despejada. Parte de ellas pudo quemarse.
- **Hay ruido.** Alrededor de la zona, lejos del incendio, el 4,9 % del terreno también supera 0,27.
- **El umbral viene de otro lugar.** Se propuso para bosques de Estados Unidos. En un páramo o un potrero hay que comprobarlo en campo.
- **Los reportes son estimaciones**, hechas en plena emergencia y con métodos que no se describen.

## 7. Llevarse el resultado

Una imagen pequeña se puede ver aquí. Para usarla en [QGIS](../qgis/02-mapa-incendios.md), expórtela a su Google Drive:
""")
nb.code('''
tarea = ee.batch.Export.image.toDrive(
    image=dnbr_tierra.toFloat(), description="dnbr_nemocon_2024", region=recuadro,
    scale=20, crs="EPSG:32618", maxPixels=1e9)
tarea.start()
print(tarea.status()["state"])   # vuelva a ejecutar esta línea hasta que diga COMPLETED
''')
nb.md("## 8. Ejercicios")
nb.ejercicio(1, r"""
Compruebe la trampa del agua. Calcule las hectáreas con dNBR > 0,27 en un círculo de 1500 m alrededor del embalse, en `[-73.8125, 5.022]`, con `dnbr` y con `dnbr_tierra`.
""")
nb.solucion('''
embalse = ee.Geometry.Point([-73.8125, 5.022]).buffer(1500)
for nombre, capa in (("sin filtrar", dnbr), ("sin agua", dnbr_tierra)):
    print(nombre, round(hectareas(capa.gt(0.27), embalse).getInfo()), "ha")
# El filtro quita la mayor parte. Queda una orilla: el nivel del embalse cambia y esos píxeles
# son agua en unas fechas y barro en otras.
''')
nb.ejercicio(2, r"""
¿Qué tan seco fue ese enero? La colección `UCSB-CHG/CHIRPS/DAILY` tiene la lluvia diaria (banda `precipitation`, en mm) desde 1981. Compare la lluvia de enero de 2024 en la zona con el promedio de los eneros de 1991 a 2020.
""")
nb.solucion('''
lluvia = ee.ImageCollection("UCSB-CHG/CHIRPS/DAILY").select("precipitation")

def enero(anio):
    inicio = ee.Date.fromYMD(anio, 1, 1)
    total = lluvia.filterDate(inicio, inicio.advance(1, "month")).sum()
    mm = total.reduceRegion(ee.Reducer.mean(), zona, scale=5566).get("precipitation")
    return ee.Feature(None, {"anio": anio, "mm": mm})

normales = ee.FeatureCollection(ee.List.sequence(1991, 2020).map(enero))
print("enero de 2024:", enero(2024).get("mm").getInfo(), "mm")
print("promedio 1991-2020:", normales.aggregate_mean("mm").getInfo(), "mm")
# El píxel de CHIRPS mide unos 5,5 km: la zona cabe en uno o dos. Sirve para comparar años, no laderas.
''')
nb.ejercicio(3, r"""
Hay un filtro de nubes más nuevo, **Cloud Score+**, que califica cada píxel de 0 (tapado) a 1 (limpio) en la banda `cs_cdf`. Repita la medición con él, usando 0,60 como mínimo. ¿Cambia la conclusión?
""")
nb.solucion('''
puntajes = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")

def nbr_csplus(imagen):
    return (imagen.normalizedDifference(["B8A", "B12"]).rename("NBR")
            .updateMask(imagen.select("cs_cdf").gte(0.60)))

def compuesto(fechas):
    return escenas(fechas).linkCollection(puntajes, ["cs_cdf"]).map(nbr_csplus).median()

otro = compuesto(ANTES).subtract(compuesto(DESPUES)).updateMask(agua.Not())
print(round(hectareas(otro.gt(0.27), zona).getInfo()), "ha")
# Si las dos cifras se parecen, la conclusión no depende del filtro. Si no, informe el rango.
''')
nb.md(r"""
## Resumen

| Paso | Herramienta | Cuidado |
| --- | --- | --- |
| Buscar imágenes | `filterBounds`, `filterDate` | La fecha final no se incluye |
| Quitar nubes | `SCL` o Cloud Score+ | Cuente cuánto quedó sin dato |
| Resumir fechas | `median()` | Mínimo tres fechas despejadas |
| Detectar el cambio | dNBR | El agua y las cosechas lo engañan |
| Medir | `pixelArea` + `reduceRegion` | Escriba siempre `scale` y `crs` |
| Informar | Área con umbral | Diga el umbral, lo que faltó y el ruido |

**Siguiente:** [QGIS](../qgis/qgis.md) · **Anterior:** [Recursos para aprender GEE](gee.md)

## Fuentes

- Key, C. H. y Benson, N. C. (2006). [Landscape Assessment: Ground measure of severity, the Composite Burn Index; and remote sensing of severity, the Normalized Burn Ratio](https://research.fs.usda.gov/treesearch/24066). FIREMON, RMRS-GTR-164-CD.
- Google. [Sentinel-2 SR Harmonized](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED), [CHIRPS Daily](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY) y [acceso a Earth Engine](https://developers.google.com/earth-engine/guides/access).
- Copias abiertas de Sentinel-2: [Registry of Open Data on AWS](https://registry.opendata.aws/sentinel-2-l2a-cogs/).
- UNGRD. [Emergencias](https://www.datos.gov.co/d/rgre-6ak4), reportes de Nemocón del 23 y el 27 de enero de 2024. Consulta: 27 de diciembre de 2026.
""")

if __name__ == "__main__":
    nb.guardar(RAIZ)
