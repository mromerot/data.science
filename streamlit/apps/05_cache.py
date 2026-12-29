import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

DATOS = Path(__file__).parent / "datos" / "emergencias.csv.gz"


def leer():
    return pd.read_csv(DATOS, parse_dates=["fecha"], dtype={"divipola": str})


@st.cache_data(ttl="1h", show_spinner="Leyendo los datos…")
def leer_con_cache():
    return leer()


def cronometrar(funcion):
    inicio = time.perf_counter()
    funcion()
    return 1000 * (time.perf_counter() - inicio)


st.title("¿Cuánto cuesta cada ejecución?")
st.button("Volver a ejecutar")

a, b = st.columns(2)
a.metric("Sin caché", f"{cronometrar(leer):.0f} ms", border=True)
b.metric("Con caché", f"{cronometrar(leer_con_cache):.0f} ms", border=True)
st.write("Última ejecución completa:", f"{datetime.now():%H:%M:%S}")


@st.fragment
def buscador():
    st.subheader("Un fragmento")
    texto = st.text_input("Buscar un municipio", "Mocoa")
    e = leer_con_cache()
    hallados = e[e["municipio"].str.contains(texto, case=False, regex=False)].tail(5)
    st.dataframe(hallados[["fecha", "departamento", "municipio", "evento", "personas"]], hide_index=True,
                 column_config={"fecha": st.column_config.DateColumn("fecha", format="DD/MM/YYYY")})
    st.write("Última ejecución del fragmento:", f"{datetime.now():%H:%M:%S}")


buscador()
