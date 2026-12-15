"""Piezas comunes de los generadores de la sección «Fundamentos de programación y datos»."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "python" / "_fuentes"))
from nb import Cuaderno  # noqa: E402,F401

AYUDA_COLAB = r'''
# Solo para Colab: muestra las ilustraciones interactivas del libro dentro del cuaderno.
from IPython.display import HTML, display
import json, uuid

def interactivo(nombre, **datos):
    base = "https://cdn.jsdelivr.net/gh/mromerot/data.science@main/fundamentos/interactivos/"
    uid = "w" + uuid.uuid4().hex[:8]
    display(HTML(f"""<div id="{uid}"></div><script type="module">
    import w from "{base}{nombre}.mjs";
    const d = {json.dumps(datos)};
    w.render({{model: {{get: k => d[k], set() {{}}, on() {{}}, save_changes() {{}}}}, el: document.getElementById("{uid}")}});
    </script>"""))
'''


def ayuda_colab(nb) -> None:
    """Celda (oculta en la web) que define interactivo() para ver las ilustraciones en Colab."""
    nb._celda("code", AYUDA_COLAB, tags=["remove-cell"])


def interactivo(nb, nombre: str, cuerpo: str = "", args_colab: str = "") -> None:
    """Ilustración: {anywidget} en la web y una celda equivalente para Colab (oculta en la web)."""
    nb.md(f":::{{anywidget}} interactivos/{nombre}.mjs\n{cuerpo.strip()}\n:::")
    nb._celda("code", f'interactivo("{nombre}"{args_colab})  # En Colab: ejecute para ver la ilustración', tags=["remove-cell"])


def bash(nb, texto: str) -> None:
    """Celda %%bash (Colab corre en Linux)."""
    nb.code("%%bash\n" + texto.strip("\n"))


def guardar(nb) -> None:
    nb.guardar(RAIZ)


CARGAR_UNGRD = r'''
# Descarga el módulo de datos del libro (en Colab no está en la carpeta de trabajo)
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")
import ungrd
'''
