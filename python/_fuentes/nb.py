"""Utilidades para escribir los cuadernos de la sección Python.

Cada cuaderno se describe en un script `cNN_*.py` con las funciones md(), code(), ejercicio() y solucion().
Las soluciones son celdas de código con:
  - `cellView: form` → Colab muestra solo el título «Solución» y oculta el código hasta hacer clic;
  - etiqueta `hide-input` → MyST pliega el código en la web y muestra el resultado.
Después de generar, ejecute el cuaderno (python/_fuentes/construir.sh) para guardar las salidas.
"""
import json
from pathlib import Path

REPO = "mromerot/data.science"


class Cuaderno:
    def __init__(self, ruta: str, titulo: str):
        self.ruta = Path(ruta)
        self.celdas: list[dict] = []
        badge = (f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
                 f"(https://colab.research.google.com/github/{REPO}/blob/main/{self.ruta.as_posix()})")
        self.md(f"# {titulo}\n\n{badge}")

    def _celda(self, tipo: str, texto: str, **meta) -> None:
        c = {"cell_type": tipo, "id": f"c{len(self.celdas):02d}", "metadata": meta, "source": texto.strip("\n")}
        if tipo == "code":
            c.update(execution_count=None, outputs=[])
        self.celdas.append(c)

    def md(self, texto: str) -> None:
        self._celda("markdown", texto)

    def code(self, texto: str) -> None:
        self._celda("code", texto)

    def ejercicio(self, n: int, enunciado: str, inicio: str = "# Escriba su código aquí\n") -> None:
        self.md(f"### Ejercicio {n}\n\n{enunciado.strip()}")
        self._celda("code", inicio)

    def solucion(self, texto: str) -> None:
        self._celda("code", "# @title Solución (haga clic para ver el código)\n" + texto.strip("\n"),
                    cellView="form", tags=["hide-input"])

    def guardar(self, raiz: Path) -> None:
        nb = {"cells": self.celdas,
              "metadata": {"colab": {"provenance": [], "toc_visible": True},
                           "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                           "language_info": {"name": "python"}},
              "nbformat": 4, "nbformat_minor": 5}
        destino = raiz / self.ruta
        destino.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("escrito", destino, len(self.celdas), "celdas")
