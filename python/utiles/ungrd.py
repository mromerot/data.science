"""Carga y armoniza datos abiertos usados en los cuadernos de la sección Python.

- Emergencias reportadas a la UNGRD, 2019–2025, en datos.gov.co (tres conjuntos con columnas distintas).
- Códigos DIVIPOLA de municipios (DANE, en datos.gov.co).
- Índice Oceánico de El Niño (ONI) de la NOAA.
- Anomalía de la temperatura media global anual (NOAA NCEI).
- Polígonos municipales con código DIVIPOLA (MGN 2020 vía geoBoundaries; requiere geopandas).

El cuaderno 05 explica paso a paso lo que hace cargar_emergencias(); los cuadernos 06 y 07 solo la usan. El 08 explica cargar_municipios().
"""
from __future__ import annotations

import time
import unicodedata
from pathlib import Path
from urllib.error import HTTPError, URLError

import pandas as pd

SOCRATA = "https://www.datos.gov.co/resource/{id}.csv?$limit=100000"

# id del conjunto en datos.gov.co → cómo se llaman allí las columnas que armonizamos
FUENTES_EMERGENCIAS = {
    "wwkg-r6te": {"divipola": "divipola", "fallecidos": "muertos"},                    # 2019–2022
    "rgre-6ak4": {"codificaci_n_segun_divipola": "divipola", "fallecidos": "muertos"},  # 2023–2024
    "2343-nuqp": {"codificaci_n_segun_divipola": "divipola"},                          # 2025
}
COLUMNAS = ["fecha", "departamento", "municipio", "divipola", "evento",
            "muertos", "heridos", "personas", "familias", "hectareas"]

# Nombres de evento que cambiaron entre años o vienen con variantes
EVENTOS_EQUIVALENTES = {
    "INCENDIO DE COBERTURA VEGETAL": "INCENDIO FORESTAL",
    "IMERSION": "INMERSION",
    "ACCIDENTE DE TRANSPORTE TERRESTRE": "ACCIDENTE TRANSPORTE TERRESTRE",
    "ACCIDENTE AEREO": "ACCIDENTE TRANSPORTE AEREO",
    "ACTIVACION VOLCANICA": "ACTIVIDAD VOLCANICA",
    "COLAPSO": "COLAPSO ESTRUCTURAL",
    "CONTAMINACION": "CONTAMINACION AMBIENTAL",
    "0": None,
    "NO REGISTRA": None,
}


def _leer_csv(url: str, intentos: int = 4, pausa: float = 5, **opciones) -> pd.DataFrame:
    """pd.read_csv que reintenta si el portal está caído o saturado (HTTP 429 o 5xx, sin conexión)."""
    for intento in range(1, intentos + 1):
        try:
            return pd.read_csv(url, **opciones)
        except (URLError, TimeoutError, ConnectionError) as error:
            pasajero = not isinstance(error, HTTPError) or error.code == 429 or error.code >= 500
            if not pasajero:                      # p. ej. 404: repetir no sirve
                raise
            if intento == intentos:
                servidor = url.split("/")[2]
                raise RuntimeError(f"{servidor} no responde después de {intentos} intentos ({error}). "
                                   "Suele ser pasajero: vuelva a ejecutar la celda en unos minutos.") from error
            time.sleep(pausa * intento)


def normalizar(texto) -> str | None:
    """Mayúsculas, sin tildes y sin espacios sobrantes: 'Inundación ' → 'INUNDACION'."""
    if pd.isna(texto):
        return None
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(t.upper().split())


# Nombres de municipio en los reportes que no se derivan del nombre oficial de la DIVIPOLA
ALIAS_MUNICIPIOS = {
    "MOMPOS": "SANTA CRUZ DE MOMPOX",
    "CHIBOLO": "CHIVOLO",
    "CANTON DE SAN PABLO": "EL CANTON DEL SAN PABLO",
    "BELEN DE BAJIRA": "NUEVO BELEN DE BAJIRA",
    "LA URIBE": "URIBE",
    "MAGUI PAYAN": "MAGUI",
}


def asignar_divipola(departamento: pd.Series, municipio: pd.Series, divipola: pd.DataFrame) -> pd.Series:
    """Código DIVIPOLA a partir de los nombres de departamento y municipio.

    Busca, en orden: nombre exacto en el departamento; nombre sin espacios; un único nombre
    oficial que contenga al reportado como palabras completas («CALI» → «SANTIAGO DE CALI»);
    alias conocidos. Bogotá se reconoce aunque venga con departamento CUNDINAMARCA.
    Lo que no se puede asignar (p. ej. municipio «DEPARTAMENTO») queda vacío.
    """
    ofi = pd.DataFrame({"dep": divipola["departamento_dane"].map(normalizar),
                        "mun": divipola["municipio_dane"].map(normalizar),
                        "cod": divipola["divipola"]})
    por_dep = {d: g for d, g in ofi.groupby("dep")}

    def uno(dep, mun):
        if dep is None or mun is None:
            return None
        if "BOGOTA" in mun:
            return "11001"
        mun = ALIAS_MUNICIPIOS.get(mun, mun)
        g = por_dep.get(dep)
        if g is None:
            return None
        for cand in (g[g["mun"] == mun],
                     g[g["mun"].str.replace(" ", "") == mun.replace(" ", "")],
                     g[(" " + g["mun"] + " ").str.contains(" " + mun + " ", regex=False)]):
            if len(cand) == 1:
                return cand["cod"].iloc[0]
        return None

    pares = pd.DataFrame({"d": departamento.map(normalizar), "m": municipio.map(normalizar)})
    unicos = pares.drop_duplicates().copy()
    unicos["cod"] = [uno(d, m) for d, m in zip(unicos["d"], unicos["m"])]
    return pares.merge(unicos, on=["d", "m"], how="left")["cod"].set_axis(departamento.index)


def cargar_emergencias(cache: str | Path = "datos/emergencias_2019_2025_v2.parquet") -> pd.DataFrame:
    """Une las emergencias 2019–2025 en una sola tabla con columnas comunes.

    La primera vez descarga de datos.gov.co (unos segundos) y guarda una copia en `cache`.
    Quita las filas crudas idénticas: el conjunto 2019–2022 (wwkg-r6te) trae 9 170, casi
    todas de 2022 (ver el cuaderno 06 de Fundamentos). La caché `_v2` ya viene sin ellas.
    """
    cache = Path(cache)
    if cache.exists():
        return pd.read_parquet(cache)
    partes = []
    for id_, renombrar in FUENTES_EMERGENCIAS.items():
        d = _leer_csv(SOCRATA.format(id=id_), dtype=str)
        d = d.drop_duplicates().rename(columns=renombrar)     # duplicados exactos sobre todas las columnas crudas
        d = d[COLUMNAS].assign(fuente=id_)
        partes.append(d)
    e = pd.concat(partes, ignore_index=True)
    # En 2343-nuqp (2025) la columna de código DIVIPOLA es un consecutivo, no un código:
    # se reconstruye a partir de los nombres (ver cuaderno 05).
    n25 = e["fuente"] == "2343-nuqp"
    e.loc[n25, "divipola"] = asignar_divipola(e.loc[n25, "departamento"], e.loc[n25, "municipio"], cargar_divipola())
    e["fecha"] = pd.to_datetime(e["fecha"])
    for c in ["muertos", "heridos", "personas", "familias", "hectareas"]:
        e[c] = pd.to_numeric(e[c], errors="coerce")
    e["divipola"] = pd.to_numeric(e["divipola"], errors="coerce").astype("Int64").astype(str).str.zfill(5)
    e.loc[e["divipola"].str.contains("NA"), "divipola"] = pd.NA
    for c in ["departamento", "municipio", "evento"]:
        e[c] = e[c].map(normalizar)
    e["evento"] = e["evento"].replace(EVENTOS_EQUIVALENTES)
    e = e.dropna(subset=["evento"]).reset_index(drop=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    e.to_parquet(cache, index=False)
    return e


def cargar_divipola() -> pd.DataFrame:
    """Municipios de Colombia con código DIVIPOLA de 5 dígitos y coordenadas de la cabecera."""
    d = _leer_csv(SOCRATA.format(id="gdxc-w37w"), dtype=str)
    for c in ["latitud", "longitud"]:
        d[c] = pd.to_numeric(d[c].str.replace(",", ".", regex=False), errors="coerce")
    return d.rename(columns={"cod_mpio": "divipola", "dpto": "departamento_dane", "nom_mpio": "municipio_dane"})


MES_CENTRAL = {"DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
               "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12}


def cargar_oni() -> pd.DataFrame:
    """ONI mensual: cada temporada de tres meses se asigna a su mes central (DJF → enero)."""
    o = _leer_csv("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", sep=r"\s+")
    o["fecha"] = pd.to_datetime(dict(year=o["YR"], month=o["SEAS"].map(MES_CENTRAL), day=1))
    o = o.rename(columns={"ANOM": "oni"})[["fecha", "oni"]]
    o["fase"] = pd.cut(o["oni"], [-10, -0.5, 0.4999, 10], labels=["La Niña", "Neutral", "El Niño"])
    return o


def cargar_temperatura_global() -> pd.DataFrame:
    """Anomalía anual de la temperatura global (tierra y océano, °C respecto a 1901–2000), NOAA NCEI."""
    url = ("https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/"
           "globe/land_ocean/12/12/1850-2026/data.csv")
    t = _leer_csv(url, comment="#")
    t.columns = ["anio", "anomalia"]
    return t


URL_MUNICIPIOS = ("https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/"
                  "gbOpen/COL/ADM2/geoBoundaries-COL-ADM2_simplified.geojson")


def cargar_municipios(cache: str | Path = "datos/municipios.parquet"):
    """Polígonos municipales (MGN 2020 del DANE vía geoBoundaries, CC BY 4.0) con código DIVIPOLA.

    El código se asigna con una unión espacial de las cabeceras (DIVIPOLA) y se corrigen
    los casos ambiguos por nombre, como se explica en el cuaderno 08. Devuelve EPSG:4326
    y la columna `area_km2` medida en MAGNA-SIRGAS Origen-Nacional (EPSG:9377).
    """
    import geopandas as gpd

    cache = Path(cache)
    if cache.exists():
        return gpd.read_parquet(cache)
    mun = gpd.read_file(URL_MUNICIPIOS)[["shapeID", "shapeName", "geometry"]]
    d = cargar_divipola()
    cab = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d["longitud"], d["latitud"]), crs=4326)
    u = gpd.sjoin(cab, mun, how="left", predicate="within")
    u["coincide"] = u["municipio_dane"].map(normalizar) == u["shapeName"].map(normalizar)
    u = u.sort_values("coincide", ascending=False)
    u.loc[u["shapeID"].duplicated(), "shapeID"] = None
    libres = mun.loc[~mun["shapeID"].isin(u["shapeID"])]
    libres = libres.assign(clave=libres["shapeName"].map(normalizar)).drop_duplicates("clave")
    sueltas = u["shapeID"].isna()
    u.loc[sueltas, "shapeID"] = u.loc[sueltas, "municipio_dane"].map(normalizar).map(libres.set_index("clave")["shapeID"])
    cols = ["shapeID", "divipola", "municipio_dane", "departamento_dane"]
    mun = mun.merge(u[cols].dropna(subset=["shapeID"]), on="shapeID", how="left")
    mun["area_km2"] = mun.to_crs(9377).area / 1e6
    cache.parent.mkdir(parents=True, exist_ok=True)
    mun.to_parquet(cache)
    return mun
