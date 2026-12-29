"""Escribe mis-apps.zip con todo lo que hay en apps/, dentro de una carpeta «mis-apps».

Se descarga en la página 1. Va en un ZIP porque MyST cambia el nombre de los archivos que se descargan sueltos.
Uso, después de cambiar cualquier app: python streamlit/_fuentes/empaquetar.py
"""
import zipfile
from pathlib import Path

SECCION = Path(__file__).resolve().parents[1]
archivos = sorted(p for p in (SECCION / "apps").rglob("*")
                  if p.is_file() and p.name != ".DS_Store" and not {"__pycache__", ".pytest_cache", ".venv"} & set(p.parts))
with zipfile.ZipFile(SECCION / "mis-apps.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in archivos:
        info = zipfile.ZipInfo(f"mis-apps/{p.relative_to(SECCION / 'apps').as_posix()}", (2026, 1, 1, 0, 0, 0))
        info.external_attr = 0o644 << 16
        z.writestr(info, p.read_bytes(), zipfile.ZIP_DEFLATED)
print(len(archivos), "archivos")
