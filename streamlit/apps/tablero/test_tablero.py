"""Pruebas del tablero. Se ejecutan con: pytest"""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import datos

APP = str(Path(__file__).parent / "app.py")


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_resumen_compara_con_el_anio_anterior():
    e = pd.DataFrame({"anio": [2023, 2024, 2024], "evento": "Sismo", "personas": [10, 5, 7], "muertos": [0, 1, 0]})
    assert datos.resumen(e, 2024) == {"reportes": (2, 1), "personas": (12, 2), "muertes": (1, 1)}


def test_abre_sin_errores(app):
    assert not app.exception
    assert app.title[0].value == "Todo el país, 2025"


def test_los_filtros_cambian_las_cifras(app):
    pais = app.metric[0].value
    app.selectbox(key="departamento").select("Chocó").run()
    assert not app.exception
    assert app.title[0].value == "Chocó, 2025"
    assert app.metric[0].value != pais


@pytest.mark.parametrize("pagina", ["paginas/municipios.py", "paginas/metodologia.py"])
def test_las_otras_paginas_abren(app, pagina):
    app.switch_page(pagina).run()
    assert not app.exception


def test_todas_las_combinaciones_abren(app):
    for departamento in app.selectbox(key="departamento").options:
        for anio in (2019, 2025):
            app.selectbox(key="departamento").select(departamento)
            app.selectbox(key="anio").select(anio).run()
            assert not app.exception, (departamento, anio)
