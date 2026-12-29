"""Un «artículo-agente» en miniatura: publica un análisis del libro como servidor MCP.  pip install "mcp[cli]" pandas"""
from typing import Any

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

import herramientas

mcp = MCPServer("Emergencias de Colombia")


@mcp.tool()
def contar_reportes(departamento: str, municipio: str, anio: int) -> dict[str, Any]:
    """Cuenta los reportes de emergencias de la UNGRD en un municipio de Colombia durante un año (2019 a 2025).

    Código de origen: https://github.com/mromerot/data.science/blob/main/agentes/codigo/herramientas.py
    """
    try:
        return herramientas.contar_reportes(departamento, municipio, anio)
    except ValueError as e:
        raise ToolError(str(e))                   # así el modelo lee la explicación y puede corregirse


@mcp.resource("emergencias://metodologia")
def metodologia() -> str:
    """De dónde salen los datos y qué limitaciones tienen."""
    return ("Reportes de emergencias de la UNGRD, 2019 a 2025 (datos.gov.co). Cada fila es un reporte, no un evento "
            "verificado en campo. Los municipios que reportan poco parecen más seguros de lo que son.")


@mcp.prompt()
def comparar_anios(departamento: str, municipio: str, anio_1: int, anio_2: int) -> str:
    """Pasos para comparar dos años sin sacar conclusiones de más."""
    return (f"1. Lea el recurso emergencias://metodologia.\n"
            f"2. Use contar_reportes para {municipio} ({departamento}) en {anio_1} y en {anio_2}.\n"
            f"3. Presente las dos cifras en una tabla y la diferencia.\n"
            f"4. Aclare que son reportes y que la diferencia no prueba un cambio en la amenaza.")


if __name__ == "__main__":
    mcp.run()
