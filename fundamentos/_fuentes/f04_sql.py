from comun import Cuaderno, ayuda_colab, interactivo, guardar

nb = Cuaderno("fundamentos/04-sql.ipynb", "SQL: consultar bases de datos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- crear una base de datos SQLite con tablas relacionadas, llaves primarias y foráneas;
- consultar con `SELECT`, `WHERE`, `ORDER BY` y `LIMIT`, y resumir con `GROUP BY` y `HAVING`;
- explicar en qué orden ejecuta la base de datos las cláusulas de una consulta;
- unir tablas con `JOIN` y encontrar los registros que no casan;
- escribir subconsultas, expresiones `WITH` y funciones de ventana;
- acelerar consultas con índices, protegerse de la inyección de SQL y consultar un `DataFrame` con DuckDB.
:::

Una **base de datos relacional** guarda la información en **tablas**: cada fila es un registro y cada columna un atributo con un tipo fijo. Las tablas se relacionan mediante **llaves**: la **llave primaria** identifica cada fila sin repetirse (el código DIVIPOLA de un municipio) y la **llave foránea** apunta a la llave primaria de otra tabla (el código del departamento al que pertenece ese municipio).

**SQL** (*Structured Query Language*) es el lenguaje estándar para consultarlas desde 1986. Es **declarativo**: usted describe *qué* quiere y la base de datos decide *cómo* obtenerlo. El mismo SQL, con pequeñas diferencias, sirve en SQLite, PostgreSQL, MySQL, SQL Server, BigQuery o DuckDB.

Usaremos **SQLite**, que guarda toda la base en un solo archivo y viene incluido en Python (módulo `sqlite3`), y al final **DuckDB**, pensado para análisis.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Crear la base de datos

Descargamos tres insumos de datos.gov.co: las emergencias de 2025 (UNGRD) y los municipios y departamentos del DIVIPOLA (DANE).
""")

nb.code(r"""
import sqlite3
import requests
import pandas as pd

API = "https://www.datos.gov.co/resource/{}.json"
emerg = pd.DataFrame(requests.get(API.format("2343-nuqp"), timeout=120, params={
    "$limit": 10000,
    "$select": "fecha,departamento,municipio,evento,personas,familias,viv_destru,hectareas"}).json())
divipola = pd.DataFrame(requests.get(API.format("gdxc-w37w"), params={"$limit": 2000}, timeout=60).json())

# La API entrega todo como texto: convertir números y fechas
for c in ["personas", "familias", "viv_destru", "hectareas"]:
    emerg[c] = pd.to_numeric(emerg[c], errors="coerce").fillna(0).astype(int)
emerg["fecha"] = emerg["fecha"].str[:10]                   # "2025-01-01T00:00:00.000" → "2025-01-01"
for c in ["longitud", "latitud"]:
    divipola[c] = divipola[c].str.replace(",", ".").astype(float)

print(emerg.shape, divipola.shape)
""")

nb.md(r"""
Ahora definimos las tablas con `CREATE TABLE`. Cada columna lleva un tipo (`TEXT`, `INTEGER`, `REAL`) y se declaran las llaves. Escribir el esquema a mano, en lugar de dejar que pandas lo invente, documenta la estructura y permite que la base haga cumplir las reglas.
""")

nb.code(r"""
import os

if os.path.exists("grd.db"):
    os.remove("grd.db")
con = sqlite3.connect("grd.db")
con.execute("PRAGMA foreign_keys = ON")       # SQLite no revisa las llaves foráneas si no se le pide

con.executescript('''
CREATE TABLE departamentos (
    cod_dpto  TEXT PRIMARY KEY,
    nombre    TEXT NOT NULL
);
CREATE TABLE municipios (
    cod_mpio  TEXT PRIMARY KEY,
    cod_dpto  TEXT NOT NULL REFERENCES departamentos(cod_dpto),
    nombre    TEXT NOT NULL,
    tipo      TEXT,
    lon       REAL,
    lat       REAL
);
CREATE TABLE emergencias (
    id            INTEGER PRIMARY KEY,      -- se numera solo
    fecha         TEXT,
    departamento  TEXT,
    municipio     TEXT,
    evento        TEXT,
    personas      INTEGER,
    familias      INTEGER,
    viv_destru    INTEGER,
    hectareas     INTEGER
);
''')

deptos = divipola[["cod_dpto", "dpto"]].drop_duplicates()
con.executemany("INSERT INTO departamentos VALUES (?, ?)", deptos.itertuples(index=False))
con.executemany("INSERT INTO municipios VALUES (?, ?, ?, ?, ?, ?)",
                divipola[["cod_mpio", "cod_dpto", "nom_mpio", "tipo_municipio", "longitud", "latitud"]].itertuples(index=False))
emerg.to_sql("emergencias", con, if_exists="append", index=False)
con.commit()

def q(sql, params=()):
    # Ejecuta una consulta y devuelve un DataFrame.
    return pd.read_sql_query(sql, con, params=params)

q("SELECT name, type FROM sqlite_master WHERE type = 'table'")
""")

nb.md(r"""
## 2. Consultas básicas

La consulta más simple elige columnas (`SELECT`) de una tabla (`FROM`). Las demás cláusulas son opcionales y van en este orden de escritura:

```sql
SELECT columnas        -- qué columnas (o cálculos) mostrar
FROM tabla             -- de dónde
WHERE condición        -- qué filas conservar
ORDER BY columna DESC  -- en qué orden
LIMIT n;               -- cuántas filas entregar
```
""")

nb.code(r"""
q('''
SELECT fecha, municipio, departamento, evento, personas
FROM emergencias
WHERE evento = 'INUNDACION' AND personas >= 5000
ORDER BY personas DESC
LIMIT 5
''')
""")

nb.md(r"""
Algunos operadores útiles en `WHERE`: `IN (...)` para una lista de valores, `BETWEEN a AND b` para rangos, `LIKE 'INCENDIO%'` para patrones de texto (`%` es cualquier texto) e `IS NULL` para valores vacíos. `DISTINCT` elimina filas repetidas.
""")

nb.code(r"""
q('''
SELECT DISTINCT evento
FROM emergencias
WHERE evento LIKE 'INCENDIO%' OR evento IN ('SISMO', 'TSUNAMI')
''')
""")

nb.md(r"""
## 3. Resumir: `GROUP BY`, `HAVING` y el orden de ejecución

Las **funciones de agregación** (`COUNT`, `SUM`, `AVG`, `MIN`, `MAX`) resumen muchas filas en una. Con `GROUP BY` se calculan por grupo, y `HAVING` filtra los grupos ya resumidos.

Una consulta se **escribe** empezando por `SELECT`, pero la base de datos la **ejecuta** en otro orden: `FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT`. Ese orden explica dudas frecuentes: por qué `WHERE` no puede usar un alias definido en `SELECT` y `ORDER BY` sí, o por qué no se puede filtrar por `COUNT(*)` en `WHERE`. Avance paso a paso:
""")

interactivo(nb, "sql-orden")

nb.md(r"""
La misma consulta, ahora con los 6 506 registros reales:
""")

nb.code(r"""
q('''
SELECT departamento,
       COUNT(*)      AS eventos,
       SUM(personas) AS personas
FROM emergencias
WHERE evento = 'INUNDACION'
GROUP BY departamento
HAVING COUNT(*) >= 2
ORDER BY personas DESC
LIMIT 5
''')
""")

nb.code(r"""
# Reportes por mes: strftime extrae partes de una fecha guardada como texto ISO (AAAA-MM-DD)
q('''
SELECT strftime('%m', fecha) AS mes,
       COUNT(*) AS reportes,
       SUM(evento = 'INCENDIO FORESTAL') AS incendios      -- una comparación vale 1 o 0
FROM emergencias
GROUP BY mes
ORDER BY mes
''').T
""")

nb.md(r"""
## 4. Unir tablas: `JOIN`

La tabla de emergencias trae el **nombre** del departamento; la de departamentos, su **código**. Un `JOIN` combina las filas de dos tablas que cumplen una condición:

- `INNER JOIN` (o solo `JOIN`): conserva solo las filas que encuentran pareja en ambas tablas.
- `LEFT JOIN`: conserva todas las filas de la tabla de la izquierda; si no hay pareja, las columnas de la derecha quedan en `NULL`.

Intentemos unir por nombre:
""")

nb.code(r"""
q('''
SELECT COUNT(*) AS filas_unidas
FROM emergencias AS e
JOIN departamentos AS d ON e.departamento = d.nombre
''')
""")

nb.md(r"""
Solo una parte de los 6 506 registros encontró su departamento. Para ver **cuáles no casan** se usa un *anti-join*: un `LEFT JOIN` que se queda con las filas cuyo lado derecho es `NULL`. Es una de las consultas más útiles para revisar la calidad de los datos.
""")

nb.code(r"""
q('''
SELECT e.departamento, COUNT(*) AS registros
FROM emergencias AS e
LEFT JOIN departamentos AS d ON e.departamento = d.nombre
WHERE d.cod_dpto IS NULL
GROUP BY e.departamento
ORDER BY registros DESC
''')
""")

nb.md(r"""
El problema son las **tildes**: la UNGRD escribe `CORDOBA` y el DANE `CÓRDOBA`. La solución correcta no es parchar cada consulta, sino agregar una columna normalizada a la tabla de departamentos (`ALTER TABLE` + `UPDATE`). SQLite no trae una función para quitar tildes, pero se le puede registrar una de Python con `create_function`.
""")

nb.code(r"""
import unicodedata

def sin_tildes(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().upper() if texto else texto

con.create_function("sin_tildes", 1, sin_tildes)
con.execute("ALTER TABLE departamentos ADD COLUMN nombre_norm TEXT")
con.execute("UPDATE departamentos SET nombre_norm = sin_tildes(nombre)")
con.commit()

q('''
SELECT e.departamento, COUNT(*) AS registros
FROM emergencias AS e
LEFT JOIN departamentos AS d ON sin_tildes(e.departamento) = d.nombre_norm
WHERE d.cod_dpto IS NULL
GROUP BY e.departamento
''')
""")

nb.md(r"""
Queda un caso que ninguna regla automática resuelve: la UNGRD escribe `SAN ANDRES` y el DANE `ARCHIPIÉLAGO DE SAN ANDRÉS, PROVIDENCIA Y SANTA CATALINA`. Se corrige a mano, dejando el cambio escrito en el código:
""")

nb.code(r"""
con.execute("UPDATE departamentos SET nombre_norm = 'SAN ANDRES' WHERE cod_dpto = '88'")
con.commit()

q('''
SELECT COUNT(*) AS filas_unidas
FROM emergencias AS e
JOIN departamentos AS d ON sin_tildes(e.departamento) = d.nombre_norm
''')
""")

nb.md(r"""
Ahora los 6 506 registros tienen código de departamento. Con él se puede unir cualquier otra tabla del DANE. Por ejemplo, ¿cuántos municipios de cada departamento reportaron al menos una emergencia en 2025? La subconsulta interna cuenta los municipios distintos con reportes y la externa los compara con el total del DIVIPOLA:
""")

nb.code(r"""
q('''
SELECT d.nombre,
       reportan.n AS municipios_con_reporte,
       COUNT(m.cod_mpio) AS municipios_total,
       ROUND(100.0 * reportan.n / COUNT(m.cod_mpio), 1) AS porcentaje
FROM departamentos AS d
JOIN municipios AS m ON m.cod_dpto = d.cod_dpto
JOIN (SELECT sin_tildes(departamento) AS dn, COUNT(DISTINCT municipio) AS n
      FROM emergencias GROUP BY dn) AS reportan
  ON reportan.dn = d.nombre_norm
GROUP BY d.cod_dpto
ORDER BY porcentaje DESC
LIMIT 8
''')
""")

nb.md(r"""
## 5. Consultas en pasos: `WITH`

Una consulta larga se vuelve ilegible si se anidan subconsultas. La cláusula `WITH` (*common table expression*, CTE) les da nombre y permite escribirlas en orden, como pasos de una receta:
""")

nb.code(r"""
q('''
WITH por_depto AS (
    SELECT departamento, evento, COUNT(*) AS n
    FROM emergencias
    GROUP BY departamento, evento
),
totales AS (
    SELECT departamento, SUM(n) AS total
    FROM por_depto
    GROUP BY departamento
)
SELECT p.departamento, p.evento, p.n,
       ROUND(100.0 * p.n / t.total, 1) AS pct_del_departamento
FROM por_depto AS p
JOIN totales AS t USING (departamento)
WHERE p.evento = 'INCENDIO FORESTAL' AND t.total >= 100
ORDER BY pct_del_departamento DESC
LIMIT 5
''')
""")

nb.md(r"""
## 6. Funciones de ventana

Una agregación con `GROUP BY` reduce cada grupo a una fila. Una **función de ventana** (`… OVER (PARTITION BY … ORDER BY …)`) calcula sobre el grupo **sin colapsarlo**: cada fila conserva su identidad y gana una columna nueva. Sirven para rankings, acumulados y comparaciones con la fila anterior.

¿Cuál es el evento más frecuente en cada departamento? `ROW_NUMBER()` numera los eventos dentro de cada departamento, de más a menos frecuente, y luego se conserva el primero:
""")

nb.code(r"""
q('''
WITH conteo AS (
    SELECT departamento, evento, COUNT(*) AS n,
           ROW_NUMBER() OVER (PARTITION BY departamento ORDER BY COUNT(*) DESC) AS puesto
    FROM emergencias
    GROUP BY departamento, evento
)
SELECT departamento, evento AS evento_mas_frecuente, n
FROM conteo
WHERE puesto = 1
ORDER BY n DESC
LIMIT 10
''')
""")

nb.code(r"""
# Acumulado de personas afectadas por inundaciones a lo largo del año
q('''
SELECT strftime('%m', fecha) AS mes,
       SUM(personas) AS personas_mes,
       SUM(SUM(personas)) OVER (ORDER BY strftime('%m', fecha)) AS acumulado
FROM emergencias
WHERE evento = 'INUNDACION'
GROUP BY mes
''').T
""")

nb.md(r"""
## 7. Índices: por qué una consulta es lenta o rápida

Sin ayuda, para encontrar las filas de un municipio la base de datos recorre la tabla completa (*full scan*), como la búsqueda lineal del cuaderno 02. Un **índice** es una estructura ordenada aparte (un árbol B, primo de la búsqueda binaria) que lleva directo a las filas buscadas. `EXPLAIN QUERY PLAN` muestra qué estrategia usará la base:
""")

nb.code(r"""
consulta = "SELECT * FROM emergencias WHERE municipio = 'QUIBDO'"
print("Sin índice:", q("EXPLAIN QUERY PLAN " + consulta)["detail"].tolist())

con.execute("CREATE INDEX idx_emerg_municipio ON emergencias(municipio)")
print("Con índice:", q("EXPLAIN QUERY PLAN " + consulta)["detail"].tolist())
""")

nb.md(r"""
Los índices aceleran las lecturas pero ocupan espacio y hacen más lentas las escrituras, porque se actualizan con cada `INSERT`. Se crean sobre las columnas que más se usan en `WHERE` y `JOIN`. Las llaves primarias ya tienen el suyo.

## 8. Parámetros: nunca arme SQL pegando texto

Si una consulta incluye un valor que viene de afuera (lo que escribe un usuario, un archivo), **no** lo pegue en el texto del SQL. Use **parámetros** (`?`): la base de datos los trata como datos, nunca como código. Pegar texto abre la puerta a la **inyección de SQL**, el ataque en que la entrada cambia el sentido de la consulta:
""")

nb.code(r"""
entrada = "x' OR '1'='1"      # lo que podría escribir alguien en un formulario

peligrosa = f"SELECT COUNT(*) AS n FROM emergencias WHERE municipio = '{entrada}'"
print("Pegando texto:", q(peligrosa)["n"][0], "filas  ← devuelve TODO")

print("Con parámetro:", q("SELECT COUNT(*) AS n FROM emergencias WHERE municipio = ?", (entrada,))["n"][0], "filas")
""")

nb.md(r"""
## 9. DuckDB: SQL para análisis

SQLite es ideal para aplicaciones pequeñas y archivos portátiles. Para **analizar** millones de filas existe **DuckDB**: también vive en un archivo o en memoria y no necesita servidor, pero guarda los datos por columnas y paraleliza, de modo que agrega mucho más rápido. Además consulta directamente `DataFrame`s de pandas y archivos CSV o Parquet, sin importarlos. En Colab ya está instalado; si no, `pip install duckdb`.
""")

nb.code(r"""
import duckdb

# Consultar el DataFrame emerg por su nombre de variable, sin crear tablas
duckdb.sql('''
SELECT evento, COUNT(*) AS n, SUM(personas) AS personas, MAX(hectareas) AS max_hectareas
FROM emerg
GROUP BY evento
ORDER BY n DESC
LIMIT 6
''').df()
""")

nb.code(r"""
# Guardar en Parquet y consultar el archivo directamente
emerg.to_parquet("emergencias_2025.parquet", index=False)
duckdb.sql('''
SELECT departamento, COUNT(*) FILTER (WHERE evento = 'MOVIMIENTO EN MASA') AS movimientos_en_masa
FROM 'emergencias_2025.parquet'
GROUP BY ALL
ORDER BY movimientos_en_masa DESC
LIMIT 5
''').df()
""")

nb.md(r"""
`GROUP BY ALL` y `COUNT(*) FILTER (WHERE …)` son ejemplos de las comodidades que DuckDB añade al SQL estándar. El cuaderno 09, **Almacenamiento de datos**, compara SQLite, DuckDB, Parquet y PostgreSQL.

## 10. Ejercicios
""")

nb.ejercicio(1, r"""
Con la tabla `emergencias`, ¿cuáles son los 5 municipios con más **viviendas destruidas** (`viv_destru`) en 2025, y cuántos eventos sumaron esas viviendas? Muestre municipio, departamento, total de viviendas y número de eventos.
""", inicio="# q('''\n# SELECT ...\n# ''')\n")
nb.solucion(r"""
q('''
SELECT municipio, departamento, SUM(viv_destru) AS viviendas, COUNT(*) AS eventos
FROM emergencias
GROUP BY municipio, departamento
ORDER BY viviendas DESC
LIMIT 5
''')
""")

nb.ejercicio(2, r"""
Use un `LEFT JOIN` entre `municipios` y `emergencias` para contar **cuántos municipios del DIVIPOLA no tienen ningún reporte** en 2025. Una pista: compare por nombre normalizado de municipio y de departamento a la vez, y tenga en cuenta que algunos nombres no casarán por diferencias de escritura (eso también es un hallazgo).
""", inicio="# q('''\n# SELECT ...\n# ''')\n")
nb.solucion(r"""
q('''
WITH reportados AS (
    SELECT DISTINCT sin_tildes(departamento) AS dn, sin_tildes(municipio) AS mn FROM emergencias
)
SELECT COUNT(*) AS municipios_sin_reporte
FROM municipios AS m
JOIN departamentos AS d USING (cod_dpto)
LEFT JOIN reportados AS r ON r.dn = d.nombre_norm AND r.mn = sin_tildes(m.nombre)
WHERE r.mn IS NULL
''')
""")

nb.ejercicio(3, r"""
Con una función de ventana, encuentre para cada **tipo de evento** el municipio con más personas afectadas en un solo reporte. Muestre evento, municipio, fecha y personas, solo para los eventos con algún afectado.
""", inicio="# q('''\n# SELECT ...\n# ''')\n")
nb.solucion(r"""
q('''
WITH ranking AS (
    SELECT evento, municipio, fecha, personas,
           RANK() OVER (PARTITION BY evento ORDER BY personas DESC) AS puesto
    FROM emergencias
)
SELECT evento, municipio, fecha, personas
FROM ranking
WHERE puesto = 1 AND personas > 0
ORDER BY personas DESC
''')
""")

nb.code(r"""
con.close()   # cerrar la conexión al terminar
""")

nb.md(r"""
## Resumen

| Necesito… | SQL |
| --- | --- |
| crear tablas con reglas | `CREATE TABLE … PRIMARY KEY … REFERENCES …` |
| elegir columnas y filas | `SELECT … FROM … WHERE …` |
| ordenar y recortar | `ORDER BY … DESC LIMIT n` |
| resumir por grupos | `GROUP BY` + `COUNT`, `SUM`, `AVG` · `HAVING` |
| combinar tablas | `JOIN … ON …` · `LEFT JOIN … WHERE … IS NULL` (anti-join) |
| modificar datos | `INSERT`, `UPDATE`, `ALTER TABLE` |
| escribir por pasos | `WITH nombre AS (…)` |
| rankings y acumulados | `ROW_NUMBER()`, `RANK()`, `SUM() OVER (…)` |
| acelerar búsquedas | `CREATE INDEX` · `EXPLAIN QUERY PLAN` |
| usar valores externos | parámetros `?`, nunca texto pegado |

Orden de ejecución: **FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT**.

En el siguiente cuaderno, **Recopilación de datos**, se ve cómo traer datos de API, archivos y páginas web de forma ordenada y reproducible.

## Fuentes

- SQLite Consortium. *SQL As Understood By SQLite*. <https://www.sqlite.org/lang.html>
- DuckDB Foundation. *DuckDB documentation: SQL introduction*. <https://duckdb.org/docs/stable/sql/introduction>
- Beaulieu, A. (2020). *Learning SQL* (3.ª ed.). O'Reilly.
- The Carpentries. *Databases and SQL*. Software Carpentry. <https://swcarpentry.github.io/sql-novice-survey/>
- OWASP. *SQL Injection*. <https://owasp.org/www-community/attacks/SQL_Injection>
- DANE. *DIVIPOLA*. datos.gov.co, `gdxc-w37w` · UNGRD. *Emergencias UNGRD*. datos.gov.co, `2343-nuqp`.
""")

if __name__ == "__main__":
    guardar(nb)
