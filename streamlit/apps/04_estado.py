from pathlib import Path

import pandas as pd
import streamlit as st

DATOS = Path(__file__).parent / "datos" / "emergencias.csv.gz"

e = pd.read_csv(DATOS, parse_dates=["fecha"], dtype={"divipola": str})
e["lugar"] = e["municipio"] + " (" + e["departamento"] + ")"
lugares = sorted(e["lugar"].unique())

# La primera vez, la lista sale de la dirección (?ver=...); después vive en session_state
if "lista" not in st.session_state:
    st.session_state.lista = [x for x in st.query_params.get_all("ver") if x in lugares]


def agregar():
    lugar = st.session_state.nuevo
    if lugar and lugar not in st.session_state.lista:
        st.session_state.lista.append(lugar)
    st.session_state.nuevo = None          # deja el selector vacío


def quitar(lugar):
    st.session_state.lista.remove(lugar)


st.title("Municipios en seguimiento")
st.selectbox("Agregue un municipio", lugares, index=None, key="nuevo", on_change=agregar,
             placeholder="Escriba el nombre…")

for lugar in st.session_state.lista:
    suyos = e[e["lugar"] == lugar]
    with st.container(border=True, horizontal=True, vertical_alignment="center"):
        st.markdown(f"**{lugar}**  \n{len(suyos)} reportes · el último, el {suyos['fecha'].max():%d/%m/%Y}")
        st.button("Quitar", key=f"quitar-{lugar}", on_click=quitar, args=(lugar,))

if not st.session_state.lista:
    st.info("La lista está vacía.")

st.query_params["ver"] = st.session_state.lista        # la dirección guarda la lista y se puede compartir
