"""El mismo agente con el Agent Development Kit (ADK) de Google.  pip install google-adk pandas
Desde la carpeta que contiene agente_adk:  adk run agente_adk   (terminal)  o  adk web   (navegador)"""
import sys
from pathlib import Path

from google.adk.agents.llm_agent import Agent

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import herramientas  # noqa: E402


def contar_reportes(departamento: str, municipio: str, anio: int) -> dict:
    """Cuenta los reportes de emergencias de la UNGRD en un municipio de Colombia durante un año (2019 a 2025)."""
    try:
        return herramientas.contar_reportes(departamento, municipio, anio)
    except ValueError as e:
        return {"error": str(e)}


root_agent = Agent(name="emergencias", model="gemini-flash-latest", instruction=herramientas.INSTRUCCIONES,
                   description="Responde preguntas sobre emergencias reportadas en Colombia.", tools=[contar_reportes])
