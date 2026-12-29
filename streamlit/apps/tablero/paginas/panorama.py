import altair as alt
import streamlit as st

from datos import AZUL, GRIS, MESES, cargar, filtrar, miles, resumen

anio, departamento = st.session_state.anio, st.session_state.departamento
e = filtrar(cargar(), departamento)
del_anio = e[e["anio"] == anio]

st.title(f"{departamento}, {anio}")

for columna, (nombre, (valor, cambio)) in zip(st.columns(3), resumen(e, anio).items()):
    delta = None if cambio is None else f"{'+' if cambio > 0 else ''}{miles(cambio)} frente a {anio - 1}"
    columna.metric(nombre.capitalize(), miles(valor), delta, delta_color="off", border=True)

if del_anio.empty:
    st.info("No hay reportes con esos filtros.")
    st.stop()

izq, der = st.columns([3, 2])
with izq.container(border=True):
    st.subheader("Reportes por mes")
    st.caption(f"En azul, {anio}. En gris, los demás años.")
    m = e.groupby(["anio", "mes"]).size().unstack(fill_value=0).stack().rename("reportes").reset_index()
    m["nombre"] = m["mes"].map(lambda i: MESES[i - 1])
    base = alt.Chart(m).encode(
        x=alt.X("nombre:N", sort=MESES, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("reportes:Q", title=None, axis=alt.Axis(format="d")),
        detail="anio:N", tooltip=[alt.Tooltip("anio:N", title="año"), alt.Tooltip("nombre:N", title="mes"), "reportes"])
    otros = base.transform_filter(alt.datum.anio != int(anio)).mark_line(color=GRIS, strokeWidth=1, opacity=0.6)
    este = base.transform_filter(alt.datum.anio == int(anio)).mark_line(color=AZUL, strokeWidth=3, point={"color": AZUL, "size": 60})
    st.altair_chart(otros + este, height=320)

with der.container(border=True):
    st.subheader("Tipos de evento")
    st.caption("Los ocho con más reportes")
    t = del_anio["evento"].value_counts().head(8).rename("reportes").reset_index()
    barras = alt.Chart(t).encode(
        x=alt.X("reportes:Q", axis=None),
        y=alt.Y("evento:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200, ticks=False, domain=False)),
        tooltip=["evento", "reportes"])
    st.altair_chart(barras.mark_bar(color=AZUL, height={"band": 0.7}, cornerRadiusEnd=4)
                    + barras.mark_text(align="left", dx=4, color="gray").encode(text="reportes:Q"), height=320)
