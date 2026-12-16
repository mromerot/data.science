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
