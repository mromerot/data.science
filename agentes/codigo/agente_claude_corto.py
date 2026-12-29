"""El mismo agente con el «tool runner» del paquete anthropic (en beta): la biblioteca lleva el ciclo."""
import json

import anthropic
from anthropic import beta_tool

import herramientas


@beta_tool
def contar_reportes(departamento: str, municipio: str, anio: int) -> str:
    """Cuenta los reportes de emergencias de la UNGRD en un municipio de Colombia durante un año (2019 a 2025)."""
    return json.dumps(herramientas.contar_reportes(departamento, municipio, anio), ensure_ascii=False)


ciclo = anthropic.Anthropic().beta.messages.tool_runner(
    model="claude-opus-5-6", max_tokens=16000, max_iterations=8, system=herramientas.INSTRUCCIONES,
    tools=[contar_reportes], betas=["server-side-fallback-2026-07-01"], fallbacks="default",
    messages=[{"role": "user", "content": "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2024?"}])
final = ciclo.until_done()
print(final.stop_reason, "".join(b.text for b in final.content if b.type == "text"))
