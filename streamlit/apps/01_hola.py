import streamlit as st

st.title("¿Cuánta agua recoge un techo?")

lluvia = st.slider("Lluvia del día (mm)", 0, 200, 40)
area = st.number_input("Área del techo (m²)", 1, 5000, 60)

litros = lluvia * area          # 1 mm de lluvia sobre 1 m² es 1 litro
st.metric("Agua recogida", f"{litros} litros")

if lluvia > 100:
    st.warning("Más de 100 mm en un día es una lluvia muy fuerte.")
