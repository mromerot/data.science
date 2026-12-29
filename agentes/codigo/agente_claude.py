"""Agente con la API de Claude.  pip install anthropic pandas"""
import sys

import anthropic

from herramientas import ESQUEMAS, INSTRUCCIONES, ejecutar

HERRAMIENTAS = [{"name": e["name"], "description": e["description"], "input_schema": e["parameters"], "strict": True}
                for e in ESQUEMAS]


def agente(pregunta, max_pasos=8):
    cliente = anthropic.Anthropic()                               # sesión de «ant auth login» o ANTHROPIC_API_KEY
    mensajes = [{"role": "user", "content": pregunta}]
    for _ in range(max_pasos):
        r = cliente.beta.messages.create(
            model="claude-opus-5-6", max_tokens=16000, system=INSTRUCCIONES, tools=HERRAMIENTAS, messages=mensajes,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default")
        if r.stop_reason == "end_turn":
            return "".join(b.text for b in r.content if b.type == "text")
        if r.stop_reason != "tool_use":
            return f"[respuesta incompleta: {r.stop_reason}]"
        mensajes.append({"role": "assistant", "content": r.content})      # todo el contenido, no solo el texto
        resultados = []
        for b in r.content:
            if b.type == "tool_use":
                texto, error = ejecutar(b.name, b.input)
                resultados.append({"type": "tool_result", "tool_use_id": b.id, "content": texto, "is_error": error})
        mensajes.append({"role": "user", "content": resultados})
    return "[se alcanzó el límite de pasos]"


if __name__ == "__main__":
    print(agente(" ".join(sys.argv[1:]) or "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"))
