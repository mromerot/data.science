from comun import Cuaderno, ayuda_colab, interactivo, guardar

nb = Cuaderno("fundamentos/05-recopilacion-datos.ipynb", "Recopilación de datos: API, archivos y páginas web")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar qué pasa en una petición HTTP (método, dirección, parámetros, código de estado, encabezados y cuerpo);
- consultar una API con parámetros, dejar que el servidor filtre y resuma, y descargar todos los registros por páginas;
- manejar fallas de red y límites de tasa con tiempos de espera y reintentos con espera exponencial;
- descargar archivos con caché y dejar registro de su procedencia (fuente, fecha, tamaño y huella SHA-256);
- extraer una tabla de una página web, después de revisar `robots.txt` y las condiciones de uso;
- reconocer los límites legales y éticos de la recopilación (licencias, datos personales, carga al servidor).
:::

Casi todo análisis empieza por conseguir los datos. Hay tres caminos, en este orden de preferencia:

1. **Una API** (*Application Programming Interface*): un servicio que entrega datos estructurados (JSON, CSV) a los programas. Es lo más estable y lo que el proveedor espera que use.
2. **Un archivo descargable**: CSV, Excel, ZIP, NetCDF publicado en una dirección fija.
3. **Una página web** pensada para personas, de la que se extrae la información (*web scraping*). Es el último recurso: las páginas cambian sin aviso.

En los tres casos la meta es la misma: que otra persona pueda correr el cuaderno dentro de un año y obtener los mismos datos o, al menos, saber exactamente de dónde salieron.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Anatomía de una petición HTTP

Cuando el navegador o `requests` pide una dirección, envía una **petición** y recibe una **respuesta**:

| Parte | Ejemplo | Para qué sirve |
| --- | --- | --- |
| método | `GET` (leer), `POST` (enviar) | qué se quiere hacer |
| dirección (URL) | `https://www.datos.gov.co/resource/2343-nuqp.json` | qué recurso |
| parámetros | `?$limit=5&evento=SISMO` | cómo filtrarlo |
| código de estado | `200` bien · `404` no existe · `429` demasiadas peticiones · `500` falla del servidor | si funcionó |
| encabezados | `Content-Type: application/json` | información sobre la respuesta |
| cuerpo | el JSON o el CSV | los datos |

Los códigos `2xx` indican éxito, los `4xx` un error de quien pide y los `5xx` un error del servidor.
""")

nb.code(r"""
import requests

r = requests.get("https://www.datos.gov.co/resource/2343-nuqp.json",
                 params={"$limit": 2, "evento": "SISMO"},   # requests arma la cadena ?…&…
                 timeout=30)                                 # sin timeout, un servidor caído congela el programa

print(r.status_code, r.reason)
print(r.url)
print(r.headers["Content-Type"])
r.raise_for_status()          # lanza una excepción si el código es 4xx o 5xx
r.json()[0]["municipio"], r.json()[0]["fecha"]
""")

nb.md(r"""
## 2. Que el servidor haga el trabajo: consultas en la API

La API de datos.gov.co (plataforma Socrata) acepta un lenguaje de consulta parecido a SQL, **SoQL**, en los parámetros: `$select`, `$where`, `$group`, `$order`, `$limit` y `$offset`. Si solo necesita un resumen, pídalo resumido: en lugar de descargar 6 506 filas para contarlas, el servidor devuelve el conteo.
""")

nb.code(r"""
import pandas as pd

URL = "https://www.datos.gov.co/resource/2343-nuqp.json"
resumen = requests.get(URL, timeout=60, params={
    "$select": "evento, count(*) AS reportes, sum(personas) AS personas",
    "$where": "departamento = 'CORDOBA'",
    "$group": "evento",
    "$order": "reportes DESC",
}).json()
pd.DataFrame(resumen)
""")

nb.md(r"""
## 3. Descargar todo: paginación

Las API limitan cuántos registros entregan por petición. Para traerlos todos se piden **páginas**: con `$limit=1000` y `$offset=0` llegan las filas 1 a 1 000; con `$offset=1000`, las 1 001 a 2 000, y así hasta que una página llegue incompleta. Una regla importante: pida un **orden fijo** (`$order`), porque sin él el servidor puede devolver las filas en distinto orden en cada página y saltarse o repetir algunas.

Muchas API además limitan la **tasa**: si se piden demasiadas cosas seguidas, responden `429 Too Many Requests`. La respuesta correcta es esperar y reintentar, cada vez con más paciencia (**espera exponencial**: 1, 2, 4, 8 segundos…). Pruebe la ilustración con y sin el límite:
""")

interactivo(nb, "api-paginacion")

nb.code(r"""
def descargar_todo(url, limite=1000, **params):
    # Descarga todas las filas de un conjunto de Socrata, página por página.
    filas, offset = [], 0
    while True:
        pagina = requests.get(url, timeout=60,
                              params={**params, "$limit": limite, "$offset": offset, "$order": ":id"}).json()
        filas.extend(pagina)
        print(f"offset={offset:>5} → {len(pagina)} filas")
        if len(pagina) < limite:
            return filas
        offset += limite


filas = descargar_todo(URL, limite=1000, **{"$select": "fecha,departamento,municipio,evento,personas"})
total = requests.get(URL, params={"$select": "count(*)"}, timeout=30).json()[0]["count"]
print(f"Descargadas {len(filas)} de {total} filas")
""")

nb.md(r"""
## 4. Cuando la red falla: tiempos de espera y reintentos

En una descarga larga, algo fallará tarde o temprano: un corte de red, un `503` mientras el servidor se reinicia, un `429`. En lugar de escribir el bucle de reintentos a mano, `requests` permite montar en una **sesión** la política de reintentos de `urllib3`. La sesión además reutiliza la conexión, lo que hace más rápidas las peticiones seguidas al mismo servidor.

Sobre la identificación: muchos servidores piden un encabezado `User-Agent` que diga qué programa consulta. Use un nombre genérico del proyecto; no hace falta poner datos personales.
""")

nb.code(r"""
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def sesion_robusta(reintentos=5):
    politica = Retry(
        total=reintentos,
        backoff_factor=1,                         # espera 1, 2, 4, 8… segundos entre intentos
        status_forcelist=[429, 500, 502, 503, 504],
        respect_retry_after_header=True,          # si el servidor dice cuánto esperar, se le hace caso
        allowed_methods=["GET"],
    )
    s = requests.Session()
    s.mount("https://", HTTPAdapter(max_retries=politica))
    s.headers["User-Agent"] = "libro-ciencia-datos/1.0 (cuaderno educativo)"
    return s

http = sesion_robusta()
print(http.get(URL, params={"$select": "count(*)"}, timeout=30).json())
""")

nb.md(r"""
## 5. Otra API: datos meteorológicos de Open-Meteo

Cada API tiene su forma, y la documentación es la primera lectura. [Open-Meteo](https://open-meteo.com) ofrece datos meteorológicos históricos sin clave, entre ellos el reanálisis **ERA5** de Copernicus. Su respuesta JSON trae las series como listas paralelas dentro de `daily`, que pandas convierte en tabla directamente.

Pedimos explícitamente el modelo `era5`: la opción por defecto mezcla modelos de distinta resolución y puede producir saltos en las series largas.
""")

nb.code(r"""
datos = http.get("https://archive-api.open-meteo.com/v1/archive", timeout=60, params={
    "latitude": 8.75, "longitude": -75.88,                  # Montería
    "start_date": "2025-01-01", "end_date": "2025-12-31",
    "daily": "precipitation_sum,temperature_2m_max",
    "timezone": "America/Bogota", "models": "era5",
}).json()

print(datos.keys())
print(datos["daily_units"])
clima = pd.DataFrame(datos["daily"]).assign(time=lambda d: pd.to_datetime(d["time"]))
mensual = clima.set_index("time").resample("MS").agg({"precipitation_sum": "sum", "temperature_2m_max": "mean"}).round(1)
mensual.index = mensual.index.strftime("%Y-%m")
mensual.T
""")

nb.md(r"""
## 6. Archivos: descargar una vez y dejar constancia

Al descargar un archivo conviene hacer tres cosas:

1. **Caché**: si el archivo ya está, no volver a descargarlo. Ahorra tiempo y carga al servidor.
2. **Huella SHA-256**: un código calculado a partir del contenido. Si un solo byte cambia, la huella cambia: así se sabe si la fuente se actualizó.
3. **Registro de procedencia**: de dónde vino, cuándo, cuánto pesa, con qué licencia. Se guarda junto a los datos.

Lo aplicamos al **Índice Oceánico de El Niño** (ONI) de la NOAA, un archivo de texto con columnas separadas por espacios.
""")

nb.code(r"""
import hashlib, json, datetime
from pathlib import Path

def descargar(url, destino, licencia=""):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists():
        with http.get(url, timeout=120, stream=True) as r:       # stream: escribe por partes, sin cargar todo en memoria
            r.raise_for_status()
            with open(destino, "wb") as f:
                for trozo in r.iter_content(chunk_size=1 << 16):
                    f.write(trozo)
    huella = hashlib.sha256(destino.read_bytes()).hexdigest()
    registro = {"archivo": destino.name, "url": url, "descargado": datetime.date.today().isoformat(),
                "bytes": destino.stat().st_size, "sha256": huella, "licencia": licencia}
    with open(destino.parent / "procedencia.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return destino, registro

ruta, reg = descargar("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", "datos/oni.txt",
                      licencia="Dominio público (gobierno de EE. UU.)")
print(json.dumps({**reg, "sha256": reg["sha256"][:16] + "…"}, indent=2))
""")

nb.code(r"""
oni = pd.read_csv(ruta, sep=r"\s+")             # columnas separadas por uno o más espacios
print(oni.tail(4))
print("Temporadas con El Niño fuerte (ANOM ≥ 1.5):", (oni["ANOM"] >= 1.5).sum(), "de", len(oni))
""")

nb.md(r"""
## 7. Páginas web: *scraping* con cuidado

Cuando no hay API ni archivo, se puede extraer la información del HTML de una página. Antes de hacerlo, tres revisiones:

1. **`robots.txt`**: el archivo donde el sitio indica qué partes pueden recorrer los programas automáticos. No es una ley, pero es la regla de cortesía básica.
2. **Las condiciones de uso y la licencia** de los contenidos.
3. **La carga**: una página a la vez, con pausas, y guardando lo descargado para no repetir.

Probemos con el artículo *Departamentos de Colombia* de Wikipedia, que tiene licencia CC BY-SA 4.0.
""")

nb.code(r"""
import urllib.robotparser

pagina = "https://es.wikipedia.org/wiki/Departamentos_de_Colombia"
robots = urllib.robotparser.RobotFileParser()
robots.parse(http.get("https://es.wikipedia.org/robots.txt", timeout=30).text.splitlines())

agente = http.headers["User-Agent"]
print("¿Se permite leer el artículo?   ", robots.can_fetch(agente, pagina))
print("¿Y la página de búsqueda interna?", robots.can_fetch(agente, "https://es.wikipedia.org/w/index.php?search=riesgo"))
""")

nb.md(r"""
`pandas.read_html` encuentra todas las tablas (`<table>`) de un HTML y las convierte en `DataFrame`. Las páginas cambian, así que además de la fecha guardamos el **número de revisión** del artículo, que Wikipedia incluye en el código de la página: con él se puede volver exactamente a la versión usada.
""")

nb.code(r"""
import io, re

html = http.get(pagina, timeout=60).text
revision = re.search(r'"wgRevisionId":(\d+)', html).group(1)
tablas = pd.read_html(io.StringIO(html))
print(len(tablas), "tablas · revisión", revision)
print(f"Versión fija: https://es.wikipedia.org/w/index.php?oldid={revision}")

deptos = next(t for t in tablas if "Capital" in t.columns)
deptos.head(3)
""")

nb.md(r"""
La tabla llega con los problemas típicos del *scraping*: notas al pie pegadas a los nombres de columna (`Población (hab)[4]`) y números escritos como texto con separadores. La limpieza a fondo es el tema del cuaderno 06; aquí basta con lo mínimo. Observe también que la suma de municipios de la página no tiene por qué coincidir con las 1 122 entradas del DIVIPOLA: lo que se extrae de una página hay que contrastarlo con la fuente oficial.
""")

nb.code(r"""
def a_numero(serie):
    # "1 234 567,8" o "1.234.567" → 1234567.8 (quita espacios, separadores de miles y notas)
    texto = serie.astype(str).str.replace(r"\[.*?\]", "", regex=True).str.replace(r"[\s .]", "", regex=True)
    return pd.to_numeric(texto.str.replace(",", "."), errors="coerce")

deptos.columns = [re.sub(r"\[.*?\]", "", str(c)).strip() for c in deptos.columns]
limpia = deptos[["Departamento", "Capital", "Municipios", "Superficie (km²)", "Población (hab)"]].copy()
for c in ["Municipios", "Superficie (km²)", "Población (hab)"]:
    limpia[c] = a_numero(limpia[c])
limpia = limpia[limpia["Departamento"] != "Colombia"]          # la última fila es el total nacional
limpia = limpia.dropna(subset=["Población (hab)"]).sort_values("Población (hab)", ascending=False)
print(len(limpia), "filas; municipios según la página:", int(limpia["Municipios"].sum()))
limpia.head(5)
""")

nb.md(r"""
Para páginas sin tablas se usa **BeautifulSoup**, que recorre el HTML como un árbol (el mismo árbol del cuaderno 02) y busca elementos por etiqueta, clase o atributo:
""")

nb.code(r"""
from bs4 import BeautifulSoup

sopa = BeautifulSoup(html, "lxml")
print("Título:", sopa.find("h1").get_text(strip=True))
secciones = [h.get_text(strip=True) for h in sopa.select("div.mw-heading2 h2")]
print("Secciones:", secciones[:8])
# Enlace al artículo de cada capital: tercera celda (td) de cada fila de la tabla de departamentos
tabla = next(t for t in sopa.select("table.wikitable") if "Capital" in t.get_text())
capitales = {}
for fila in tabla.select("tr"):
    celdas = fila.find_all("td")
    if len(celdas) > 2 and celdas[2].a:
        capitales[celdas[2].get_text(strip=True)] = celdas[2].a["href"]
print(len(capitales), "capitales con enlace; por ejemplo:", list(capitales.items())[:2])
""")

nb.md(r"""
## 8. Límites legales y éticos

Que un dato sea visible en internet no significa que se pueda recopilar y usar para cualquier fin. Antes de un proyecto de recopilación, revise:

| Pregunta | Dónde mirar |
| --- | --- |
| ¿Qué licencia tienen los datos? ¿Exige citar o compartir igual? | la página del conjunto (CC BY 4.0, CC BY-SA, dominio público…) |
| ¿Las condiciones de uso permiten el acceso automático? | términos del sitio y `robots.txt` |
| ¿Hay **datos personales**? | En Colombia, la Ley 1581 de 2012 regula su tratamiento: necesitan autorización y una finalidad. Mejor trabajar con datos agregados o anonimizados. |
| ¿Mi programa sobrecarga el servidor? | pausas entre peticiones, caché, horarios de poca carga, preferir la API |
| ¿Puede otra persona repetir la descarga? | parámetros en el código, fechas, versiones y huellas registradas |

## 9. Ejercicios
""")

nb.ejercicio(1, r"""
Con una sola petición a la API de emergencias (sin descargar las filas), obtenga los **cinco municipios con más reportes de movimiento en masa** en 2025, con su departamento y el número de reportes. Use `$select`, `$where`, `$group`, `$order` y `$limit`.
""")
nb.solucion(r"""
top = http.get(URL, timeout=60, params={
    "$select": "municipio, departamento, count(*) AS reportes",
    "$where": "evento = 'MOVIMIENTO EN MASA'",
    "$group": "municipio, departamento",
    "$order": "reportes DESC",
    "$limit": 5,
}).json()
pd.DataFrame(top)
""")

nb.ejercicio(2, r"""
Use `descargar_todo` para traer el DIVIPOLA completo (`https://www.datos.gov.co/resource/gdxc-w37w.json`) en páginas de **300** filas. ¿Cuántas peticiones hicieron falta? Compruebe que no hay códigos `cod_mpio` repetidos.
""")
nb.solucion(r"""
mpios = descargar_todo("https://www.datos.gov.co/resource/gdxc-w37w.json", limite=300)
codigos = [m["cod_mpio"] for m in mpios]
print(len(mpios), "municipios ·", len(set(codigos)), "códigos distintos")
""")

nb.ejercicio(3, r"""
Descargue de Open-Meteo la precipitación diaria de 2025 en **Quibdó** (latitud 5,69; longitud −76,66) y compare el total anual con el de Montería. ¿Cuántas veces más llovió? Use el mismo modelo `era5`.
""")
nb.solucion(r"""
def lluvia_anual(lat, lon):
    d = http.get("https://archive-api.open-meteo.com/v1/archive", timeout=60, params={
        "latitude": lat, "longitude": lon, "start_date": "2025-01-01", "end_date": "2025-12-31",
        "daily": "precipitation_sum", "timezone": "America/Bogota", "models": "era5"}).json()
    return sum(v for v in d["daily"]["precipitation_sum"] if v is not None)

quibdo, monteria = lluvia_anual(5.69, -76.66), lluvia_anual(8.75, -75.88)
print(f"Quibdó: {quibdo:,.0f} mm · Montería: {monteria:,.0f} mm · razón: {quibdo / monteria:.1f}")
""")

nb.md(r"""
ERA5 tiene una resolución de unos 30 km y suele subestimar la lluvia de lugares muy lluviosos como Quibdó, donde las estaciones del IDEAM registran más de 7 000 mm al año. Comparar con observaciones es parte de recopilar bien.

## Resumen

| Fuente | Herramienta | Cuidado clave |
| --- | --- | --- |
| API | `requests.get(url, params=…, timeout=…)` | leer la documentación; filtrar en el servidor; paginar con orden fijo |
| fallas y límites | `Session` + `Retry(backoff_factor=…)` | reintentar solo errores transitorios (429, 5xx) |
| archivos | descarga por partes (`stream=True`) | caché, huella SHA-256 y registro de procedencia |
| páginas web | `pd.read_html`, BeautifulSoup | `robots.txt`, licencia, pausas, versión fija |

En el siguiente cuaderno, **Limpieza de datos**, se tratan los problemas que ya aparecieron aquí: números como texto, nombres con y sin tildes, notas pegadas y registros dudosos.

## Fuentes

- Reitz, K. y colaboradores. *Requests: HTTP for Humans*. <https://requests.readthedocs.io/>
- Tyler Technologies. *Socrata Developer Portal: SoQL queries*. <https://dev.socrata.com/docs/queries/>
- Open-Meteo. *Historical Weather API*. <https://open-meteo.com/en/docs/historical-weather-api>
- Hersbach, H. et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*, 146(730), 1999–2049. <https://doi.org/10.1002/qj.3803>
- NOAA Climate Prediction Center. *Oceanic Niño Index*. <https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt>
- Mitchell, R. (2018). *Web Scraping with Python* (2.ª ed.). O'Reilly.
- Congreso de Colombia. (2012). *Ley Estatutaria 1581 de 2012, por la cual se dictan disposiciones generales para la protección de datos personales*.
- Wikipedia. *Departamentos de Colombia* (CC BY-SA 4.0). <https://es.wikipedia.org/wiki/Departamentos_de_Colombia>
""")

if __name__ == "__main__":
    guardar(nb)
