"""Tablero de emergencias. Se abre con: streamlit run app.py"""
import streamlit as st

from datos import cargar

st.set_page_config(page_title="Emergencias en Colombia", page_icon="🌧️", layout="wide")

pagina = st.navigation([
    st.Page("paginas/panorama.py", title="Panorama", icon=":material/monitoring:", default=True),
    st.Page("paginas/municipios.py", title="Municipios", icon=":material/location_on:"),
    st.Page("paginas/metodologia.py", title="Metodología", icon=":material/info:"),
])

# Los filtros van aquí, no en las páginas: así conservan su valor al pasar de una a otra
e = cargar()
with st.sidebar:
    st.selectbox("Año", sorted(e["anio"].unique(), reverse=True), key="anio")
    st.selectbox("Departamento", ["Todo el país", *sorted(e["departamento"].unique())], key="departamento")

pagina.run()
