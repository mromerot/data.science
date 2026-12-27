"""Revisa sin conexión el código de los cuadernos de GEE: nombres de funciones, argumentos y tipos.

Usa el catálogo de funciones que trae earthengine-api para sus pruebas. No calcula nada: comprueba que cada
receta se pueda construir y convertir en la petición que recibiría el servidor.
"""
import json
import sys
from pathlib import Path
from unittest import mock

import ee
import ee.apitestcase as prueba

AQUI = Path(__file__).resolve().parent
prueba.ApiTestCase().InitializeApi()
pedidos = []


def calcular(objeto):
    pedidos.append(objeto.serialize())
    return 1.0


ee.data.computeValue = calcular
geemap = mock.MagicMock()
geemap.Map.return_value.addLayer = lambda img, vis=None, nombre=None: pedidos.append(img.visualize(**(vis or {})).serialize())
sys.modules["geemap"] = geemap
for ruta in sorted(AQUI.parent.glob("*.ipynb")):
    celdas = json.loads(ruta.read_text())["cells"]
    esp = {}
    with mock.patch.object(ee, "Authenticate"), mock.patch.object(ee, "Initialize"), \
            mock.patch.object(ee.batch.Task, "start"), mock.patch.object(ee.batch.Task, "status", return_value={"state": "READY"}):
        for c in celdas:
            if c["cell_type"] == "code" and "remove-cell" not in c["metadata"].get("tags", []):
                exec(compile("".join(c["source"]), f"{ruta.name}:{c['id']}", "exec"), esp)
    print(ruta.name, "bien ·", len(pedidos), "peticiones construidas")
