"""Agente con la API de OpenAI, la empresa de ChatGPT.  pip install openai pandas"""
import json
import sys

from openai import OpenAI

from herramientas import ESQUEMAS, INSTRUCCIONES, ejecutar

HERRAMIENTAS = [{"type": "function", "strict": True, **e} for e in ESQUEMAS]


def agente(pregunta, max_pasos=8):
    cliente = OpenAI()                                            # lee OPENAI_API_KEY
    entrada = [{"role": "user", "content": pregunta}]
    for _ in range(max_pasos):
        r = cliente.responses.create(
            model="gpt-6.2-sol", instructions=INSTRUCCIONES, tools=HERRAMIENTAS, input=entrada)
        if r.status != "completed":
            return f"[respuesta incompleta: {r.status}]"
        peticiones = [x for x in r.output if x.type == "function_call"]
        if not peticiones:
            return r.output_text
        entrada += r.output                                       # todo el contenido, no solo el texto
        for x in peticiones:
            texto, _error = ejecutar(x.name, json.loads(x.arguments))
            entrada.append({"type": "function_call_output", "call_id": x.call_id, "output": texto})
    return "[se alcanzó el límite de pasos]"


if __name__ == "__main__":
    print(agente(" ".join(sys.argv[1:]) or "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"))
