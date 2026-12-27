"""Escribe interactivos/_tablero.mjs: reportes, personas y muertes por departamento, tipo y mes (UNGRD, 2019–2025).

Lo usa el tablero del cuaderno 12. Uso: python aprendizaje/_fuentes/extraer_tablero.py
"""
import json
import sys
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "python" / "utiles"))
import ungrd  # noqa: E402

NOMBRES = {"INCENDIO FORESTAL": "Incendio forestal", "MOVIMIENTO EN MASA": "Movimiento en masa", "INUNDACION": "Inundación",
           "VENDAVAL": "Vendaval", "INCENDIO ESTRUCTURAL": "Incendio estructural", "CRECIENTE SUBITA": "Creciente súbita"}
TILDES = {"Atlantico": "Atlántico", "Bogota, D.C.": "Bogotá", "Bolivar": "Bolívar", "Boyaca": "Boyacá", "Caqueta": "Caquetá", "Choco": "Chocó",
          "Cordoba": "Córdoba", "Guainia": "Guainía", "Narino": "Nariño", "Quindio": "Quindío", "San Andres": "San Andrés", "Vaupes": "Vaupés",
          "Norte De Santander": "Norte de Santander", "Valle Del Cauca": "Valle del Cauca"}
e = ungrd.cargar_emergencias()
e = e[(e["departamento"] != "PERU") & (e["fecha"].dt.year <= 2025)].copy()
e["tipo"] = e["evento"].map(NOMBRES).fillna("Otros")
e["dep"] = e["departamento"].str.title().replace(TILDES)
e["m"] = (e["fecha"].dt.year - 2019) * 12 + e["fecha"].dt.month - 1
deps, tipos = sorted(e["dep"].unique()), [*NOMBRES.values(), "Otros"]
g = e.groupby(["dep", "tipo", "m"]).agg(n=("evento", "size"), p=("personas", "sum"), f=("muertos", "sum")).reset_index()
plano = [int(v) for f in g.itertuples() for v in (deps.index(f.dep), tipos.index(f.tipo), f.m, f.n, f.p, f.f)]
(AQUI / "interactivos" / "_tablero.mjs").write_text(
    "// UNGRD 2019–2025, agregado: departamento, tipo, mes (0 = enero de 2019), reportes, personas, muertes…\n"
    f"export const DEPS = {json.dumps(deps, ensure_ascii=False)};\nexport const TIPOS = {json.dumps(tipos, ensure_ascii=False)};\n"
    f"export const CUBO = [{','.join(map(str, plano))}];\n", encoding="utf-8")
print(len(g), "filas;", g["n"].sum(), "reportes;", len(deps), "departamentos")
