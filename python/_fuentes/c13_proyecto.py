from nb import Cuaderno

nb = Cuaderno("python/13-proyecto-reproducible.ipynb", "Proyecto reproducible")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- organizar un análisis en un proyecto con carpetas, configuración, código y resultados separados;
- descargar datos con caché y registrar su procedencia (fuente, licencia, fecha y huella SHA-256);
- convertir el código de un cuaderno en funciones con pruebas automáticas (`pytest`);
- correr todo el análisis con una sola orden (`python pipeline.py`) y comprobar que el resultado se repite;
- fijar el entorno (versiones de paquetes) y preparar el proyecto para publicarlo con licencia, cita y DOI.
:::

Este cuaderno cierra la ruta. Equivale al capítulo [Aplicaciones](https://mromerot.github.io/curso-de-r/10-aplicaciones.html) del Curso de R, pero el énfasis no está en un método nuevo, sino en **cómo entregar un análisis que otra persona (o usted dentro de un año) pueda repetir**. Los cuadernos 04 a 12 trabajaron de arriba abajo, con celdas que dependen del orden en que se ejecutan. Eso sirve para explorar, pero no para entregar.

La pregunta del proyecto reúne lo aprendido en los cuadernos 05, 07 y 08: **¿en qué municipios se concentran las inundaciones reportadas a la UNGRD entre 2019 y 2025, y aumentan los reportes con La Niña?** La pregunta importa menos que la forma: al final tendremos una carpeta que cualquiera puede descargar, correr con una orden y obtener **exactamente** las mismas tablas.
""")

nb.code(r"""
import sys
import json
import hashlib
import shutil
import subprocess
from pathlib import Path
import urllib.request

import pandas as pd
from IPython.display import Image, display

if "google.colab" in sys.modules:
    %pip install -q pytest

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")
""")

nb.md(r"""
## 1. ¿Qué hace reproducible un análisis?

Un análisis es **reproducible** cuando, con los mismos datos y el mismo código, otra persona obtiene el mismo resultado. Es **replicable** cuando, con datos nuevos, llega a la misma conclusión (The Turing Way Community, 2022). Este cuaderno trata de lo primero, que es lo mínimo exigible.

Un cuaderno de Colab falla en eso por razones conocidas: las celdas se corrieron en otro orden, un archivo se bajó a mano y nadie sabe de dónde, una ruta dice `C:/Users/...`, un paquete cambió de versión o un número aleatorio cambió en cada corrida. Cada pilar de la tabla corrige una de esas fallas:

| Pilar | Qué evita | En este proyecto |
| --- | --- | --- |
| Estructura | Archivos sueltos, rutas absolutas | Carpetas fijas y rutas relativas a la raíz |
| Datos con procedencia | «¿De dónde salió este CSV?» | Descarga con caché + `procedencia.json` con URL, licencia y SHA-256 |
| Código en funciones con pruebas | Errores silenciosos al cambiar algo | Módulo `src/riesgo/` y pruebas con `pytest` |
| Flujo automatizado | Depender del orden de las celdas | `python pipeline.py` corre todo de principio a fin |
| Configuración | Números mágicos escondidos en el código | `config.toml` con eventos, fechas y semilla |
| Entorno fijado | «En mi máquina sí funcionaba» | `requirements.txt` con versiones exactas |
| Publicación | Que nadie pueda citarlo ni reutilizarlo | Licencia, `CITATION.cff`, pruebas en GitHub Actions y DOI de Zenodo |

Construiremos el proyecto desde este cuaderno: cada archivo se escribe con la orden mágica `%%writefile`, que guarda el contenido de la celda en un archivo. En su computador haría lo mismo con un editor (VS Code o Antigravity, secciones anteriores del libro).
""")

nb.md(r"""
## 2. Estructura del proyecto

Una estructura sencilla y conocida vale más que una ingeniosa. Esta sigue las recomendaciones de Wilson et al. (2017):

```text
proyecto_inundaciones/
├── README.md              qué es, cómo reproducirlo, licencia
├── config.toml            parámetros del análisis
├── pipeline.py            una orden que corre todo
├── requirements.txt       versiones exactas de los paquetes
├── CITATION.cff           cómo citar el proyecto
├── src/riesgo/            funciones del análisis (el «motor»)
├── tests/                 pruebas automáticas
├── datos/brutos/          descargas; nunca se editan a mano
├── datos/procedencia.json registro de cada descarga
└── resultados/            todo lo que produce el pipeline (se puede borrar y regenerar)
```

Dos reglas: **los datos brutos son de solo lectura** (cualquier limpieza se hace en código) y **la carpeta `resultados/` se puede borrar sin miedo**, porque el pipeline la regenera.
""")

nb.code(r"""
P = Path("proyecto_inundaciones")
if P.exists():
    shutil.rmtree(P)          # empezamos de cero cada vez que se corre el cuaderno
for carpeta in ["src/riesgo", "tests", "datos/brutos", "resultados", ".github/workflows"]:
    (P / carpeta).mkdir(parents=True, exist_ok=True)

# El módulo ungrd.py de los cuadernos anteriores pasa a ser parte del proyecto (se «vendoriza»):
# así el proyecto no depende de que el archivo siga igual en otro repositorio.
shutil.copy("ungrd.py", P / "src/riesgo/ungrd.py")
(P / "src/riesgo/__init__.py").write_text("'''Análisis de inundaciones reportadas a la UNGRD.'''\n")


def arbol(raiz: Path, prefijo: str = "") -> None:
    # Imprime el árbol de carpetas sin cachés de Python
    hijos = sorted(h for h in raiz.iterdir() if h.name not in {"__pycache__", ".pytest_cache"})
    for i, h in enumerate(hijos):
        rama = "└── " if i == len(hijos) - 1 else "├── "
        print(prefijo + rama + h.name + ("/" if h.is_dir() else ""))
        if h.is_dir():
            arbol(h, prefijo + ("    " if i == len(hijos) - 1 else "│   "))


print(P.name + "/")
arbol(P)
""")

nb.md(r"""
## 3. Configuración: los parámetros fuera del código

Todo lo que alguien querría cambiar (qué eventos, qué fechas, cuántas repeticiones, la semilla) va en un archivo de configuración. Usamos **TOML**, el mismo formato de `pyproject.toml`; Python lo lee sin instalar nada con `tomllib` (desde la versión 3.11).
""")

nb.code(r"""
%%writefile proyecto_inundaciones/config.toml
# Parámetros del análisis. Cambie aquí, no en el código.

[datos]
eventos = ["INUNDACION", "CRECIENTE SUBITA", "AVENIDA TORRENCIAL"]
inicio = "2019-01-01"
fin = "2025-12-31"

[analisis]
rezago_meses = 0        # usar el ONI de n meses antes
n_bootstrap = 2000      # remuestreos para el intervalo de confianza
semilla = 2026          # fija los números aleatorios: mismo resultado en cada corrida
top_municipios = 15
salida = "resultados"
""")

nb.code(r"""
import tomllib

cfg = tomllib.loads((P / "config.toml").read_text())
cfg
""")

nb.md(r"""
## 4. Datos con procedencia

Cada archivo descargado debe responder cuatro preguntas: **de dónde salió** (URL), **con qué permiso** (licencia), **cuándo** se bajó y **si es el mismo** que usó la persona anterior. La última se responde con una **huella** SHA-256: un resumen de 64 caracteres que cambia por completo si cambia un solo byte del archivo.
""")

nb.code(r"""
texto = b"INUNDACION,2019-01-05,MOCOA"
print(hashlib.sha256(texto).hexdigest())
print(hashlib.sha256(texto.replace(b"5", b"6")).hexdigest())   # un dígito distinto: huella irreconocible
""")

nb.md(r"""
El módulo `datos.py` envuelve las funciones de `ungrd.py`: descarga solo si el archivo no existe (**caché**) y anota cada archivo en `datos/procedencia.json`. La fecha de descarga se conserva mientras el archivo no cambie.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/src/riesgo/datos.py
'''Descarga con caché y registro de procedencia de los datos brutos.'''
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

import pandas as pd

from . import ungrd

FUENTES = {
    "emergencias_2019_2025.parquet": {
        "fuente": "UNGRD, Consolidado de emergencias 2019–2025 (datos.gov.co: wwkg-r6te, rgre-6ak4, 2343-nuqp)",
        "url": "https://www.datos.gov.co/resource/2343-nuqp",
        "licencia": "Datos abiertos del Gobierno de Colombia (CC BY-SA 4.0)",
    },
    "municipios.parquet": {
        "fuente": "DANE, MGN 2020, vía geoBoundaries (wmgeolab, commit 9469f09); códigos DIVIPOLA de datos.gov.co gdxc-w37w",
        "url": ungrd.URL_MUNICIPIOS,
        "licencia": "CC BY 4.0",
    },
    "oni.csv": {
        "fuente": "NOAA Climate Prediction Center, Oceanic Niño Index (ONI)",
        "url": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
        "licencia": "Dominio público (Gobierno de EE. UU.)",
    },
}


def sha256(ruta: Path) -> str:
    '''Huella SHA-256 de un archivo, leído por bloques.'''
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def registrar(raiz: Path, ruta: Path) -> None:
    '''Anota (o actualiza) un archivo bruto en datos/procedencia.json.'''
    registro_ruta = raiz / "datos" / "procedencia.json"
    registro = json.loads(registro_ruta.read_text()) if registro_ruta.exists() else {}
    huella = sha256(ruta)
    previo = registro.get(ruta.name, {})
    if previo.get("sha256") != huella:          # archivo nuevo o distinto: nueva fecha
        previo = {"descargado": dt.date.today().isoformat()}
    registro[ruta.name] = {**FUENTES[ruta.name], "descargado": previo["descargado"], "sha256": huella}
    registro_ruta.write_text(json.dumps(registro, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def emergencias(raiz: Path) -> pd.DataFrame:
    ruta = raiz / "datos" / "brutos" / "emergencias_2019_2025.parquet"
    e = ungrd.cargar_emergencias(ruta)          # descarga solo si no existe
    registrar(raiz, ruta)
    return e


def municipios(raiz: Path):
    ruta = raiz / "datos" / "brutos" / "municipios.parquet"
    m = ungrd.cargar_municipios(ruta)
    registrar(raiz, ruta)
    return m


def oni(raiz: Path) -> pd.DataFrame:
    ruta = raiz / "datos" / "brutos" / "oni.csv"
    if not ruta.exists():
        ungrd.cargar_oni().to_csv(ruta, index=False)
    registrar(raiz, ruta)
    return pd.read_csv(ruta, parse_dates=["fecha"])
""")

nb.md(r"""
:::{note} ¿Y si la fuente cambia?
Los conjuntos de datos.gov.co se corrigen y amplían sin aviso. La caché protege de eso dentro del proyecto, pero quien lo reproduzca desde cero bajará la versión actual. La huella en `procedencia.json` le permite **saber** si sus datos son los mismos. Si no lo son, la diferencia en los resultados no es un error del código. Para una entrega formal (un artículo, un informe oficial), deposite también una copia de los datos brutos en Zenodo, si la licencia lo permite: la de datos.gov.co (CC BY-SA) lo permite citando la fuente.
:::

## 5. Funciones puras y pruebas

El corazón del análisis va en `indicadores.py`. Son **funciones puras**: reciben tablas y devuelven tablas, sin descargar nada, sin leer archivos y sin variables globales. Eso las hace fáciles de probar con datos pequeños inventados. El contenido es el de los cuadernos 05 (filtrar y agregar), 07 (bootstrap y regresión con control por mes) y 08 (unir con municipios).
""")

nb.code(r"""
%%writefile proyecto_inundaciones/src/riesgo/indicadores.py
'''Indicadores del proyecto: funciones puras (entran tablas, salen tablas).'''
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats


def filtrar(e: pd.DataFrame, eventos: list[str], inicio: str, fin: str) -> pd.DataFrame:
    '''Eventos de los tipos pedidos entre dos fechas (inclusive).'''
    dentro = e["fecha"].between(pd.Timestamp(inicio), pd.Timestamp(fin))
    return e.loc[dentro & e["evento"].isin(eventos)].copy()


def tasa_por_area(n, area_km2, por: float = 1000.0):
    '''Eventos por cada `por` km².'''
    return n / area_km2 * por


def conteo_municipal(e: pd.DataFrame, municipios: pd.DataFrame) -> pd.DataFrame:
    '''Eventos, muertos y familias afectadas por municipio, con tasa por 1000 km².'''
    agg = (e.dropna(subset=["divipola"])
            .groupby("divipola")
            .agg(eventos=("evento", "size"), muertos=("muertos", "sum"), familias=("familias", "sum")))
    t = municipios.merge(agg, left_on="divipola", right_index=True, how="left")
    t[["eventos", "muertos", "familias"]] = t[["eventos", "muertos", "familias"]].fillna(0).astype(int)
    t["tasa_1000km2"] = tasa_por_area(t["eventos"], t["area_km2"])
    return t


def serie_mensual(e: pd.DataFrame, oni: pd.DataFrame, rezago: int = 0) -> pd.DataFrame:
    '''Eventos por mes (los meses sin eventos valen 0) con el ONI de `rezago` meses antes.'''
    n = e.set_index("fecha").resample("MS").size().rename("eventos")
    o = oni.set_index("fecha")["oni"].shift(rezago)
    s = n.to_frame().join(o, how="left")
    s["mes"] = s.index.month
    return s


def correlacion_bootstrap(x, y, n: int, semilla: int | None) -> tuple[float, float, float]:
    '''Rho de Spearman e intervalo de confianza del 95 % por bootstrap de pares.'''
    x, y = np.asarray(x), np.asarray(y)
    rng = np.random.default_rng(semilla)
    rho = stats.spearmanr(x, y).statistic
    idx = rng.integers(0, len(x), size=(n, len(x)))
    remuestras = [stats.spearmanr(x[i], y[i]).statistic for i in idx]
    lo, hi = np.percentile(remuestras, [2.5, 97.5])
    return float(rho), float(lo), float(hi)


def efecto_oni(s: pd.DataFrame) -> dict:
    '''Factor multiplicativo de los eventos por cada +1 °C de ONI, controlando por el mes (errores HAC).'''
    m = smf.ols("np.log1p(eventos) ~ oni + C(mes)", data=s.dropna()).fit(
        cov_type="HAC", cov_kwds={"maxlags": 3})
    lo, hi = m.conf_int().loc["oni"]
    return {"factor": float(np.exp(m.params["oni"])), "ic95": [float(np.exp(lo)), float(np.exp(hi))],
            "p": float(m.pvalues["oni"]), "r2": float(m.rsquared), "meses": int(m.nobs)}
""")

nb.md(r"""
Una **prueba** es una función que empieza por `test_` y afirma (`assert`) algo que debe cumplirse. Se escriben con casos tan pequeños que el resultado correcto se sabe de memoria. `pytest` encuentra y corre todas las pruebas de la carpeta `tests/`.

Probamos lo que más fácilmente se rompe sin que nadie lo note: que los meses sin eventos aparezcan con cero (si faltan, la regresión ignora justo los meses tranquilos), que el filtro de fechas incluya los extremos y que la semilla haga repetible el bootstrap.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/tests/test_indicadores.py
import numpy as np
import pandas as pd
import pytest

from riesgo import indicadores as ind


@pytest.fixture
def eventos():
    return pd.DataFrame({
        "fecha": pd.to_datetime(["2020-01-05", "2020-01-20", "2020-03-31", "2021-06-01"]),
        "evento": ["INUNDACION", "INUNDACION", "INUNDACION", "VENDAVAL"],
        "divipola": ["86001", "86001", "52835", "86001"],
        "muertos": [0, 1, 0, 0],
        "familias": [10, 5, 0, 2],
    })


def test_tasa_por_area():
    assert ind.tasa_por_area(5, 500) == 10


def test_filtrar_incluye_extremos(eventos):
    f = ind.filtrar(eventos, ["INUNDACION"], "2020-01-05", "2020-03-31")
    assert len(f) == 3


def test_serie_mensual_rellena_meses_sin_eventos(eventos):
    oni = pd.DataFrame({"fecha": pd.date_range("2019-12-01", "2020-03-01", freq="MS"),
                        "oni": [1.0, 1.1, 1.2, 1.3]})
    s = ind.serie_mensual(eventos.iloc[:3], oni)
    assert s["eventos"].tolist() == [2, 0, 1]          # febrero aparece con 0
    assert s.loc["2020-02-01", "oni"] == 1.2


def test_serie_mensual_rezago(eventos):
    oni = pd.DataFrame({"fecha": pd.date_range("2019-12-01", "2020-03-01", freq="MS"),
                        "oni": [1.0, 1.1, 1.2, 1.3]})
    s = ind.serie_mensual(eventos.iloc[:3], oni, rezago=1)
    assert s.loc["2020-01-01", "oni"] == 1.0           # enero usa el ONI de diciembre


def test_conteo_municipal_conserva_eventos(eventos):
    mun = pd.DataFrame({"divipola": ["86001", "52835", "05001"], "area_km2": [1000.0, 500.0, 380.0]})
    t = ind.conteo_municipal(eventos, mun)
    assert t["eventos"].sum() == len(eventos)
    assert t.set_index("divipola").loc["05001", "eventos"] == 0
    assert t.set_index("divipola").loc["52835", "tasa_1000km2"] == 2


def test_bootstrap_repetible_con_semilla():
    rng = np.random.default_rng(0)
    x, y = rng.normal(size=50), rng.normal(size=50)
    assert ind.correlacion_bootstrap(x, y, 200, semilla=1) == ind.correlacion_bootstrap(x, y, 200, semilla=1)
    assert ind.correlacion_bootstrap(x, y, 200, semilla=1) != ind.correlacion_bootstrap(x, y, 200, semilla=2)
""")

nb.md(r"""
Las pruebas importan `riesgo` sin instalarlo porque `pyproject.toml` le dice a `pytest` que busque el código en `src/`. Ese archivo también declara el proyecto y sus dependencias con rangos amplios; las versiones exactas van en `requirements.txt` (sección 8).
""")

nb.code(r"""
%%writefile proyecto_inundaciones/pyproject.toml
[project]
name = "proyecto-inundaciones"
version = "0.1.0"
description = "Inundaciones reportadas a la UNGRD (2019-2025) y su relación con El Niño/La Niña"
requires-python = ">=3.11"
license = "CC-BY-4.0"
dependencies = ["pandas>=2.2", "geopandas>=1.0", "pyarrow", "matplotlib", "scipy", "statsmodels"]

[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
""")

nb.code(r"""
def correr(*orden: str, carpeta: Path = P) -> None:
    # Corre una orden de terminal dentro del proyecto con el mismo Python del cuaderno
    r = subprocess.run([sys.executable, *orden], cwd=carpeta, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())


def pruebas(*opciones: str, carpeta: Path = P) -> None:
    # pytest en modo breve, sin colores ni caché
    correr("-m", "pytest", "-q", "--color=no", "-p", "no:cacheprovider", *opciones, carpeta=carpeta)


pruebas()
""")

nb.md(r"""
Seis pruebas, seis puntos verdes. Ahora veamos qué pasa cuando alguien «mejora» el código sin darse cuenta de que lo rompe. Supongamos que reemplaza `resample("MS").size()` por un `groupby` por mes, que parece equivalente:
""")

nb.code(r"""
original = (P / "src/riesgo/indicadores.py").read_text()
roto = original.replace('n = e.set_index("fecha").resample("MS").size().rename("eventos")',
                        'n = e.groupby(e["fecha"].dt.to_period("M").dt.to_timestamp()).size().rename("eventos")')
(P / "src/riesgo/indicadores.py").write_text(roto)
pruebas("--tb=short")
(P / "src/riesgo/indicadores.py").write_text(original)   # deshacemos el cambio
""")

nb.md(r"""
El `groupby` solo devuelve los meses **que tienen** eventos. Febrero desaparece en vez de valer cero. En los datos reales casi todos los meses tienen inundaciones, así que el error pasaría inadvertido hasta que alguien analizara un evento raro, como las avenidas torrenciales. Las pruebas lo detectan en un segundo.

## 6. Figuras y pipeline

Las figuras también van en un módulo. Guardamos PNG sin metadatos de software, para que el mismo gráfico produzca el mismo archivo.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/src/riesgo/figuras.py
'''Figuras del proyecto (se guardan, no se muestran).'''
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm


def guardar(fig, ruta: Path) -> None:
    fig.savefig(ruta, dpi=110, bbox_inches="tight", metadata={"Software": None})
    plt.close(fig)


def mapa(t, ruta: Path, titulo: str) -> None:
    fig, ax = plt.subplots(figsize=(6, 7))
    t.plot(ax=ax, color="#eeeeee", edgecolor="white", linewidth=0.2)
    con = t[t["eventos"] > 0]
    con.plot(ax=ax, column="tasa_1000km2", cmap="Blues", norm=LogNorm(vmin=con["tasa_1000km2"].min(), vmax=con["tasa_1000km2"].max()),
             legend=True, legend_kwds={"label": "eventos por 1000 km²", "shrink": 0.6})
    ax.set_title(titulo, fontsize=10)
    ax.set_axis_off()
    guardar(fig, ruta)


def serie(s, ruta: Path, titulo: str) -> None:
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.bar(s.index, s["eventos"], width=25, color="#4a7fb5")
    ax.set_ylabel("eventos por mes")
    ax2 = ax.twinx()
    ax2.plot(s.index, s["oni"], color="#c0392b")
    ax2.axhline(0, color="#c0392b", lw=0.5, ls=":")
    ax2.set_ylabel("ONI (°C)", color="#c0392b")
    ax.set_title(titulo, fontsize=10)
    guardar(fig, ruta)
""")

nb.md(r"""
El **pipeline** es el único punto de entrada: lee la configuración, consigue los datos, calcula, guarda. No hace nada que no esté escrito ahí. Usa `logging` en lugar de `print`, porque así cada mensaje lleva su hora y su nivel (`INFO`, `WARNING`).

Fíjese en dos decisiones. Las rutas se construyen desde `RAIZ`, la carpeta del archivo, y no desde la carpeta en la que esté la terminal. Y lo que describe la corrida (fecha, versiones) se guarda aparte, en `entorno.json`, porque cambia aunque los resultados no cambien.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/pipeline.py
'''Corre el análisis completo:  python pipeline.py [--config config.toml]'''
import argparse
import datetime as dt
import json
import logging
import platform
import sys
import tomllib
from importlib.metadata import version
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

import matplotlib
matplotlib.use("Agg")                      # sin ventanas: sirve en servidores y en GitHub Actions

from riesgo import datos, figuras, indicadores as ind

log = logging.getLogger("pipeline")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="config.toml")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")

    cfg = tomllib.loads((RAIZ / args.config).read_text())
    a = cfg["analisis"]
    salida = RAIZ / a["salida"]
    salida.mkdir(exist_ok=True)

    log.info("1/4 Datos")
    e, mun, oni = datos.emergencias(RAIZ), datos.municipios(RAIZ), datos.oni(RAIZ)
    sel = ind.filtrar(e, **cfg["datos"])
    log.info("    %d eventos seleccionados de %d", len(sel), len(e))

    log.info("2/4 Indicadores municipales")
    t = ind.conteo_municipal(sel, mun)
    sin_municipio = len(sel) - t["eventos"].sum()
    if sin_municipio:
        log.warning("    %d eventos sin municipio en el mapa (código DIVIPOLA vacío o sin polígono)", sin_municipio)
    tabla = (t.drop(columns=["geometry", "shapeID"]).sort_values(["eventos", "divipola"], ascending=[False, True]))
    tabla.to_csv(salida / "municipios.csv", index=False, float_format="%.3f")

    log.info("3/4 Serie mensual y ONI")
    s = ind.serie_mensual(sel, oni, a["rezago_meses"])
    s.to_csv(salida / "serie_mensual.csv", date_format="%Y-%m")
    rho, lo, hi = ind.correlacion_bootstrap(s.dropna()["oni"], s.dropna()["eventos"], a["n_bootstrap"], a["semilla"])
    efecto = ind.efecto_oni(s)

    resumen = {
        "eventos": cfg["datos"]["eventos"],
        "periodo": [cfg["datos"]["inicio"], cfg["datos"]["fin"]],
        "n_eventos": int(len(sel)),
        "eventos_sin_municipio": int(sin_municipio),
        "municipios_con_eventos": int((t["eventos"] > 0).sum()),
        "top_municipios": tabla.head(a["top_municipios"])[["municipio_dane", "departamento_dane", "eventos"]]
                               .to_dict(orient="records"),
        "spearman_oni": {"rho": round(rho, 3), "ic95": [round(lo, 3), round(hi, 3)]},
        "efecto_oni": {"factor": round(efecto["factor"], 3), "ic95": [round(x, 3) for x in efecto["ic95"]],
                       "p": float(f"{efecto['p']:.2g}"), "r2": round(efecto["r2"], 3), "meses": efecto["meses"]},
    }
    (salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n")

    log.info("4/4 Figuras")
    nombre = " + ".join(x.lower() for x in cfg["datos"]["eventos"])
    figuras.mapa(t, salida / "mapa.png", f"{nombre}, {cfg['datos']['inicio'][:4]}–{cfg['datos']['fin'][:4]}")
    figuras.serie(s, salida / "serie_oni.png", f"{nombre} por mes y ONI (rezago {a['rezago_meses']} meses)")

    entorno = {"fecha_corrida": dt.datetime.now().isoformat(timespec="seconds"),
               "python": platform.python_version(), "sistema": platform.system(),
               "paquetes": {p: version(p) for p in ["pandas", "geopandas", "numpy", "scipy", "statsmodels", "matplotlib"]}}
    (salida / "entorno.json").write_text(json.dumps(entorno, indent=2) + "\n")
    log.info("Listo: resultados en %s/", a["salida"])


if __name__ == "__main__":
    main()
""")

nb.md(r"""
La primera corrida descarga los datos (unos 30 segundos); las siguientes usan la caché.
""")

nb.code(r"""
correr("pipeline.py")
""")

nb.code(r"""
display(Image(P / "resultados/mapa.png", width=420))
display(Image(P / "resultados/serie_oni.png"))
""")

nb.code(r"""
resumen = json.loads((P / "resultados/resumen.json").read_text())
print(f"{resumen['n_eventos']} eventos en {resumen['municipios_con_eventos']} municipios "
      f"({resumen['eventos_sin_municipio']} sin municipio)")
print("Spearman con el ONI:", resumen["spearman_oni"])
print("Efecto del ONI (controlando por mes):", resumen["efecto_oni"])
pd.DataFrame(resumen["top_municipios"]).head(10)
""")

nb.md(r"""
El resultado responde la pregunta, con matices. La lista de municipios con más reportes no la encabezan las llanuras inundables que uno esperaría, como la Mojana. La encabezan Villavicencio y Bogotá, seguidas de municipios del Pacífico (Bajo y Medio Baudó, López de Micay) y de piedemonte (Pitalito, El Castillo, El Dorado, Guamal). Es la misma advertencia del cuaderno 05: un **reporte** depende también de quién reporta, y las ciudades grandes reportan cada encharcamiento. El mapa, en eventos por 1000 km², corrige el tamaño del municipio, pero no esa diferencia de capacidad.

El **factor del ONI** dice cuánto cambian los reportes mensuales por cada grado de ONI, comparando el mismo mes del año (por eso el control `C(mes)`). Un factor de 0,59 significa que cada grado de ONI reduce los reportes en cerca del 40 %; dicho al revés, un mes con La Niña moderada (ONI ≈ −1) tiene unas 1,7 veces los reportes de un mes neutral del mismo mes del año. Es lo esperado para Colombia. Pero siete años incluyen pocas fases ENSO independientes: sobre todo La Niña larga de 2020–2023 y El Niño de 2023–2024. Por eso el intervalo de confianza (0,47–0,74) es la parte honesta del resultado.

:::{warning} El bootstrap ignora la autocorrelación
Remuestrear meses sueltos supone que son independientes. Los meses seguidos se parecen (las fases ENSO duran un año o más), así que el intervalo de Spearman es demasiado estrecho. La regresión usa errores HAC, que sí tienen en cuenta la autocorrelación. Por eso su intervalo es la cifra que conviene reportar. Lo dejamos así para mostrar el papel de la semilla; un bootstrap por bloques sería lo correcto.
:::

## 7. ¿Se repite el resultado?

Lo comprobamos de verdad: calculamos la huella de cada resultado, borramos la carpeta `resultados/`, corremos el pipeline otra vez y comparamos.
""")

nb.code(r"""
def huellas(carpeta: Path, archivos=("municipios.csv", "serie_mensual.csv", "resumen.json", "mapa.png", "serie_oni.png")):
    return {a: hashlib.sha256((carpeta / a).read_bytes()).hexdigest()[:16] for a in archivos}


antes = huellas(P / "resultados")
shutil.rmtree(P / "resultados")
correr("pipeline.py")
despues = huellas(P / "resultados")
pd.DataFrame({"primera corrida": antes, "segunda corrida": despues}).assign(
    igual=lambda d: d["primera corrida"] == d["segunda corrida"])
""")

nb.md(r"""
Idénticos byte a byte, incluidas las figuras. ¿Qué lo habría impedido? Tres cosas comunes:

1. **Una semilla sin fijar.** Con `semilla = None`, cada corrida produce otro intervalo de bootstrap (la celda siguiente lo muestra).
2. **Marcas de tiempo dentro de los resultados.** Si `resumen.json` llevara la fecha de la corrida, su huella cambiaría cada vez. Por eso la fecha va en `entorno.json`, que no comparamos.
3. **Orden no determinado.** `sort_values("eventos")` deja en cualquier orden los municipios empatados. Ordenar también por `divipola` lo fija.
""")

nb.code(r"""
import importlib

sys.path.insert(0, str(P / "src"))
from riesgo import indicadores as ind
importlib.reload(ind)

s = pd.read_csv(P / "resultados/serie_mensual.csv").dropna()
for corrida in range(3):
    rho, lo, hi = ind.correlacion_bootstrap(s["oni"], s["eventos"], 2000, semilla=None)
    print(f"sin semilla, corrida {corrida + 1}: IC95 = [{lo:.4f}, {hi:.4f}]")
for corrida in range(2):
    rho, lo, hi = ind.correlacion_bootstrap(s["oni"], s["eventos"], 2000, semilla=2026)
    print(f"semilla 2026, corrida {corrida + 1}: IC95 = [{lo:.4f}, {hi:.4f}]")
""")

nb.md(r"""
Y la procedencia de los datos que produjeron estos resultados:
""")

nb.code(r"""
proc = json.loads((P / "datos/procedencia.json").read_text())
pd.DataFrame(proc).T[["fuente", "licencia", "descargado", "sha256"]].assign(sha256=lambda d: d["sha256"].str[:16] + "…")
""")

nb.md(r"""
## 8. El entorno: versiones exactas

`pyproject.toml` dice qué paquetes necesita el proyecto; `requirements.txt` dice **qué versiones exactas** produjeron los resultados publicados. Se genera desde el entorno en que se corrió:
""")

nb.code(r"""
from importlib.metadata import version

paquetes = ["pandas", "geopandas", "pyarrow", "shapely", "pyogrio", "numpy", "scipy", "statsmodels", "matplotlib", "pytest"]
requisitos = "".join(f"{p}=={version(p)}\n" for p in paquetes)
(P / "requirements.txt").write_text(f"# Python {sys.version_info.major}.{sys.version_info.minor}\n" + requisitos)
print((P / "requirements.txt").read_text())
""")

nb.md(r"""
Tres niveles de rigor, de menor a mayor:

| Herramienta | Qué fija | Cuándo usarla |
| --- | --- | --- |
| `requirements.txt` con `==` | Versiones de los paquetes que usted nombra | Proyectos pequeños y Colab |
| `uv lock` (archivo `uv.lock`) o `pip-compile` | Todas las dependencias, también las indirectas, con huellas | Proyectos que otros van a instalar |
| `pixi` o `conda-lock` | Además, bibliotecas de sistema (GDAL, PROJ, HDF5) | Proyectos geoespaciales serios: GDAL cambia resultados entre versiones |

En Colab el entorno cambia cada pocos meses sin aviso. Si un cuaderno publicado deja de dar lo mismo, compare `entorno.json` con las versiones actuales: casi siempre la diferencia está ahí.

## 9. Publicar: README, licencia, cita y pruebas automáticas

Un proyecto que nadie entiende no es reproducible, aunque el código corra. El `README.md` es la puerta de entrada y debe decir **en el primer párrafo** qué pregunta responde y cómo se reproduce.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/README.md
# Inundaciones reportadas a la UNGRD y El Niño/La Niña (2019–2025)

¿En qué municipios de Colombia se concentran los reportes de inundación, creciente súbita y avenida
torrencial, y aumentan con La Niña? Este proyecto lo responde con datos abiertos de la UNGRD, el MGN del
DANE y el ONI de la NOAA.

## Cómo reproducirlo

    python -m venv .venv && source .venv/bin/activate     # o: uv venv
    pip install -r requirements.txt
    pytest                                                # 6 pruebas
    python pipeline.py                                    # descarga, calcula y guarda en resultados/

Para otro tipo de evento o periodo, edite `config.toml` (o pase `--config otra.toml`).

## Datos

Ver `datos/procedencia.json`: fuente, licencia, fecha de descarga y huella SHA-256 de cada archivo.
Los datos brutos no se versionan en git; el pipeline los descarga.

## Licencia

Código y resultados: CC BY 4.0. Los datos conservan la licencia de su fuente.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/CITATION.cff
cff-version: 1.2.0
message: "Si usa este proyecto, cítelo así."
title: "Inundaciones reportadas a la UNGRD y El Niño/La Niña (2019–2025)"
authors:
  - family-names: "Su apellido"
    given-names: "Su nombre"
version: 0.1.0
date-released: 2026-12-13
license: CC-BY-4.0
""")

nb.code(r"""
%%writefile proyecto_inundaciones/.gitignore
datos/brutos/
__pycache__/
.pytest_cache/
.venv/
""")

nb.md(r"""
Por último, **GitHub Actions** corre las pruebas en una máquina limpia cada vez que usted sube un cambio. Si algo depende de un archivo que solo existe en su computador, ahí se descubre.
""")

nb.code(r"""
%%writefile proyecto_inundaciones/.github/workflows/pruebas.yml
name: pruebas
on: [push, pull_request]
jobs:
  pruebas:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest
""")

nb.md(r"""
Con el proyecto en un repositorio de GitHub, el último paso es el **DOI**: conecte el repositorio con [Zenodo](https://zenodo.org/account/settings/github/) y cree una *release* (`v0.1.0`). Zenodo archiva una copia permanente y le asigna un DOI citable. Zenodo lee `CITATION.cff` para los autores. Si además quiere una página web con el análisis, MyST publica los cuadernos con sus salidas, como hace este libro (sección [Configurar MyST](../myst/config-myst.md)).

El proyecto terminado:
""")

nb.code(r"""
print(P.name + "/")
arbol(P)
""")

nb.md(r"""
:::{tip} Lista de comprobación antes de entregar
- [ ] `python pipeline.py` corre de principio a fin en una carpeta recién clonada.
- [ ] `pytest` pasa.
- [ ] No hay rutas absolutas (`/Users/...`, `C:/...`) ni contraseñas en el código.
- [ ] Cada archivo de `datos/brutos/` está en `procedencia.json` con su licencia.
- [ ] Los parámetros están en `config.toml`, incluida la semilla.
- [ ] `requirements.txt` tiene versiones exactas.
- [ ] `README.md` dice qué pregunta responde y cómo reproducirlo.
- [ ] Hay licencia y `CITATION.cff`; las versiones entregadas tienen DOI.
:::

## Ejercicios

Los ejercicios trabajan sobre la carpeta `proyecto_inundaciones` creada arriba.
""")

nb.ejercicio(1, r"""
**Una prueba que exige un cambio.** Escriba una prueba `test_tasa_por_area_rechaza_area_no_positiva` que exija que `tasa_por_area(3, 0)` lance `ValueError`, en un archivo nuevo `tests/test_validacion.py`. Córrala: debe fallar. Luego cambie `tasa_por_area` en `indicadores.py` para que valide el área y vuelva a correr todas las pruebas. (Pista: `with pytest.raises(ValueError):` y `np.any(np.asarray(area_km2) <= 0)`.)
""")
nb.solucion(r"""
(P / "tests/test_validacion.py").write_text('''import pytest
from riesgo.indicadores import tasa_por_area


def test_tasa_por_area_rechaza_area_no_positiva():
    with pytest.raises(ValueError):
        tasa_por_area(3, 0)
''')
print("Antes del cambio:")
pruebas("--tb=no")

codigo = (P / "src/riesgo/indicadores.py").read_text()
codigo = codigo.replace(
    "    '''Eventos por cada `por` km².'''\n    return n / area_km2 * por",
    "    '''Eventos por cada `por` km².'''\n"
    "    if np.any(np.asarray(area_km2) <= 0):\n"
    "        raise ValueError('el área debe ser positiva')\n"
    "    return n / area_km2 * por")
(P / "src/riesgo/indicadores.py").write_text(codigo)
print("\nDespués del cambio:")
pruebas("--tb=no")
""")

nb.ejercicio(2, r"""
**Otro análisis, el mismo código.** Cree `config_masa.toml` para los **movimientos en masa**, con el ONI de **dos meses antes** (`rezago_meses = 2`) y la salida en `resultados_masa`. Córralo con `python pipeline.py --config config_masa.toml` y compare el factor del ONI con el de las inundaciones. Fíjese en que no tocó ni una línea de código.
""")
nb.solucion(r"""
conf = (P / "config.toml").read_text()
conf = (conf.replace('eventos = ["INUNDACION", "CRECIENTE SUBITA", "AVENIDA TORRENCIAL"]', 'eventos = ["MOVIMIENTO EN MASA"]')
            .replace("rezago_meses = 0", "rezago_meses = 2")
            .replace('salida = "resultados"', 'salida = "resultados_masa"'))
(P / "config_masa.toml").write_text(conf)
correr("pipeline.py", "--config", "config_masa.toml")

for carpeta in ["resultados", "resultados_masa"]:
    r = json.loads((P / carpeta / "resumen.json").read_text())
    print(f"{' + '.join(r['eventos']):45s} factor ONI = {r['efecto_oni']['factor']:.2f} "
          f"(IC95 {r['efecto_oni']['ic95'][0]:.2f}–{r['efecto_oni']['ic95'][1]:.2f})")
""")

nb.ejercicio(3, r"""
**¿Importa el rezago?** Usando las funciones del módulo (sin el pipeline), calcule el factor del ONI para las inundaciones con rezagos de 0 a 6 meses y grafíquelo con su intervalo. ¿Con qué rezago es más fuerte la relación? (Lea los datos con `datos.emergencias(P)` y `datos.oni(P)`: vienen de la caché.)
""")
nb.solucion(r"""
import matplotlib.pyplot as plt
from riesgo import datos

e, oni = datos.emergencias(P), datos.oni(P)
sel = ind.filtrar(e, **cfg["datos"])
filas = []
for rezago in range(7):
    ef = ind.efecto_oni(ind.serie_mensual(sel, oni, rezago))
    filas.append({"rezago": rezago, "factor": ef["factor"], "lo": ef["ic95"][0], "hi": ef["ic95"][1]})
r = pd.DataFrame(filas)
fig, ax = plt.subplots(figsize=(6, 3))
ax.errorbar(r["rezago"], r["factor"], yerr=[r["factor"] - r["lo"], r["hi"] - r["factor"]], fmt="o", capsize=3)
ax.axhline(1, color="grey", lw=0.8)
ax.set_xlabel("rezago del ONI (meses)")
ax.set_ylabel("factor por +1 °C de ONI")
plt.show()
r.round(3)
# El factor apenas cambia entre 0 y 3 meses: las fases ENSO duran muchos meses seguidos,
# así que con siete años de datos no se puede distinguir el rezago exacto.
""")

nb.ejercicio(4, r"""
**Reto: reprodúzcalo en una carpeta limpia.** Simule que es otra persona: copie a una carpeta nueva **solo** lo que iría en git (sin `datos/brutos/` ni `resultados/`), corra las pruebas y el pipeline, y compare las huellas de sus resultados con las originales. Si alguna difiere, revise `procedencia.json` de ambas carpetas. ¿Cambió la fuente o cambió el código?
""")
nb.solucion(r"""
Q = Path("reproduccion")
if Q.exists():
    shutil.rmtree(Q)
shutil.copytree(P, Q, ignore=shutil.ignore_patterns("brutos", "resultados*", "procedencia.json", "__pycache__",
                                                     ".pytest_cache", "config_masa.toml", "test_validacion.py"))
(Q / "datos/brutos").mkdir(parents=True)
# Si hizo el ejercicio 1, el código de Q ya incluye la validación del área: no cambia ningún resultado.
pruebas(carpeta=Q)
correr("pipeline.py", carpeta=Q)

comp = pd.DataFrame({"original": huellas(P / "resultados"), "reproduccion": huellas(Q / "resultados")})
comp["igual"] = comp["original"] == comp["reproduccion"]
print(comp)
p1 = json.loads((P / "datos/procedencia.json").read_text())
p2 = json.loads((Q / "datos/procedencia.json").read_text())
print("\nDatos brutos idénticos:", {k: p1[k]["sha256"] == p2[k]["sha256"] for k in p1})
""")

nb.md(r"""
## Resumen

| Pilar | Herramienta |
| --- | --- |
| Estructura | `src/`, `tests/`, `datos/brutos/`, `resultados/`; rutas desde la raíz del proyecto |
| Configuración | `config.toml` + `tomllib`; `--config` para variantes |
| Procedencia | Caché de descargas + `procedencia.json` (URL, licencia, fecha, SHA-256) |
| Código confiable | Funciones puras + `pytest` |
| Flujo | `python pipeline.py`, con `logging` |
| Determinismo | Semilla en la configuración, orden total al ordenar, metadatos de la corrida aparte |
| Entorno | `requirements.txt` con `==`; `uv.lock` o `pixi.lock` para más rigor |
| Publicación | `README.md`, licencia, `CITATION.cff`, GitHub Actions, release con DOI de Zenodo |

**Anterior:** [12 Índices de extremos climáticos con xclim](12-xclim-extremos.ipynb) · **Fin de la ruta:** vuelva a la [introducción de la sección Python](00-python.md) para ver los cursos recomendados.

## Para profundizar

- The Turing Way Community. (2022). *The Turing Way: A handbook for reproducible, ethical and collaborative research*. Zenodo. <https://doi.org/10.5281/zenodo.3233853>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L. y Teal, T. K. (2017). Good enough practices in scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
- Sandve, G. K., Nekrutenko, A., Taylor, J. y Hovig, E. (2013). Ten simple rules for reproducible computational research. *PLOS Computational Biology*, 9(10), e1003285. <https://doi.org/10.1371/journal.pcbi.1003285>
- Wilkinson, M. D. et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data*, 3, 160018. <https://doi.org/10.1038/sdata.2016.18>
- pytest. *Get started*. <https://docs.pytest.org/en/stable/getting-started.html>
- Citation File Format. <https://citation-file-format.github.io/>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
