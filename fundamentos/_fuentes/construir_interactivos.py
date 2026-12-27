"""Une cada ilustración de <sección>/_fuentes/interactivos/ con los módulos comunes y escribe un archivo
autocontenido en <sección>/interactivos/.

Módulos comunes (en fundamentos/_fuentes/interactivos/): base.mjs (paleta, modo oscuro, controles) e iso.mjs
(dibujo isométrico y guion por pasos). Los que empiezan por «_» son datos que comparte una sección. MyST copia el .mjs de {anywidget} como un archivo suelto, así que no
puede importar otros módulos locales.
Uso: python fundamentos/_fuentes/construir_interactivos.py
"""
import re
from pathlib import Path

AQUI = Path(__file__).parent
RAIZ = AQUI.parents[1]
COMUNES = {n: (AQUI / "interactivos" / f"{n}.mjs").read_text(encoding="utf-8")
           .replace("export const", "const").replace("export function", "function") for n in ("base", "iso")}

for fuentes in sorted(RAIZ.glob("*/_fuentes/interactivos")):
    destino = fuentes.parents[1] / "interactivos"
    destino.mkdir(exist_ok=True)
    for f in sorted(fuentes.glob("*.mjs")):
        if f.stem in COMUNES or f.stem.startswith("_"):
            continue
        txt = f.read_text(encoding="utf-8")
        propios = {g.stem: g.read_text(encoding="utf-8").replace("export const", "const") for g in fuentes.glob("_*.mjs")}
        for n, codigo in (COMUNES | propios).items():
            txt = re.sub(rf'^import \{{[^}}]*\}} from "\./{n}\.mjs";\n',
                         lambda m: f"// --- {n}.mjs (incrustado) ---\n{codigo}// --- fin de {n}.mjs ---\n", txt, flags=re.M)
        (destino / f.name).write_text(txt, encoding="utf-8")
        print("escrito", (destino / f.name).relative_to(RAIZ))
