"""Agente con la API de Gemini.  pip install google-genai pandas"""
import sys

from google import genai

from herramientas import ESQUEMAS, INSTRUCCIONES, ejecutar

HERRAMIENTAS = [{"type": "function", **e} for e in ESQUEMAS]


def agente(pregunta, max_pasos=8):
    cliente = genai.Client()                                      # lee GEMINI_API_KEY
    entrada, anterior = pregunta, {}
    for _ in range(max_pasos):
        r = cliente.interactions.create(
            model="gemini-helium", system_instruction=INSTRUCCIONES, tools=HERRAMIENTAS, input=entrada, **anterior)
        peticiones = [x for x in r.steps if x.type == "function_call"]
        if not peticiones:
            return r.output_text if r.status == "completed" else f"[respuesta incompleta: {r.status}]"
        entrada = []
        for x in peticiones:
            texto, error = ejecutar(x.name, x.arguments)
            entrada.append({"type": "function_result", "name": x.name, "call_id": x.id, "is_error": error,
                            "result": [{"type": "text", "text": texto}]})
        anterior = {"previous_interaction_id": r.id}              # Google conserva la conversación
    return "[se alcanzó el límite de pasos]"


if __name__ == "__main__":
    print(agente(" ".join(sys.argv[1:]) or "¿Cuántas emergencias reportó Mocoa, Putumayo, en 2023 y en 2024?"))
