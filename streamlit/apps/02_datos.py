from pathlib import Path

import pandas as pd
import streamlit as st

AZUL = "#1a6fa3"
DATOS = Path(__file__).parent / "datos" / "emergencias.csv.gz"

st.set_page_config(page_title="Emergencias de 2024", page_icon="🌧️", layout="wide")


def miles(n):
    return f"{n:,.0f}".replace(",", " ")


e = pd.read_csv(DATOS, parse_dates=["fecha"], dtype={"divipola": str})
e = e[e["fecha"].dt.year == 2024]

st.title("Emergencias de 2024 en Colombia")
st.markdown("Reportes de la **UNGRD** en [datos.gov.co](https://www.datos.gov.co).")

# --- cifras ---
a, b, c = st.columns(3)
a.metric("Reportes", miles(len(e)), border=True)
b.metric("Personas afectadas", miles(e["personas"].sum()), border=True)
c.metric("Muertes", miles(e["muertos"].sum()), border=True)

# --- gráficos ---
izq, der = st.columns(2)
with izq:
    st.subheader("Reportes por mes")
    por_mes = e.groupby(e["fecha"].dt.month).size().rename("reportes")
    por_mes.index.name = "mes"
    st.line_chart(por_mes, color=AZUL, x_label="mes", y_label="reportes")
with der:
    st.subheader("Los ocho tipos más frecuentes")
    tipos = e["evento"].value_counts().head(8).rename("reportes").reset_index()
    st.bar_chart(tipos, x="evento", y="reportes", horizontal=True, sort="-reportes", color=AZUL, x_label="", y_label="")

# --- mapa ---
st.subheader("Municipios con más reportes")
mun = (e.dropna(subset=["latitud"])
        .groupby(["departamento", "municipio", "latitud", "longitud"])
        .agg(reportes=("evento", "size"), personas=("personas", "sum"))
        .reset_index().sort_values("reportes", ascending=False))
mun["radio"] = mun["reportes"] ** 0.5 * 2500        # metros: el área del círculo crece con los reportes
st.map(mun, latitude="latitud", longitude="longitud", size="radio", color="#1a6fa388", zoom=4.3)

# --- tabla ---
st.dataframe(
    mun[["departamento", "municipio", "reportes", "personas"]].head(100),
    hide_index=True,
    column_config={
        "departamento": "Departamento",
        "municipio": "Municipio",
        "reportes": st.column_config.ProgressColumn("Reportes", format="%d", max_value=int(mun["reportes"].max())),
        "personas": st.column_config.NumberColumn("Personas afectadas", help="Suma de lo reportado en el año"),
    },
)
