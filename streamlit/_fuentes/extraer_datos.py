"""Escribe apps/datos/emergencias.csv.gz: reportes de la UNGRD 2019–2025, limpios y con la coordenada de la cabecera.

Lo usan las apps de la sección Streamlit. Uso: python streamlit/_fuentes/extraer_datos.py [copia.parquet]
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "python" / "utiles"))
import ungrd  # noqa: E402

EVENTOS = {"MOVIMIENTO EN MASA": "Movimiento en masa", "INUNDACION": "Inundación", "CRECIENTE SUBITA": "Creciente súbita",
           "EROSION COSTERA": "Erosión costera", "TORMENTA ELECTRICA": "Tormenta eléctrica", "EXPLOSION": "Explosión",
           "ACTIVIDAD VOLCANICA": "Actividad volcánica", "INMERSION": "Inmersión", "SEQUIA": "Sequía",
           "ACCIDENTE TRANSPORTE AEREO": "Accidente transporte aéreo",
           "CONTAMINACION AMBIENTAL": "Contaminación ambiental", "EROSION": "Erosión", "INTOXICACION": "Intoxicación",
           "ACCIDENTE MARITIMO": "Accidente marítimo", "ACCIDENTE TECNOLOGICO": "Accidente tecnológico", "DANO": "Daño",
           "ACCIDENTE TRANSPORTE MARITIMO O FLUVIAL": "Accidente transporte marítimo o fluvial",
           "AGLOMERACION DE PUBLICO": "Aglomeración de público",
           "CICLON TROPICAL: DEPRESION/TORMENTA/HURACAN": "Ciclón tropical: depresión, tormenta o huracán"}
MENORES = {"De", "Del", "La", "Las", "Los", "El", "Y"}


def titulo(texto: str) -> str:
    """«SAN VICENTE DEL CAGUÁN» → «San Vicente del Caguán»."""
    p = str(texto).title().split()
    return " ".join([p[0], *(w.lower() if w in MENORES else w for w in p[1:])]) if p else ""


e = ungrd.cargar_emergencias(sys.argv[1]) if len(sys.argv) > 1 else ungrd.cargar_emergencias()
e = e[(e["departamento"] != "PERU") & (e["fecha"].dt.year <= 2025)].drop(columns="fuente")
d = ungrd.cargar_divipola()[["divipola", "municipio_dane", "departamento_dane", "latitud", "longitud"]]
d["divipola"] = d["divipola"].str.zfill(5)
por_dep = d.drop_duplicates("departamento_dane")["departamento_dane"]
departamentos = {ungrd.normalizar(x): titulo(x) for x in por_dep}
departamentos |= {k: "Bogotá" for k in departamentos if k.startswith("BOGOTA")}
departamentos |= {k: "San Andrés" for k in departamentos if "SAN ANDRES" in k}
corto = {"SAN ANDRES": "San Andrés", "BOGOTA": "Bogotá", "BOGOTA, D.C.": "Bogotá", "VALLE": "Valle del Cauca"}
e = e.merge(d[["divipola", "municipio_dane", "departamento_dane", "latitud", "longitud"]], on="divipola", how="left")
# Con código DIVIPOLA manda el departamento oficial: Bogotá viene a veces como CUNDINAMARCA
oficial = e["departamento_dane"].map(ungrd.normalizar)
reportado = e["departamento"].map(lambda x: departamentos.get(x) or corto.get(x) or titulo(x))
e["departamento"] = oficial.map(departamentos).fillna(reportado)
cambian = e.loc[e["departamento"] != reportado, "departamento"]
print("departamento corregido por DIVIPOLA:", cambian.value_counts().to_dict())
e["municipio"] = e["municipio_dane"].fillna(e["municipio"]).map(titulo).replace({"Bogotá, D.C.": "Bogotá"})
e["evento"] = e["evento"].map(lambda x: EVENTOS.get(x, x.capitalize()))
e["muertos"] = e["muertos"].fillna(0).astype(int)
e = e[["fecha", "departamento", "municipio", "divipola", "evento", "muertos", "heridos", "personas", "familias",
       "hectareas", "latitud", "longitud"]].sort_values(["fecha", "departamento", "municipio"], kind="stable")
salida = RAIZ / "streamlit" / "apps" / "datos" / "emergencias.csv.gz"
e.to_csv(salida, index=False, date_format="%Y-%m-%d", compression={"method": "gzip", "mtime": 0})
print(len(e), "filas ·", salida.stat().st_size // 1024, "KB")
print(sorted(e["departamento"].unique()))
print(sorted(e["evento"].unique()))
print("sin coordenada:", int(e["latitud"].isna().sum()))
