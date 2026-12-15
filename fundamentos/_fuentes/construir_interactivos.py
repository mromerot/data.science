"""Une cada ilustración de _fuentes/interactivos/ con base.mjs y escribe un módulo autocontenido en interactivos/.

MyST copia el .mjs de {anywidget} como un archivo suelto, así que no puede importar otros módulos locales.
Uso: python fundamentos/_fuentes/construir_interactivos.py
"""
import re
from pathlib import Path

AQUI = Path(__file__).parent
FUENTES, DESTINO = AQUI / "interactivos", AQUI.parent / "interactivos"
base = (FUENTES / "base.mjs").read_text(encoding="utf-8").replace("export const", "const").replace("export function", "function")
DESTINO.mkdir(exist_ok=True)
for f in sorted(FUENTES.glob("*.mjs")):
    if f.name == "base.mjs":
        continue
    txt = f.read_text(encoding="utf-8")
    txt = re.sub(r'^import \{[^}]*\} from "\./base\.mjs";\n', lambda m: "// --- base.mjs (incrustado) ---\n" + base + "// --- fin de base.mjs ---\n", txt, flags=re.M)
    (DESTINO / f.name).write_text(txt, encoding="utf-8")
    print("escrito", DESTINO / f.name)
