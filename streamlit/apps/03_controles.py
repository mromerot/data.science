from pathlib import Path

import pandas as pd
import streamlit as st

DATOS = Path(__file__).parent / "datos" / "emergencias.csv.gz"
MEDIDAS = {"Reportes": "reportes", "Personas": "personas", "Muertes": "muertos"}

e = pd.read_csv(DATOS, parse_dates=["fecha"], dtype={"divipola": str})
e["anio"] = e["fecha"].dt.year

st.title("Explorador de emergencias")

with st.sidebar:
    st.header("Filtros")
    departamentos = st.multiselect("Departamentos", sorted(e["departamento"].unique()), placeholder="Todos")
    desde, hasta = st.slider("Años", 2019, 2025, (2019, 2025))
    evento = st.selectbox("Tipo de evento", ["Todos", *e["evento"].value_counts().index[:10]])

f = e[e["anio"].between(desde, hasta)]
if departamentos:
    f = f[f["departamento"].isin(departamentos)]
if evento != "Todos":
    f = f[f["evento"] == evento]

if f.empty:
    st.info("Ningún reporte cumple esos filtros. Quite alguno.")
    st.stop()

medida = st.segmented_control("Medida", list(MEDIDAS), default="Reportes", required=True)
tabla = f.groupby("anio").agg(reportes=("evento", "size"), personas=("personas", "sum"), muertos=("muertos", "sum"))
tabla.index = tabla.index.astype(str)

st.bar_chart(tabla[MEDIDAS[medida]], color="#1a6fa3", x_label="", y_label=medida.lower())
st.caption(f"{len(f)} reportes seleccionados de {len(e)}.")

st.download_button("Descargar la selección (CSV)", f.to_csv(index=False).encode("utf-8-sig"),
                   file_name="emergencias.csv", mime="text/csv", on_click="ignore", icon=":material/download:")
