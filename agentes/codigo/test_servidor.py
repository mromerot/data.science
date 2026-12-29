"""Una herramienta solo se publica si reproduce un resultado conocido.  pip install pytest;  python -m pytest -q"""
import asyncio

import pytest
from mcp import Client

import herramientas
from servidor_mcp import mcp


def llamar(**argumentos):
    async def _():
        async with Client(mcp) as cliente:
            return await cliente.call_tool("contar_reportes", argumentos)
    return asyncio.run(_())


@pytest.mark.parametrize("anio, reportes", [(2023, 1), (2024, 8)])     # contados a mano en la tabla original
def test_reproduce_la_referencia(anio, reportes):
    assert llamar(departamento="Putumayo", municipio="Mocoa", anio=anio).structured_content["reportes"] == reportes


def test_no_depende_de_tildes_ni_mayusculas():
    a = llamar(departamento="Boyacá", municipio="Chiquinquirá", anio=2024).structured_content["reportes"]
    b = llamar(departamento="BOYACA", municipio="chiquinquira", anio=2024).structured_content["reportes"]
    assert a == b


def test_un_municipio_inexistente_da_un_error_claro():
    r = llamar(departamento="Putumayo", municipio="Macondo", anio=2024)
    assert r.is_error and "Macondo" in r.content[0].text


def test_no_escribe_fuera_de_su_carpeta(tmp_path, monkeypatch):
    monkeypatch.setattr(herramientas, "CARPETA", tmp_path / "resumenes")
    herramientas.guardar_resumen("../../fuera", "prueba")
    assert [p.parent.name for p in tmp_path.rglob("*.md")] == ["resumenes"]


def test_sin_permiso_no_guarda(tmp_path, monkeypatch):
    monkeypatch.setattr(herramientas, "CARPETA", tmp_path / "resumenes")
    texto, error = herramientas.ejecutar("guardar_resumen", {"nombre": "x", "texto": "y"}, autorizar=lambda *_: False)
    assert error and not list(tmp_path.rglob("*.md"))
