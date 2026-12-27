"""Escribe interactivos/_familias.mjs: familias afectadas por reporte (UNGRD, 2019–2025) como [valor, veces].

Lo usan las ilustraciones del cuaderno 07.1. Uso: python python/_fuentes/extraer_familias.py
"""
import sys
from pathlib import Path

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "utiles"))
import ungrd  # noqa: E402

e = ungrd.cargar_emergencias()
f = e.loc[(e["familias"] > 0) & (e["fecha"].dt.year <= 2025), "familias"].astype(int).value_counts().sort_index()
pares = ",".join(f"{v},{n}" for v, n in f.items())
(AQUI / "interactivos" / "_familias.mjs").write_text(
    f"// Familias afectadas por reporte, UNGRD 2019–2025 ({f.sum()} reportes): valor, veces, valor, veces…\n"
    f"export const FAMILIAS = [{pares}];\n", encoding="utf-8")
print(f.sum(), "reportes,", len(f), "valores distintos")
