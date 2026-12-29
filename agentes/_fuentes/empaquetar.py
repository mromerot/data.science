"""Rehace agentes/mi-agente.zip con el código de las lecciones.  Uso: python agentes/_fuentes/empaquetar.py
Va en ZIP porque {download} de MyST agrega un código al nombre de los archivos sueltos y se rompen los import."""
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
with zipfile.ZipFile(AQUI / "mi-agente.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted((AQUI / "codigo").rglob("*.py")):
        info = zipfile.ZipInfo(f"mi-agente/{f.relative_to(AQUI / 'codigo')}", (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, f.read_bytes())
        print(info.filename)
