from nb import Cuaderno

nb = Cuaderno("python/01-fundamentos.ipynb", "Fundamentos de Python")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- ejecutar código en Colab sabiendo en qué orden se ejecutan las celdas;
- usar Python como calculadora y conocer los tipos básicos de datos;
- manipular cadenas de texto y darles formato con *f-strings*;
- elegir entre listas, tuplas, diccionarios y conjuntos según el problema;
- consultar la ayuda y escribir código con el estilo de PEP 8.
:::

Este cuaderno equivale al capítulo [Fundamentos de R](https://mromerot.github.io/curso-de-r/00-fundamentos.html) del Curso de R. Si ya programa en Python, revise las cajas de **Error frecuente** y resuelva los ejercicios: le tomará veinte minutos.
""")

nb.md(r"""
## 1. Cómo funciona un cuaderno

Un cuaderno combina **celdas de texto** (Markdown) y **celdas de código**. Para ejecutar una celda, selecciónela y pulse {kbd}`Shift+Enter`. El número entre corchetes a la izquierda (`[3]`) indica **en qué orden** se ejecutó.

Las variables viven en la memoria del **kernel**, no en la página. Si ejecuta las celdas en desorden, el resultado puede no coincidir con lo que lee. Antes de entregar o publicar un cuaderno, use **Entorno de ejecución → Reiniciar sesión y ejecutar todo**.

Más detalles sobre Colab en la sección [Google Colab](../google-colab/01-Introduccion-Colab.ipynb).
""")

nb.md(r"""
## 2. Python como calculadora

| Operador | Significado | Ejemplo | Resultado |
| --- | --- | --- | --- |
| `+` `-` `*` `/` | Suma, resta, multiplicación, división | `7 / 2` | `3.5` |
| `//` | División entera | `7 // 2` | `3` |
| `%` | Residuo (módulo) | `7 % 2` | `1` |
| `**` | Potencia | `2 ** 10` | `1024` |

La precedencia es la de las matemáticas: primero potencias, luego multiplicaciones y divisiones, luego sumas y restas. Use paréntesis para dejarla explícita.
""")

nb.code(r"""
# Lluvia: 1 mm de precipitación equivale a 1 litro por metro cuadrado.
# ¿Cuántos metros cúbicos caen sobre una cuenca de 25 km² con 40 mm de lluvia?
area_km2 = 25
lluvia_mm = 40
volumen_m3 = area_km2 * 1_000_000 * (lluvia_mm / 1000)   # km² → m², mm → m
volumen_m3
""")

nb.code(r"""
import math

# Funciones matemáticas del módulo estándar math
print(math.sqrt(2), math.pi, math.log10(1000), math.exp(1))
""")

nb.md(r"""
:::{tip} Consejo
El guion bajo en `1_000_000` es solo para leer mejor los números grandes: Python lo ignora.
:::

## 3. Variables y tipos de datos

Una variable es un **nombre** que apunta a un valor. Python deduce el tipo del valor; no hay que declararlo.

| Tipo | Ejemplo | Para qué |
| --- | --- | --- |
| `int` | `1250` | Conteos, códigos |
| `float` | `29.44` | Mediciones |
| `str` | `"Montería"` | Texto |
| `bool` | `True`, `False` | Condiciones |
| `NoneType` | `None` | «Sin valor» |
""")

nb.code(r"""
municipio = "Montería"
codigo_divipola = 23001
temperatura_media = 28.4
es_capital = True
dato_faltante = None

for valor in [municipio, codigo_divipola, temperatura_media, es_capital, dato_faltante]:
    print(repr(valor), "→", type(valor).__name__)
""")

nb.code(r"""
# Conversión entre tipos
print(int("23001") + 1)        # texto → entero
print(float("28.4") * 2)       # texto → decimal
print(str(23001).zfill(8))     # entero → texto, con ceros a la izquierda
print(int(28.9))               # trunca, no redondea
print(round(28.96, 1))         # redondea
""")

nb.md(r"""
:::{warning} Error frecuente: comparar decimales con `==`
Los decimales se guardan en binario y algunos no son exactos. `0.1 + 0.2 == 0.3` da `False`. Para comparar mediciones use `math.isclose()` o una tolerancia.
:::
""")

nb.code(r"""
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(math.isclose(0.1 + 0.2, 0.3))
""")

nb.md(r"""
## 4. Cadenas de texto

Las cadenas (`str`) son secuencias de caracteres. Se pueden **indexar** (desde 0) y **cortar** con `[inicio:fin]`, donde `fin` no se incluye. Sus métodos devuelven una cadena nueva, porque las cadenas no se modifican en el sitio.
""")

nb.code(r"""
nombre = "  san andrés de tumaco  "
limpio = nombre.strip().title()
print(limpio)
print(limpio[0], limpio[-1], limpio[:3])
print(limpio.upper(), limpio.replace("De", "de"))
print("Tumaco" in limpio, len(limpio))
print("ANTIOQUIA;CALDAS;RISARALDA".split(";"))
""")

nb.md(r"""
### Formato con *f-strings*

Una *f-string* empieza con `f` e inserta expresiones entre llaves. Después de `:` va el formato: `,` separa los miles, `.1f` deja un decimal y `%` convierte en porcentaje.
""")

nb.code(r"""
personas = 1000112
familias = 285992
print(f"En 2025 hubo {personas:,} personas afectadas en {familias:,} familias.")
print(f"Personas por familia: {personas / familias:.2f}")
print(f"Proporción de incendios forestales: {2979 / 6506:.1%}")
""")

nb.md(r"""
Los números corresponden a las emergencias de 2025 registradas por la UNGRD ([datos.gov.co](https://www.datos.gov.co/d/2343-nuqp)), que usaremos en el bloque de pandas.

:::{note} Separadores
Python usa el formato numérico de Estados Unidos: coma para los miles y punto para los decimales. Para el formato colombiano (`1.000.112`) se usa `f"{personas:,}".replace(",", ".")` o el módulo `locale`.
:::

## 5. Colecciones

| Colección | Sintaxis | ¿Se modifica? | ¿Orden? | ¿Duplicados? | Uso típico |
| --- | --- | --- | --- | --- | --- |
| **Lista** | `[1, 2, 3]` | Sí | Sí | Sí | Serie de valores |
| **Tupla** | `(4.71, -74.07)` | No | Sí | Sí | Registro fijo, como coordenadas |
| **Diccionario** | `{"codigo": 23001}` | Sí | Sí (orden de inserción) | Claves únicas | Atributos con nombre |
| **Conjunto** | `{"INUNDACION", "SEQUIA"}` | Sí | No | No | Valores únicos, pertenencia |

### Listas
""")

nb.code(r"""
# Precipitación mensual en mm (valores ilustrativos de una estación)
lluvia = [45, 60, 110, 210, 260, 150, 90, 95, 160, 240, 200, 80]

print(len(lluvia), sum(lluvia), max(lluvia), min(lluvia))
print(lluvia[0], lluvia[-1])      # enero y diciembre
print(lluvia[3:6])                # abril a junio (el 6 no se incluye)
print(sorted(lluvia, reverse=True)[:3])

lluvia.append(55)                 # agrega al final (ahora hay 13: lo deshacemos)
lluvia.pop()
print(len(lluvia))
""")

nb.md("### Tuplas y desempaquetado")

nb.code(r"""
bogota = (4.711, -74.072)          # (latitud, longitud)
lat, lon = bogota                  # desempaquetado
print(f"Latitud {lat}, longitud {lon}")
""")

nb.md("### Diccionarios")

nb.code(r"""
estacion = {
    "nombre": "Aeropuerto Los Garzones",
    "municipio": "Montería",
    "altitud_m": 20,
    "variables": ["precipitación", "temperatura"],
}
print(estacion["municipio"])
print(estacion.get("operador", "sin dato"))   # .get evita el error si la clave no existe
estacion["activa"] = True
for clave, valor in estacion.items():
    print(f"{clave:>10}: {valor}")
""")

nb.md("### Conjuntos")

nb.code(r"""
eventos_cordoba = {"INUNDACION", "VENDAVAL", "INCENDIO FORESTAL", "EROSION"}
eventos_choco = {"INUNDACION", "MOVIMIENTO EN MASA", "VENDAVAL"}
print(eventos_cordoba & eventos_choco)   # intersección: en ambos
print(eventos_cordoba - eventos_choco)   # solo en Córdoba
print(eventos_cordoba | eventos_choco)   # unión
""")

nb.md(r"""
:::{warning} Error frecuente: copiar una lista con `=`
`b = a` no copia la lista: crea **otro nombre para la misma lista**. Si modifica `b`, también cambia `a`. Para copiar use `a.copy()` o `list(a)`.
:::
""")

nb.code(r"""
a = [1, 2, 3]
b = a
b.append(4)
print(a)          # ¡a también cambió!
c = a.copy()
c.append(5)
print(a, c)
""")

nb.md(r"""
## 6. Comparaciones y lógica

Las comparaciones (`==`, `!=`, `<`, `<=`, `>`, `>=`) devuelven `True` o `False`. Se combinan con `and`, `or` y `not`, y la pertenencia se pregunta con `in`.
""")

nb.code(r"""
anomalia = 2.73     # anomalía de temperatura del Pacífico (ONI), sep.–nov. 2026
print(anomalia >= 0.5)                      # ¿condición de El Niño?
print(anomalia >= 0.5 and anomalia < 1.5)   # ¿moderado o débil?
print(-0.5 < anomalia < 0.5)                # comparación encadenada: ¿neutral?
print("INUNDACION" in eventos_choco)
""")

nb.md(r"""
## 7. Ayuda y estilo

- `help(objeto)` muestra la documentación. En Jupyter y Colab también sirve `objeto?`.
- `dir(objeto)` lista sus métodos.
- [PEP 8](https://peps.python.org/pep-0008/) es la guía de estilo de Python:
  - nombres en `snake_case`;
  - cuatro espacios de sangría;
  - espacios alrededor de `=` en las asignaciones;
  - líneas de no más de 79 a 99 caracteres.

La instalación de paquetes, los comentarios y la guía de estilo completa están en [02.1 Paquetes, ayuda y estilo](02-1-paquetes-ayuda-estilo.ipynb).
""")

nb.code(r"""
help(round)
""")

nb.code(r"""
# Métodos de las cadenas que no empiezan por guion bajo
[m for m in dir(str) if not m.startswith("_")][:15]
""")

nb.md("## Ejercicios")

nb.ejercicio(1, r"""
Con la lista `lluvia` de la sección 5, calcule el total anual, el promedio mensual con un decimal, el mes más lluvioso (su número, de 1 a 12) y cuántos meses superan los 150 mm.

*Pista:* `lluvia.index(valor)` da la posición de un valor.
""")
nb.solucion(r"""
total = sum(lluvia)
promedio = total / len(lluvia)
mes_max = lluvia.index(max(lluvia)) + 1        # +1 porque las posiciones empiezan en 0
meses_altos = len([x for x in lluvia if x > 150])
print(f"Total: {total} mm | promedio: {promedio:.1f} mm | mes más lluvioso: {mes_max} | meses > 150 mm: {meses_altos}")
""")

nb.ejercicio(2, r"""
Normalice estos nombres de municipios: quite los espacios sobrantes, ponga mayúscula inicial en cada palabra y deje en minúscula las palabras `de`, `del` y `la`. Resultado esperado: `San José del Guaviare`.

```python
crudo = "  SAN JOSÉ DEL GUAVIARE "
```
""", inicio='crudo = "  SAN JOSÉ DEL GUAVIARE "\n# Escriba su código aquí\n')
nb.solucion(r"""
crudo = "  SAN JOSÉ DEL GUAVIARE "
palabras = crudo.strip().title().split()
minusculas = {"De", "Del", "La"}
normalizado = " ".join(p.lower() if p in minusculas else p for p in palabras)
print(normalizado)
""")

nb.ejercicio(3, r"""
Cree un diccionario `emergencia` con las claves `evento`, `municipio`, `familias` y `fecha` (texto `"2025-11-03"`). Luego imprima con una f-string la frase:

`El 2025-11-03 un evento de INUNDACION afectó a 120 familias en Lorica.`
""")
nb.solucion(r"""
emergencia = {"evento": "INUNDACION", "municipio": "Lorica", "familias": 120, "fecha": "2025-11-03"}
print(f"El {emergencia['fecha']} un evento de {emergencia['evento']} afectó a "
      f"{emergencia['familias']:,} familias en {emergencia['municipio']}.")
""")

nb.ejercicio(4, r"""
Usando los conjuntos `eventos_cordoba` y `eventos_choco`, responda: ¿cuántos tipos de evento distintos hay en total? ¿Cuáles ocurren en Chocó pero no en Córdoba? ¿Los dos departamentos comparten algún evento que empiece por `"V"`?
""")
nb.solucion(r"""
todos = eventos_cordoba | eventos_choco
print("Tipos distintos:", len(todos))
print("Solo en Chocó:", eventos_choco - eventos_cordoba)
print("Comparten con V:", {e for e in eventos_cordoba & eventos_choco if e.startswith("V")})
""")

nb.md(r"""
## Resumen

| Concepto | Recuerde |
| --- | --- |
| Orden de ejecución | Lo que cuenta es el orden en que se ejecutaron las celdas, no su posición. Reinicie y ejecute todo antes de publicar. |
| Tipos | `int`, `float`, `str`, `bool`, `None`. Para comparar decimales, `math.isclose()`. |
| Cadenas | Indexación desde 0, cortes `[inicio:fin]`, métodos, *f-strings* con formato. |
| Colecciones | Lista para series, tupla para registros fijos, diccionario para atributos con nombre, conjunto para valores únicos. |
| Copias | `b = a` no copia: use `.copy()`. |

**Siguiente:** [02 Programación](02-programacion.ipynb).

## Para profundizar

- Python Software Foundation. *El tutorial de Python* (en español). <https://docs.python.org/es/3/tutorial/>
- van Rossum, G., Warsaw, B. y Coghlan, N. *PEP 8: Style Guide for Python Code*. <https://peps.python.org/pep-0008/>
- Project Pythia. *Quickstart: Zero to Python*. <https://foundations.projectpythia.org/>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
