from comun import Cuaderno, ayuda_colab, interactivo, guardar, bash, CARGAR_UNGRD

nb = Cuaderno("fundamentos/09-almacenamiento-datos.ipynb", "Almacenamiento de datos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- comparar CSV, JSON, Parquet y Feather en tamaño, velocidad y fidelidad de tipos;
- explicar la diferencia entre almacenamiento por filas y por columnas, y por qué importa;
- usar compresión y particiones para leer solo lo necesario;
- elegir entre SQLite, DuckDB y PostgreSQL según el uso;
- distinguir un lago de datos, un almacén de datos y un *lakehouse*;
- proteger y versionar los datos: la regla 3-2-1 y DVC.
:::

Guardar datos parece trivial: `df.to_csv()` y listo. Pero la elección del formato y del motor decide cuánto ocupa el archivo, cuánto tarda en leerse, si los tipos sobreviven al viaje y si otras personas pueden consultarlo a la vez. Con unos miles de filas no se nota; con millones, la diferencia es de minutos contra segundos, o de gigabytes contra megabytes.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Los datos de prueba

Usamos los reportes de emergencias 2019–2025 (unos 50 000) y, para que las diferencias se noten, los replicamos hasta un millón de filas. Es un truco de laboratorio: los tamaños y tiempos crecen igual con datos reales.
""")

nb.code(CARGAR_UNGRD + r"""
import time, os
from pathlib import Path
import numpy as np
import pandas as pd

e = ungrd.cargar_emergencias()[["fecha", "departamento", "municipio", "evento", "muertos", "personas", "familias", "hectareas"]]
e = e.astype({"departamento": "category", "municipio": "category", "evento": "category"})
grande = pd.concat([e] * (1_000_000 // len(e) + 1), ignore_index=True).iloc[:1_000_000]

carpeta = Path("almacen"); carpeta.mkdir(exist_ok=True)
print(f"{len(grande):,} filas · {grande.memory_usage(deep=True).sum() / 1e6:.0f} MB en memoria")
grande.dtypes.to_frame("tipo").T
""")

nb.md(r"""
## 2. Formatos de archivo: la comparación

| Formato | Tipo | Ventaja | Desventaja |
| --- | --- | --- | --- |
| **CSV** | texto, por filas | universal, legible por personas | grande, lento, pierde los tipos |
| **JSON** | texto, anidado | ideal para APIs y estructuras jerárquicas | aún más grande que CSV |
| **Parquet** | binario, por columnas | pequeño, rápido, conserva tipos, estándar del análisis | no se lee a ojo |
| **Feather** (Arrow) | binario, por columnas | lectura casi instantánea | pensado para intercambio rápido, no para archivar |

Midamos los cuatro con el mismo millón de filas:
""")

nb.code(r"""
def medir(nombre, escribir, leer, archivo):
    t0 = time.perf_counter(); escribir(archivo); t_esc = time.perf_counter() - t0
    t0 = time.perf_counter(); df = leer(archivo); t_lec = time.perf_counter() - t0
    return {"formato": nombre, "MB": os.path.getsize(archivo) / 1e6, "escribir (s)": t_esc, "leer (s)": t_lec,
            "fecha conserva tipo": str(df["fecha"].dtype).startswith("datetime"),
            "evento conserva tipo": str(df["evento"].dtype) == "category"}

resultados = pd.DataFrame([
    medir("CSV", lambda f: grande.to_csv(f, index=False), pd.read_csv, carpeta / "e.csv"),
    medir("CSV gzip", lambda f: grande.to_csv(f, index=False), pd.read_csv, carpeta / "e.csv.gz"),
    medir("JSON líneas", lambda f: grande.to_json(f, orient="records", lines=True, date_format="iso"),
          lambda f: pd.read_json(f, lines=True), carpeta / "e.jsonl"),
    medir("Parquet", lambda f: grande.to_parquet(f, index=False), pd.read_parquet, carpeta / "e.parquet"),
    medir("Feather", lambda f: grande.to_feather(f), pd.read_feather, carpeta / "e.feather"),
]).set_index("formato")
resultados.round(2)
""")

nb.md(r"""
Tres lecciones:

1. **Parquet ocupa una fracción del CSV** y se lee mucho más rápido.
2. **CSV y JSON pierden los tipos**: la fecha vuelve como texto y las categorías como texto suelto. Cada lectura hay que volver a convertir, y es fácil equivocarse (¿`01/02/2025` es enero o febrero?).
3. **Comprimir un CSV** con gzip reduce el tamaño pero no la lentitud, porque hay que descomprimir y volver a interpretar todo el texto.

Por eso la recomendación habitual es: **CSV para intercambiar con personas, Parquet para trabajar y archivar**.

## 3. Por filas o por columnas

¿Por qué Parquet es tan eficiente? Porque guarda la tabla **columna por columna**. Pruébelo con tres consultas típicas:
""")

interactivo(nb, "filas-columnas")

nb.md(r"""
Las consultas analíticas (sumas, promedios, conteos por grupo) tocan pocas columnas de muchas filas: ahí gana el formato por columnas. Las transacciones (leer o actualizar *un* registro completo, como en una aplicación web) favorecen el formato por filas. Además, cada columna tiene un solo tipo y valores que se repiten mucho, así que se comprime muy bien.

Parquet aprovecha esto: si solo pide dos columnas, lee solo esas dos del disco.
""")

nb.code(r"""
t0 = time.perf_counter(); pd.read_parquet(carpeta / "e.parquet"); todas = time.perf_counter() - t0
t0 = time.perf_counter(); pd.read_parquet(carpeta / "e.parquet", columns=["evento", "personas"]); dos = time.perf_counter() - t0
t0 = time.perf_counter(); pd.read_csv(carpeta / "e.csv", usecols=["evento", "personas"]); csv_dos = time.perf_counter() - t0
print(f"Parquet, 8 columnas: {todas:.2f} s · Parquet, 2 columnas: {dos:.2f} s · CSV, 2 columnas: {csv_dos:.2f} s")
""")

nb.md(r"""
Con CSV, aunque pida dos columnas, el lector igual recorre cada línea completa para encontrar las comas.

## 4. Compresión

Parquet admite varios códecs. Es un intercambio entre tamaño y velocidad:
""")

nb.code(r"""
filas = []
for codec in ["none", "snappy", "gzip", "zstd"]:
    f = carpeta / f"e_{codec}.parquet"
    t0 = time.perf_counter(); grande.to_parquet(f, compression=None if codec == "none" else codec, index=False)
    esc = time.perf_counter() - t0
    t0 = time.perf_counter(); pd.read_parquet(f); lec = time.perf_counter() - t0
    filas.append({"códec": codec, "MB": os.path.getsize(f) / 1e6, "escribir (s)": esc, "leer (s)": lec})
pd.DataFrame(filas).set_index("códec").round(2)
""")

nb.md(r"""
`snappy` (el predeterminado) es rápido con buena compresión; `zstd` suele comprimir más con poca pérdida de velocidad y es una buena elección para archivar.

## 5. Particiones: carpetas que el motor sabe saltar

Si los datos se consultan casi siempre por año o por departamento, se pueden **particionar**: una carpeta por valor. Un filtro por año lee solo la carpeta de ese año.
""")

nb.code(r"""
import shutil

part = carpeta / "particionado"
shutil.rmtree(part, ignore_errors=True)
e.assign(anio=e["fecha"].dt.year).to_parquet(part, partition_cols=["anio"], index=False)
for d in sorted(part.iterdir()):
    archivos = list(d.glob("*.parquet"))
    print(f"{d.name:10} {len(archivos)} archivo(s), {sum(a.stat().st_size for a in archivos) / 1e3:7.0f} kB")

solo_2024 = pd.read_parquet(part, filters=[("anio", "==", 2024)])
print(f"\nFiltro anio == 2024: {len(solo_2024):,} filas leídas de {len(e):,}")
""")

nb.md(r"""
:::{tip} No particione de más
Cada partición es al menos un archivo. Particionar por municipio (más de mil carpetas con archivos diminutos) hace todo **más lento**. Una regla práctica: particiones de decenas o cientos de megabytes, por la columna que más se usa para filtrar.
:::

## 6. Motores de bases de datos

Un archivo guarda datos; un **motor de bases de datos** además permite consultarlos con SQL, garantizar reglas (llaves, tipos) y, en algunos casos, atender a muchos usuarios a la vez.

| Motor | Modelo | Formato interno | Úselo para |
| --- | --- | --- | --- |
| **SQLite** | archivo único, sin servidor | por filas | aplicaciones, móviles, datos de un solo usuario |
| **DuckDB** | archivo único, sin servidor | por columnas | análisis local, consultas sobre Parquet y CSV |
| **PostgreSQL** | servidor | por filas | sistemas con muchos usuarios que escriben a la vez; PostGIS para datos geográficos |

Comparemos SQLite y DuckDB con una consulta analítica típica sobre el millón de filas:
""")

nb.code(r"""
import sqlite3, duckdb

consulta = "SELECT evento, COUNT(*) AS n, CAST(SUM(personas) AS BIGINT) AS personas FROM emergencias GROUP BY evento ORDER BY personas DESC LIMIT 5"
plano = grande.astype({"departamento": str, "municipio": str, "evento": str})

with sqlite3.connect(carpeta / "grd.sqlite") as con:
    plano.to_sql("emergencias", con, if_exists="replace", index=False)
    t0 = time.perf_counter(); r_sqlite = pd.read_sql(consulta, con); t_sqlite = time.perf_counter() - t0

con = duckdb.connect(str(carpeta / "grd.duckdb"))
con.execute("CREATE OR REPLACE TABLE emergencias AS SELECT * FROM plano")
t0 = time.perf_counter(); r_duck = con.sql(consulta).df(); t_duck = time.perf_counter() - t0

iguales = (r_sqlite.astype(str).values == r_duck.astype(str).values).all()
print(f"SQLite: {t_sqlite:.3f} s · DuckDB: {t_duck:.3f} s · ¿mismo resultado? {iguales}")
print(f"Tamaño en disco: SQLite {os.path.getsize(carpeta / 'grd.sqlite') / 1e6:.0f} MB · "
      f"DuckDB {os.path.getsize(carpeta / 'grd.duckdb') / 1e6:.0f} MB")
r_duck
""")

nb.md(r"""
DuckDB, además, consulta archivos Parquet **sin importarlos**: el archivo es la base de datos.
""")

nb.code(r"""
ruta = (carpeta / "particionado" / "**" / "*.parquet").as_posix()
con.sql(f'''
    SELECT anio, COUNT(*) AS reportes, CAST(SUM(personas) AS BIGINT) AS personas
    FROM read_parquet('{ruta}', hive_partitioning = true)
    GROUP BY anio ORDER BY anio
''').df().set_index("anio").astype(int).T
""")

nb.md(r"""
## 7. Lago, almacén y *lakehouse*

En las organizaciones, el almacenamiento se organiza en arquitecturas más grandes:

- **Almacén de datos** (*data warehouse*): datos ya limpios y estructurados en tablas, con esquema definido de antemano, listos para informes. Ejemplos: BigQuery, Snowflake, Redshift o un PostgreSQL bien diseñado.
- **Lago de datos** (*data lake*): todo en bruto, en cualquier formato (CSV, JSON, imágenes, PDF), en un **almacenamiento de objetos** barato (Amazon S3, Google Cloud Storage, Azure Blob). El esquema se decide al leer. Corre el riesgo de volverse un «pantano» si nadie documenta lo que hay.
- **Lakehouse**: archivos Parquet en el lago, con una capa de tablas encima (Delta Lake, Apache Iceberg) que agrega transacciones, versiones y esquema. Une el bajo costo del lago con el orden del almacén.

El pipeline ELT del cuaderno 08 era un lakehouse en miniatura: Parquet crudo en una carpeta y DuckDB encima con capas crudo → limpio → resumen.

El almacenamiento de objetos se usa con rutas tipo URL (`s3://…`, `gs://…`, `https://…`). DuckDB y pandas leen directamente de él, sin descargar antes el archivo; por ejemplo, este archivo de datos diarios de Open-Meteo que el libro publica en GitHub:
""")

nb.code(r"""
url = "https://raw.githubusercontent.com/mromerot/data.science/main/python/datos/open_meteo_diario.csv.gz"
try:
    print("Columnas:", con.sql(f"SELECT * FROM read_csv_auto('{url}')").columns)
    print("Filas:", con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{url}')").fetchone()[0])
except Exception as err:       # sin internet o sin la extensión httpfs
    print("No se pudo leer el archivo remoto:", type(err).__name__)
con.close()
""")

nb.md(r"""
## 8. Proteger y versionar los datos

**Respaldos: la regla 3-2-1.** Tres copias de los datos, en dos medios distintos, una de ellas fuera del lugar (otra sede o la nube). Un disco que falla, un `rm` equivocado o un *ransomware* no deberían costar el proyecto.

**Versiones de datos.** Git versiona bien el código, pero no archivos de cientos de megabytes. **DVC** (*Data Version Control*) guarda en Git un pequeño archivo con la huella de los datos, y los datos mismos en un almacenamiento aparte (una carpeta, Google Drive, S3). Así cada versión del código queda ligada a la versión exacta de los datos:

```bash
pip install dvc
dvc init
dvc add datos/emergencias.parquet          # crea datos/emergencias.parquet.dvc
git add datos/emergencias.parquet.dvc datos/.gitignore
git commit -m "Datos de emergencias 2019-2025"
dvc remote add -d respaldo /ruta/al/disco/externo
dvc push                                     # sube los datos al almacenamiento
# … meses después, en otro computador:
git clone … && dvc pull                      # recupera los datos de esa versión
```

**Metadatos.** Un conjunto de datos sin documentación se vuelve inútil. Junto a cada archivo vale la pena guardar: fuente y fecha de descarga, descripción de columnas y unidades, licencia, y la huella SHA-256 (como en el cuaderno 05).

## 9. Guía de decisión

| Situación | Elección |
| --- | --- |
| Compartir una tabla con alguien que usa Excel | CSV (UTF-8) |
| Guardar resultados intermedios de un análisis | Parquet |
| Pasar un DataFrame entre Python y R rápidamente | Feather / Arrow |
| Consultar con SQL archivos grandes en mi computador | DuckDB |
| Una aplicación pequeña con datos de un usuario | SQLite |
| Un sistema con muchos usuarios escribiendo a la vez | PostgreSQL |
| Datos geográficos en un servidor | PostgreSQL + PostGIS |
| Archivos masivos de una organización | almacenamiento de objetos + Parquet (lakehouse) |

## 10. Ejercicios
""")

nb.ejercicio(1, r"""
Guarde `e` (los datos reales, sin replicar) en Parquet particionado por **evento** en lugar de por año. ¿Cuántas carpetas genera? ¿Cuál es la más pequeña? ¿Le parece una buena partición?
""")
nb.solucion(r"""
p_ev = carpeta / "por_evento"
shutil.rmtree(p_ev, ignore_errors=True)
e.assign(evento=e["evento"].astype(str)).to_parquet(p_ev, partition_cols=["evento"], index=False)
tamanos = {d.name: sum(a.stat().st_size for a in d.glob("*.parquet")) for d in p_ev.iterdir()}
print(len(tamanos), "carpetas · la más pequeña:", min(tamanos, key=tamanos.get), f"({min(tamanos.values())} bytes)")
# Muchas carpetas con archivos de pocos kB: demasiado fina para este volumen de datos.
""")

nb.ejercicio(2, r"""
Escriba `grande` en CSV con `float_format="%.0f"` y compárelo con el CSV original: ¿cambia el tamaño? Luego lea el Parquet y el CSV, y compruebe con `.equals()` si `personas` sale idéntica en ambos.
""")
nb.solucion(r"""
grande.to_csv(carpeta / "e_f.csv", index=False, float_format="%.0f")
print(f"CSV normal: {os.path.getsize(carpeta / 'e.csv') / 1e6:.1f} MB · con float_format: {os.path.getsize(carpeta / 'e_f.csv') / 1e6:.1f} MB")
a = pd.read_parquet(carpeta / "e.parquet")["personas"]
b = pd.read_csv(carpeta / "e.csv")["personas"]
print("¿personas idéntica?", a.equals(b), "· tipos:", a.dtype, "vs", b.dtype)
""")

nb.ejercicio(3, r"""
Con DuckDB, sin cargar nada en pandas, calcule desde la carpeta `almacen/particionado` (los datos reales, no los replicados) el número de incendios forestales por año. Pista: `read_parquet` con `hive_partitioning = true` y `WHERE evento = 'INCENDIO FORESTAL'`.
""")
nb.solucion(r"""
duckdb.sql(f'''
    SELECT anio, COUNT(*) AS incendios
    FROM read_parquet('{(carpeta / "particionado" / "**" / "*.parquet").as_posix()}', hive_partitioning = true)
    WHERE evento = 'INCENDIO FORESTAL'
    GROUP BY anio ORDER BY anio''').df().set_index("anio").T
""")

nb.code(r"""
# Limpieza: los archivos de prueba ocupan espacio
shutil.rmtree(carpeta, ignore_errors=True)
""")

nb.md(r"""
## Resumen

| Concepto | Idea clave |
| --- | --- |
| CSV | universal pero grande, lento y sin tipos |
| Parquet | por columnas, comprimido, con tipos: el estándar del análisis |
| filas frente a columnas | transacciones frente a análisis |
| compresión | snappy rápido, zstd compacto |
| particiones | carpetas por la columna de filtro; ni muy finas ni muy gruesas |
| SQLite / DuckDB / PostgreSQL | aplicación local / análisis local / servidor multiusuario |
| lago, almacén, lakehouse | crudo barato / limpio estructurado / ambos |
| 3-2-1 y DVC | respaldos y versiones de los datos |

En el último cuaderno, **Ingeniería de características**, se usan estos datos para construir las variables que alimentan un modelo.

## Fuentes

- Apache Software Foundation. *Apache Parquet documentation*. <https://parquet.apache.org/docs/>
- Raasveldt, M. y Mühleisen, H. (2019). DuckDB: an Embeddable Analytical Database. *Proceedings of SIGMOD 2019*. <https://doi.org/10.1145/3299869.3320212>
- Abadi, D., Madden, S. y Hachem, N. (2008). Column-stores vs. row-stores: how different are they really? *Proceedings of SIGMOD 2008*. <https://doi.org/10.1145/1376616.1376712>
- Armbrust, M. et al. (2021). Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics. *CIDR 2021*.
- Iterative. *DVC documentation*. <https://dvc.org/doc>
- UNGRD. *Emergencias UNGRD*. datos.gov.co.
""")

if __name__ == "__main__":
    guardar(nb)
