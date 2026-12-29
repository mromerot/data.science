import streamlit as st

from datos import cargar, miles

e = cargar()
st.title("Metodología")
st.markdown(f"""
**Fuente.** Emergencias reportadas a la Unidad Nacional para la Gestión del Riesgo de Desastres (UNGRD),
publicadas en [datos.gov.co](https://www.datos.gov.co): {miles(len(e))} reportes entre el {e['fecha'].min():%d/%m/%Y}
y el {e['fecha'].max():%d/%m/%Y}.

**Limpieza.** Se quitaron las filas repetidas y se unificaron los nombres de eventos y municipios.

**Lo que estas cifras no dicen**

- Un *reporte* no es un *desastre*: puede ser una vía cerrada o una inundación con miles de personas afectadas.
- Un aumento puede venir de más emergencias o de que se reporte mejor.
- Las personas afectadas se suman por reporte. Quien fue afectado dos veces cuenta dos veces.
- El mapa ubica cada reporte en la cabecera del municipio, no en el lugar del evento.
""")
