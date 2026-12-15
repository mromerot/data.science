from comun import Cuaderno, ayuda_colab, interactivo, guardar

nb = Cuaderno("fundamentos/08-pipelines-etl-elt.ipynb", "Pipelines ETL y ELT")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- distinguir los enfoques ETL y ELT, y elegir uno según el caso;
- escribir un *pipeline* con etapas separadas (extraer, transformar, cargar), registro de eventos y validaciones;
- hacerlo **idempotente**: correrlo dos veces deja el mismo resultado;
- hacer **cargas incrementales** con una marca de agua, en lugar de descargar todo cada vez;
- transformar dentro de la base de datos con SQL (ELT) usando DuckDB;
- programar la ejecución con `cron` o GitHub Actions, y saber cuándo hace falta un orquestador.
:::

Los cuadernos 05 y 06 descargaron y limpiaron datos a mano, celda por celda. Un **pipeline de datos** convierte ese trabajo en un proceso automático que corre solo, por ejemplo cada noche, y mantiene al día una base de datos lista para analizar.

Hay dos formas clásicas de ordenarlo:

- **ETL** (*Extract, Transform, Load*): se extraen los datos, se transforman (limpian, validan, unen) en un programa aparte, y solo el resultado limpio se carga en el almacén.
- **ELT** (*Extract, Load, Transform*): se extraen y se cargan **crudos** en el almacén, y la transformación se hace allí mismo, con SQL. Se popularizó con los almacenes en la nube (BigQuery, Snowflake) y con DuckDB, que transforman rápido grandes volúmenes.

Ejecute los dos flujos y la carga incremental:
""")

ayuda_colab(nb)
interactivo(nb, "etl-elt")

nb.md(r"""
| | ETL | ELT |
| --- | --- | --- |
| Dónde se transforma | en Python (u otra herramienta) antes de cargar | en el almacén, con SQL |
| Qué se guarda | solo lo limpio | lo crudo y, encima, vistas o tablas limpias |
| Si cambia una regla de limpieza | hay que volver a extraer | basta con volver a correr el SQL |
| Bueno para | volúmenes moderados, datos sensibles que no deben guardarse crudos | grandes volúmenes, exploración, auditoría |

Construiremos los dos con los reportes de emergencias de 2025.

## 1. La estructura de un pipeline

Un buen pipeline separa responsabilidades: cada etapa es una función que recibe y entrega datos, y puede probarse por separado. Lo que cambia entre ejecuciones (direcciones, rutas, fechas) va en una **configuración**, no dispersa en el código. Y todo lo que pasa queda en un **registro** (*log*) con fecha y hora.
""")

nb.code(r"""
import json, logging, hashlib, time, unicodedata
from pathlib import Path
import requests
import pandas as pd
import duckdb

CONFIG = {
    "url": "https://www.datos.gov.co/resource/2343-nuqp.json",
    "columnas": ["fecha", "departamento", "municipio", "evento", "personas", "familias", "hectareas"],
    "pagina": 2000,
    "carpeta_cruda": Path("etl/crudo"),
    "base": Path("etl/grd.duckdb"),
    "estado": Path("etl/estado.json"),        # aquí se guarda la marca de agua
}
CONFIG["carpeta_cruda"].mkdir(parents=True, exist_ok=True)
for viejo in [CONFIG["base"], CONFIG["estado"]]:   # empezar de cero cada vez que se ejecuta el cuaderno
    viejo.unlink(missing_ok=True)
for f in CONFIG["carpeta_cruda"].glob("*.parquet"):
    f.unlink()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S", force=True)
log = logging.getLogger("etl")
""")

nb.md(r"""
## 2. Extraer, con marca de agua

Descargar los 6 506 registros cada noche es un desperdicio si solo llegaron diez nuevos. La **carga incremental** pide solo lo posterior a la **marca de agua** (*watermark*): la fecha más reciente ya cargada, guardada en un archivo de estado. La primera vez no hay marca y se trae todo; para la demostración, la primera ejecución se detiene a mitad de año.

Lo extraído se guarda **crudo y sin tocar** en un archivo con la fecha de extracción en el nombre. Si algo sale mal después, se puede volver a transformar sin molestar a la API.
""")

nb.code(r"""
def leer_marca():
    p = CONFIG["estado"]
    return json.loads(p.read_text())["marca"] if p.exists() else None

def extraer(desde=None, hasta=None):
    condiciones = []
    if desde:
        condiciones.append(f"fecha > '{desde}'")
    if hasta:
        condiciones.append(f"fecha <= '{hasta}'")
    filas, offset = [], 0
    while True:
        params = {"$select": ",".join(CONFIG["columnas"]), "$order": "fecha, :id",
                  "$limit": CONFIG["pagina"], "$offset": offset}
        if condiciones:
            params["$where"] = " AND ".join(condiciones)
        r = requests.get(CONFIG["url"], params=params, timeout=120)
        r.raise_for_status()
        pagina = r.json()
        filas += pagina
        if len(pagina) < CONFIG["pagina"]:
            break
        offset += CONFIG["pagina"]
    crudo = pd.DataFrame(filas, columns=CONFIG["columnas"])
    if crudo.empty:                       # nada nuevo: no se escribe un archivo vacío
        log.info("Extraídas 0 filas (desde %s): no hay nada nuevo", desde)
        return crudo
    lote = len(list(CONFIG["carpeta_cruda"].glob("*.parquet"))) + 1
    destino = CONFIG["carpeta_cruda"] / f"emergencias_{time.strftime('%Y%m%d_%H%M%S')}_lote{lote:03d}.parquet"
    crudo.to_parquet(destino, index=False)
    log.info("Extraídas %d filas (desde %s) → %s", len(crudo), desde, destino.name)
    return crudo
""")

nb.md(r"""
## 3. Transformar y validar

La transformación reúne lo aprendido en el cuaderno 06. Dos detalles la vuelven apta para un proceso automático:

- **Un identificador estable** por registro. La fuente no trae uno, así que se calcula una huella (*hash*) del contenido crudo. Con él, cargar dos veces el mismo registro no lo duplica.
- **Validaciones que detienen el proceso** si algo grave falla. Es preferible un pipeline que se detiene y avisa a uno que carga basura en silencio.
""")

nb.code(r"""
EQUIVALENTES = {"INCENDIO DE COBERTURA VEGETAL": "INCENDIO FORESTAL", "ACTIVACION VOLCANICA": "ACTIVIDAD VOLCANICA"}

def normalizar(t):
    if pd.isna(t):
        return t
    t = "".join(c for c in unicodedata.normalize("NFKD", str(t)) if not unicodedata.combining(c))
    return " ".join(t.upper().split())

def transformar(crudo):
    d = crudo.copy()
    d["id"] = [hashlib.sha1("|".join(map(str, fila)).encode()).hexdigest()[:16]
               for fila in crudo.itertuples(index=False)]
    d["fecha"] = pd.to_datetime(d["fecha"], errors="coerce")
    for c in ["departamento", "municipio", "evento"]:
        d[c] = d[c].map(normalizar)
    d["evento"] = d["evento"].replace(EQUIVALENTES)
    for c in ["personas", "familias", "hectareas"]:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0).astype("int64")
    d = d.drop_duplicates("id")
    validar(d)
    log.info("Transformadas %d filas", len(d))
    return d[["id"] + CONFIG["columnas"]]

def validar(d):
    errores = []
    if d["fecha"].isna().any():
        errores.append(f"{d['fecha'].isna().sum()} fechas inválidas")
    if (d[["personas", "familias", "hectareas"]] < 0).any().any():
        errores.append("cifras negativas")
    if d["evento"].isna().mean() > 0.01:
        errores.append("más del 1 % sin evento")
    if errores:
        raise ValueError("Validación fallida: " + "; ".join(errores))
""")

nb.md(r"""
## 4. Cargar de forma idempotente

Una operación es **idempotente** si repetirla no cambia el resultado. Es la propiedad más importante de un pipeline: si se interrumpe o se corre dos veces, no debe duplicar datos. En SQL se logra con una **llave primaria** y `INSERT OR REPLACE` (*upsert*): si el `id` ya existe, se reemplaza; si no, se inserta.

Usamos **DuckDB** como almacén: un archivo, sin servidor, rápido para análisis.
""")

nb.code(r"""
def cargar(d):
    with duckdb.connect(str(CONFIG["base"])) as con:
        con.execute('''
            CREATE TABLE IF NOT EXISTS emergencias (
                id TEXT PRIMARY KEY, fecha TIMESTAMP, departamento TEXT, municipio TEXT,
                evento TEXT, personas BIGINT, familias BIGINT, hectareas BIGINT)''')
        con.register("lote", d)
        con.execute("INSERT OR REPLACE INTO emergencias SELECT * FROM lote")
        total = con.execute("SELECT COUNT(*) FROM emergencias").fetchone()[0]
    # La marca solo avanza: recargar un lote viejo no debe hacerla retroceder
    candidatas = [m for m in [leer_marca(), d["fecha"].max().strftime("%Y-%m-%dT%H:%M:%S") if len(d) else None] if m]
    nueva_marca = max(candidatas) if candidatas else None
    CONFIG["estado"].write_text(json.dumps({"marca": nueva_marca, "actualizado": time.strftime("%Y-%m-%d %H:%M")}))
    log.info("Cargadas %d filas · total en el almacén: %d · nueva marca: %s", len(d), total, nueva_marca)
    return total

def ejecutar_etl(hasta=None):
    inicio = time.perf_counter()
    marca = leer_marca()
    total = cargar(transformar(extraer(desde=marca, hasta=hasta)))
    log.info("Pipeline ETL terminado en %.1f s", time.perf_counter() - inicio)
    return total
""")

nb.md(r"""
Primera ejecución (simulamos que estamos a mitad de 2025), segunda ejecución (trae solo lo nuevo) y tercera (no hay nada nuevo: no cambia nada):
""")

nb.code(r"""
ejecutar_etl(hasta="2025-06-30T23:59:59")
""")

nb.code(r"""
ejecutar_etl()       # incremental: solo lo posterior a la marca de agua
""")

nb.code(r"""
ejecutar_etl()       # idempotente: nada nuevo, el total no cambia
""")

nb.md(r"""
¿Y si alguien vuelve a cargar un lote ya cargado, por error? Gracias a la llave primaria, el total sigue igual:
""")

nb.code(r"""
primer_lote = sorted(CONFIG["carpeta_cruda"].glob("*.parquet"))[0]
print("Total tras recargar el primer lote:", cargar(transformar(pd.read_parquet(primer_lote))))
""")

nb.md(r"""
## 5. La versión ELT: cargar crudo y transformar con SQL

En ELT, los archivos crudos se cargan tal cual y la limpieza se escribe como **vistas SQL** dentro del almacén. DuckDB lee directamente todos los Parquet de una carpeta con un comodín y trae funciones útiles para limpiar, como `strip_accents`. Si mañana cambia una regla, basta con redefinir la vista: los datos crudos siguen ahí.
""")

nb.code(r"""
con = duckdb.connect(str(CONFIG["base"]))
patron = (CONFIG["carpeta_cruda"] / "*.parquet").as_posix()

con.execute(f'''
CREATE OR REPLACE TABLE crudo_emergencias AS
SELECT *, filename AS archivo FROM read_parquet('{patron}', filename = true)
''')

con.execute('''
CREATE OR REPLACE VIEW emergencias_elt AS
SELECT DISTINCT
    CAST(fecha AS TIMESTAMP)                                         AS fecha,
    upper(trim(strip_accents(departamento)))                         AS departamento,
    upper(trim(strip_accents(municipio)))                            AS municipio,
    CASE upper(trim(strip_accents(evento)))
        WHEN 'INCENDIO DE COBERTURA VEGETAL' THEN 'INCENDIO FORESTAL'
        ELSE upper(trim(strip_accents(evento))) END                  AS evento,
    COALESCE(TRY_CAST(personas AS BIGINT), 0)                        AS personas,
    COALESCE(TRY_CAST(familias AS BIGINT), 0)                        AS familias,
    COALESCE(TRY_CAST(hectareas AS BIGINT), 0)                       AS hectareas
FROM crudo_emergencias
''')

print("Archivos crudos:", con.execute("SELECT COUNT(DISTINCT archivo) FROM crudo_emergencias").fetchone()[0])
print("Filas crudas:            ", con.execute("SELECT COUNT(*) FROM crudo_emergencias").fetchone()[0])
print("Filas en la vista limpia:", con.execute("SELECT COUNT(*) FROM emergencias_elt").fetchone()[0])
""")

nb.md(r"""
La tabla cruda conserva todo, incluso las filas que la fuente trae repetidas, y recuerda de qué archivo vino cada una (útil para auditar qué llegó y cuándo); la vista entrega una versión limpia y sin repetidos. Sobre ella se construyen tablas de resumen para tableros o modelos, como capas: **crudo → limpio → resumen** (en la jerga, *bronze → silver → gold*).
""")

nb.code(r"""
con.execute('''
CREATE OR REPLACE TABLE resumen_mensual AS
SELECT date_trunc('month', fecha) AS mes, evento, COUNT(*) AS reportes, SUM(personas) AS personas
FROM emergencias_elt
GROUP BY ALL
''')
con.sql('''
SELECT strftime(mes, '%Y-%m') AS mes, SUM(reportes) AS reportes,
       COALESCE(SUM(reportes) FILTER (WHERE evento = 'INCENDIO FORESTAL'), 0) AS incendios
FROM resumen_mensual GROUP BY mes ORDER BY mes
''').df().set_index("mes").astype(int).T
""")

nb.code(r"""
# ¿Coinciden ETL y ELT? Una comprobación entre caminos distintos es una buena prueba
etl = con.execute("SELECT evento, COUNT(*) n FROM emergencias GROUP BY evento").df().set_index("evento")["n"]
elt = con.execute("SELECT evento, COUNT(*) n FROM emergencias_elt GROUP BY evento").df().set_index("evento")["n"]
print("Totales ETL / ELT:", etl.sum(), "/", elt.sum(), "· ¿iguales por evento?", etl.sort_index().equals(elt.sort_index()))
con.close()
""")

nb.md(r"""
## 6. Programar la ejecución

Un pipeline no sirve si alguien tiene que acordarse de correrlo. Tres niveles, de menos a más:

**1. `cron`** (Linux y macOS): una línea en `crontab -e` lo corre a la hora indicada. Los cinco campos son minuto, hora, día del mes, mes y día de la semana:

```text
# Todos los días a las 2:30 a. m.
30 2 * * *  cd /ruta/al/proyecto && python pipeline.py >> etl/pipeline.log 2>&1
```

**2. GitHub Actions**: el repositorio corre el pipeline en la nube con un horario, sin computador propio encendido, y guarda el resultado:

```yaml
# .github/workflows/etl.yml
name: etl-emergencias
on:
  schedule:
    - cron: "30 7 * * *"      # 7:30 UTC = 2:30 a. m. en Colombia
  workflow_dispatch:           # permite correrlo a mano
jobs:
  etl:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: pip install -r requirements.txt
      - run: python pipeline.py
      - uses: actions/upload-artifact@v4
        with: {name: grd-duckdb, path: etl/grd.duckdb}
```

**3. Un orquestador** (Airflow, Prefect, Dagster): cuando hay muchas tareas con dependencias entre sí (primero DIVIPOLA, luego emergencias, luego el resumen), reintentos, alertas por correo y un tablero para ver qué falló. Para uno o dos pipelines, `cron` o Actions bastan.

## 7. Lista de comprobación

| Propiedad | Cómo se logró aquí |
| --- | --- |
| reproducible | configuración en un solo lugar; código, no pasos manuales |
| trazable | archivos crudos con fecha; `logging` con hora |
| incremental | marca de agua en `estado.json` |
| idempotente | `id` por huella + `INSERT OR REPLACE` |
| falla con ruido | `validar()` lanza una excepción |
| verificable | comparación ETL frente a ELT |

## 8. Ejercicios
""")

nb.ejercicio(1, r"""
Agregue a `validar` una regla: si el lote trae **más de 20 000 filas**, que se detenga con el mensaje «lote sospechosamente grande». ¿Por qué podría ser útil una regla así en una carga incremental?
""")
nb.solucion(r"""
validar_original = validar

def validar(d):
    if len(d) > 20_000:
        raise ValueError("Validación fallida: lote sospechosamente grande")
    validar_original(d)

try:
    validar(pd.concat([transformar(pd.read_parquet(primer_lote))] * 10))
except ValueError as err:
    print(err)
# En una carga incremental se esperan pocas filas; un lote enorme suele indicar que la marca de agua se perdió
# y se está descargando todo de nuevo, o que la fuente cambió.
validar = validar_original
""")

nb.ejercicio(2, r"""
En la vista ELT, agregue la columna `mes` (número del mes) y cree una vista `incendios_por_departamento` con el total de incendios forestales y de hectáreas por departamento, ordenada de mayor a menor.
""")
nb.solucion(r"""
with duckdb.connect(str(CONFIG["base"])) as con:
    con.execute('''
    CREATE OR REPLACE VIEW incendios_por_departamento AS
    SELECT departamento, COUNT(*) AS incendios, SUM(hectareas) AS hectareas
    FROM emergencias_elt
    WHERE evento = 'INCENDIO FORESTAL'
    GROUP BY departamento
    ORDER BY hectareas DESC''')
    print(con.sql("SELECT * FROM incendios_por_departamento LIMIT 5").df())
""")

nb.ejercicio(3, r"""
Escriba la línea de `cron` que correría el pipeline **los lunes a las 6:00 a. m.** y la expresión `cron` de GitHub Actions equivalente (recuerde que Actions usa la hora UTC y Colombia está en UTC−5).
""", inicio="# Escriba sus respuestas como comentarios\n")
nb.solucion(r"""
print("crontab:        0 6 * * 1  cd /ruta/al/proyecto && python pipeline.py")
print("GitHub Actions: cron: '0 11 * * 1'   # 11:00 UTC = 6:00 a. m. en Colombia")
""")

nb.md(r"""
## Resumen

| Concepto | En este cuaderno |
| --- | --- |
| ETL | `extraer()` → `transformar()` → `cargar()` en Python |
| ELT | Parquet crudo → `read_parquet` en DuckDB → vistas SQL |
| marca de agua | `estado.json` con la última fecha cargada |
| idempotencia | huella `id` + `INSERT OR REPLACE` |
| capas | crudo → limpio → resumen |
| programación | `cron`, GitHub Actions, orquestadores |

En el siguiente cuaderno, **Almacenamiento de datos**, se comparan los formatos y motores que aparecieron aquí: CSV, Parquet, SQLite y DuckDB.

## Fuentes

- Kimball, R. y Caserta, J. (2004). *The Data Warehouse ETL Toolkit*. Wiley.
- Reis, J. y Housley, M. (2022). *Fundamentals of Data Engineering*. O'Reilly.
- DuckDB Foundation. *DuckDB documentation: Parquet files, INSERT OR REPLACE, text functions*. <https://duckdb.org/docs/>
- GitHub. *Events that trigger workflows: schedule*. <https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows#schedule>
- UNGRD. *Emergencias UNGRD*. datos.gov.co, `2343-nuqp`.
""")

if __name__ == "__main__":
    guardar(nb)
