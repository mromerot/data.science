"""El mismo agente con el Agents SDK de OpenAI.  pip install openai-agents pandas"""
from agents import Agent, Runner
from agents.decorators import tool

import herramientas


@tool
def contar_reportes(departamento: str, municipio: str, anio: int) -> dict:
    """Cuenta los reportes de emergencias de la UNGRD en un municipio de Colombia durante un año (2019 a 2025)."""
    return herramientas.contar_reportes(departamento, municipio, anio)


@tool(needs_approval=True)                    # la ejecución se detiene hasta que una persona decida
def guardar_resumen(nombre: str, texto: str) -> dict:
    """Guarda un resumen en un archivo Markdown."""
    return herramientas.guardar_resumen(nombre, texto)


agente = Agent(name="Emergencias", model="gpt-6.2-sol", instructions=herramientas.INSTRUCCIONES,
               tools=[contar_reportes, guardar_resumen])

r = Runner.run_sync(agente, "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2024? Guarde un resumen.", max_turns=8)
while r.interruptions:
    estado = r.to_state()
    for p in r.interruptions:
        if input(f"¿Autoriza {p.name} con {p.arguments}? (s/n) ").strip().lower() == "s":
            estado.approve(p)
        else:
            estado.reject(p)
    r = Runner.run_sync(agente, estado, max_turns=8)
print(r.final_output)
