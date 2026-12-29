"""Lectura y cálculos del tablero. Sin elementos de pantalla, para poder probarlos aparte."""
from pathlib import Path

import pandas as pd
import streamlit as st

ARCHIVO = Path(__file__).parents[1] / "datos" / "emergencias.csv.gz"
AZUL, GRIS = "#1a6fa3", "#9aa5b1"
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


@st.cache_data
def cargar() -> pd.DataFrame:
    e = pd.read_csv(ARCHIVO, parse_dates=["fecha"], dtype={"divipola": str})
    return e.assign(anio=e["fecha"].dt.year, mes=e["fecha"].dt.month)


def filtrar(e: pd.DataFrame, departamento: str) -> pd.DataFrame:
    return e if departamento == "Todo el país" else e[e["departamento"] == departamento]


def resumen(e: pd.DataFrame, anio: int) -> dict:
    """Totales del año y cambio frente al anterior (None si no hay año anterior)."""
    totales = e.groupby("anio").agg(reportes=("evento", "size"), personas=("personas", "sum"), muertes=("muertos", "sum"))
    totales = totales.reindex(range(2019, 2026), fill_value=0)
    actual = totales.loc[anio]
    previo = totales.loc[anio - 1] if anio > 2019 else None
    return {k: (int(actual[k]), None if previo is None else int(actual[k] - previo[k])) for k in totales.columns}


def miles(n: float) -> str:
    return f"{n:,.0f}".replace(",", " ")
