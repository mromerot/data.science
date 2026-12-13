"""Carga y armoniza datos abiertos usados en los cuadernos de la sección Python.

- Emergencias reportadas a la UNGRD, 2019–2025, en datos.gov.co (tres conjuntos con columnas distintas).
- Códigos DIVIPOLA de municipios (DANE, en datos.gov.co).
- Índice Oceánico de El Niño (ONI) de la NOAA.
- Anomalía de la temperatura media global anual (NOAA NCEI).

El cuaderno 05 explica paso a paso lo que hace cargar_emergencias(); los cuadernos 06 y 07 solo la usan.
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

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


def normalizar(texto) -> str | None:
    """Mayúsculas, sin tildes y sin espacios sobrantes: 'Inundación ' → 'INUNDACION'."""
    if pd.isna(texto):
        return None
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return " ".join(t.upper().split())


def cargar_emergencias(cache: str | Path = "datos/emergencias_2019_2025.parquet") -> pd.DataFrame:
    """Une las emergencias 2019–2025 en una sola tabla con columnas comunes.

    La primera vez descarga de datos.gov.co (unos segundos) y guarda una copia en `cache`.
    """
    cache = Path(cache)
    if cache.exists():
        return pd.read_parquet(cache)
    partes = []
    for id_, renombrar in FUENTES_EMERGENCIAS.items():
        d = pd.read_csv(SOCRATA.format(id=id_), dtype=str).rename(columns=renombrar)
        d = d[COLUMNAS].assign(fuente=id_)
        partes.append(d)
    e = pd.concat(partes, ignore_index=True)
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
    d = pd.read_csv(SOCRATA.format(id="gdxc-w37w"), dtype=str)
    for c in ["latitud", "longitud"]:
        d[c] = pd.to_numeric(d[c].str.replace(",", ".", regex=False), errors="coerce")
    return d.rename(columns={"cod_mpio": "divipola", "dpto": "departamento_dane", "nom_mpio": "municipio_dane"})


MES_CENTRAL = {"DJF": 1, "JFM": 2, "FMA": 3, "MAM": 4, "AMJ": 5, "MJJ": 6,
               "JJA": 7, "JAS": 8, "ASO": 9, "SON": 10, "OND": 11, "NDJ": 12}


def cargar_oni() -> pd.DataFrame:
    """ONI mensual: cada temporada de tres meses se asigna a su mes central (DJF → enero)."""
    o = pd.read_csv("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", sep=r"\s+")
    o["fecha"] = pd.to_datetime(dict(year=o["YR"], month=o["SEAS"].map(MES_CENTRAL), day=1))
    o = o.rename(columns={"ANOM": "oni"})[["fecha", "oni"]]
    o["fase"] = pd.cut(o["oni"], [-10, -0.5, 0.4999, 10], labels=["La Niña", "Neutral", "El Niño"])
    return o


def cargar_temperatura_global() -> pd.DataFrame:
    """Anomalía anual de la temperatura global (tierra y océano, °C respecto a 1901–2000), NOAA NCEI."""
    url = ("https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/global/time-series/"
           "globe/land_ocean/12/12/1850-2026/data.csv")
    t = pd.read_csv(url, comment="#")
    t.columns = ["anio", "anomalia"]
    return t
