"""Piezas comunes de los generadores de la sección «Aprendizaje automático e IA»."""
import importlib.util
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "python" / "_fuentes"))
from nb import Cuaderno  # noqa: E402,F401

# Reusa CARGAR_UNGRD de fundamentos/_fuentes/comun.py (mismo nombre de módulo: se carga por ruta)
_spec = importlib.util.spec_from_file_location("comun_fundamentos", RAIZ / "fundamentos" / "_fuentes" / "comun.py")
_fund = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fund)
CARGAR_UNGRD = _fund.CARGAR_UNGRD


def guardar(nb) -> None:
    nb.guardar(RAIZ)


def interactivo(nb, nombre: str) -> None:
    """Ilustración de aprendizaje/interactivos: {anywidget} en la web y una celda para Colab (oculta en la web)."""
    nb.md(f":::{{anywidget}} interactivos/{nombre}.mjs\n:::")
    nb._celda("code", f'''# En Colab: ejecute para ver la ilustración
from IPython.display import HTML, display
_url = "https://cdn.jsdelivr.net/gh/mromerot/data.science@main/aprendizaje/interactivos/{nombre}.mjs"
display(HTML(f"""<div id="w-{nombre}"></div><script type="module">
import w from "{{_url}}";
w.render({{{{model: {{{{get: k => undefined, set() {{{{}}}}, on() {{{{}}}}, save_changes() {{{{}}}}}}}}, el: document.getElementById("w-{nombre}")}}}});
</script>"""))''', tags=["remove-cell"])
