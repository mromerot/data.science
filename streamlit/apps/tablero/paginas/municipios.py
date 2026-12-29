import streamlit as st

from datos import cargar, filtrar

anio, departamento = st.session_state.anio, st.session_state.departamento
e = filtrar(cargar(), departamento)
e = e[e["anio"] == anio]

st.title(f"Municipios de {departamento}, {anio}" if departamento != "Todo el país" else f"Municipios, {anio}")

tabla = (e.groupby(["divipola", "municipio", "departamento", "latitud", "longitud"])
          .agg(reportes=("evento", "size"), personas=("personas", "sum"), muertes=("muertos", "sum"))
          .reset_index().sort_values("reportes", ascending=False, ignore_index=True))
if tabla.empty:
    st.info("No hay reportes con esos filtros.")
    st.stop()

izq, der = st.columns(2)
with izq:
    st.caption("Marque una fila para ver sus reportes.")
    eleccion = st.dataframe(
        tabla, hide_index=True, height=460, on_select="rerun", selection_mode="single-row", key=f"tabla-{anio}-{departamento}",
        column_order=["municipio", "departamento", "reportes", "personas", "muertes"],
        column_config={"municipio": "Municipio", "departamento": "Departamento", "personas": "Personas", "muertes": "Muertes",
                       "reportes": st.column_config.ProgressColumn("Reportes", format="%d", max_value=int(tabla["reportes"].max()))})
filas = eleccion.selection.rows
with der:
    puntos = tabla.iloc[filas] if filas else tabla
    st.caption("El área de cada círculo crece con los reportes.")
    # Con un solo punto, Streamlit acerca el mapa hasta dejarlo dentro del círculo: se fija el zoom
    st.map(puntos.assign(radio=puntos["reportes"] ** 0.5 * 2500), latitude="latitud", longitude="longitud",
           size="radio", color="#1a6fa399", height=460, zoom=8 if filas else None)

if filas:
    uno = tabla.iloc[filas[0]]
    st.subheader(f"{uno['municipio']}: {uno['reportes']} reportes")
    st.dataframe(e.loc[e["divipola"] == uno["divipola"], ["fecha", "evento", "personas", "familias", "muertos", "hectareas"]],
                 hide_index=True, column_config={"fecha": st.column_config.DateColumn("fecha", format="DD/MM/YYYY")})
