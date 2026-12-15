from comun import Cuaderno, ayuda_colab, interactivo, guardar

nb = Cuaderno("fundamentos/03-programacion-orientada-objetos.ipynb", "Programación orientada a objetos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- definir clases con atributos y métodos, y crear objetos (instancias) a partir de ellas;
- usar métodos especiales (`__repr__`, `__eq__`, `__lt__`, `__len__`) para que sus objetos se comporten como los de Python;
- proteger los datos con propiedades que validan;
- reutilizar código con herencia, y aprovechar el polimorfismo;
- escribir clases cortas con `dataclasses` y decidir cuándo conviene una clase y cuándo una función o un diccionario.
:::

En el cuaderno anterior guardamos una emergencia en un diccionario: `{"municipio": "Montería", "personas": 1520}`. Funciona, pero nada impide escribir `"persnas"` por error ni guardar −5 personas, y las funciones que trabajan con esos datos quedan sueltas por el programa.

La **programación orientada a objetos** (POO) junta los datos y las funciones que los usan en una misma pieza: la **clase**. Una clase es un molde; cada **objeto** (o *instancia*) hecho con ese molde tiene sus propios datos, llamados **atributos**, y comparte las funciones de la clase, llamadas **métodos**. Usted ya usa objetos todo el tiempo: un `DataFrame` de pandas es un objeto, y `df.head()` es uno de sus métodos.

Pruebe la idea antes de escribir código. Cree objetos, selecciónelos y llame sus métodos; observe qué cambia en cada objeto y qué método de qué clase se usa:
""")

ayuda_colab(nb)
interactivo(nb, "objetos")

nb.md(r"""
## 1. La primera clase

- `class Emergencia:` define la clase (por convención, con mayúscula inicial).
- `__init__` es el método que se ejecuta al crear el objeto: recibe los datos y los guarda en atributos.
- `self` es el propio objeto. Dentro de la clase, `self.personas` es «las personas de *este* objeto».
""")

nb.code(r"""
class Emergencia:
    # Un evento reportado a la UNGRD.

    def __init__(self, municipio, evento, personas=0):
        self.municipio = municipio
        self.evento = evento
        self.personas = personas

    def agregar_afectados(self, n):
        self.personas += n

    def severidad(self):
        if self.personas >= 2000:
            return "alta"
        if self.personas >= 500:
            return "media"
        return "baja"


e1 = Emergencia("Montería", "INUNDACION", 1520)
e2 = Emergencia("Riohacha", "VENDAVAL", 85)

e2.agregar_afectados(100)              # solo cambia e2
print(e1.municipio, e1.personas, e1.severidad())
print(e2.municipio, e2.personas, e2.severidad())
print(type(e1), isinstance(e1, Emergencia))
""")

nb.md(r"""
## 2. Métodos especiales: objetos que se comportan como los de Python

Si imprime `e1` verá algo como `<__main__.Emergencia object at 0x7f…>`, poco útil. Python busca métodos con nombres especiales, rodeados de doble guion bajo (*dunder*), para saber cómo mostrar, comparar u ordenar un objeto:

| Método | Lo usa Python en… |
| --- | --- |
| `__repr__` | `print(obj)`, la consola y los errores |
| `__eq__` | `a == b` |
| `__lt__` | `a < b` y, por eso, `sorted()` |
| `__len__`, `__iter__` | `len(obj)` y `for x in obj` |
""")

nb.code(r"""
class Emergencia:
    def __init__(self, municipio, evento, personas=0):
        self.municipio = municipio
        self.evento = evento
        self.personas = personas

    def __repr__(self):
        return f"Emergencia({self.municipio!r}, {self.evento!r}, {self.personas})"

    def __eq__(self, otra):
        return (self.municipio, self.evento, self.personas) == (otra.municipio, otra.evento, otra.personas)

    def __lt__(self, otra):              # ordenar por personas afectadas
        return self.personas < otra.personas

    def severidad(self):
        return "alta" if self.personas >= 2000 else "media" if self.personas >= 500 else "baja"


eventos = [Emergencia("Montería", "INUNDACION", 1520), Emergencia("Riohacha", "VENDAVAL", 85),
           Emergencia("Quibdó", "INUNDACION", 2310)]
print(eventos[0])
print(sorted(eventos))
print(Emergencia("Pasto", "SISMO", 85) == Emergencia("Pasto", "SISMO", 85))
""")

nb.md(r"""
## 3. Encapsulación: datos que se validan solos

Nada impide hoy escribir `e.personas = -5`. Una **propiedad** (`@property`) hace que leer o asignar un atributo pase por un método, donde se puede validar. Por convención, un nombre que empieza con guion bajo (`_personas`) indica «interno: no lo toque desde fuera». Python no lo prohíbe; es un acuerdo entre programadores.
""")

nb.code(r"""
class Emergencia:
    def __init__(self, municipio, evento, personas=0):
        self.municipio = municipio
        self.evento = evento
        self.personas = personas          # pasa por el setter de abajo

    @property
    def personas(self):
        return self._personas

    @personas.setter
    def personas(self, valor):
        valor = int(valor)                # la API entrega texto: "32" → 32
        if valor < 0:
            raise ValueError(f"personas no puede ser negativo: {valor}")
        self._personas = valor

    def __repr__(self):
        return f"{type(self).__name__}({self.municipio!r}, {self.evento!r}, {self.personas})"

    def severidad(self):
        return "alta" if self.personas >= 2000 else "media" if self.personas >= 500 else "baja"


e = Emergencia("Becerril", "AVENIDA TORRENCIAL", "32")
print(e, type(e.personas))
try:
    e.personas = -5
except ValueError as err:
    print("Rechazado:", err)
""")

nb.md(r"""
## 4. Herencia y polimorfismo

Una inundación *es una* emergencia, con todo lo que eso implica, pero quizá con reglas propias. La **herencia** crea una clase hija que recibe todo de la clase madre y solo cambia lo necesario:

- `class Inundacion(Emergencia):` hereda de `Emergencia`.
- Si la hija define un método con el mismo nombre, lo **redefine** (*override*).
- `super()` llama a la versión de la clase madre, para extenderla en lugar de reescribirla.

El **polimorfismo** es la consecuencia: el mismo llamado, `e.severidad()`, hace lo que corresponde a la clase de cada objeto, y el código que lo usa no necesita preguntar de qué tipo es.

Los umbrales que siguen son **didácticos**, no criterios oficiales de la UNGRD.
""")

nb.code(r"""
class Inundacion(Emergencia):
    # Con inundaciones se activa la respuesta con menos personas afectadas.
    def severidad(self):
        return "alta" if self.personas >= 1000 else "media" if self.personas >= 200 else "baja"


class IncendioForestal(Emergencia):
    def __init__(self, municipio, evento, personas=0, hectareas=0.0):
        super().__init__(municipio, evento, personas)    # reutiliza el __init__ de Emergencia
        self.hectareas = float(hectareas)

    def severidad(self):
        # Un incendio puede ser grave sin personas afectadas: cuenta el área quemada.
        if self.hectareas >= 500:
            return "alta"
        return "media" if self.hectareas >= 50 else super().severidad()


eventos = [Emergencia("Pasto", "SISMO", 400), Inundacion("Montería", "INUNDACION", 1520),
           IncendioForestal("Neiva", "INCENDIO FORESTAL", 0, hectareas=820)]

for e in eventos:                                       # polimorfismo: el mismo llamado
    print(f"{type(e).__name__:17} {e.municipio:10} → {e.severidad()}")

print(Inundacion.__mro__)                               # orden en que Python busca los métodos
""")

nb.md(r"""
## 5. Composición: un objeto que contiene objetos

No todo es herencia. Un **registro** de emergencias no *es* una emergencia: *tiene* emergencias. Esa relación se llama **composición**. La clase `Registro` guarda una lista de emergencias y ofrece operaciones sobre el conjunto.

Además usa un **método de clase** (`@classmethod`), un constructor alternativo: `Registro.desde_api(filas)` crea el registro a partir de las filas JSON de datos.gov.co y elige, para cada fila, la clase adecuada.
""")

nb.code(r"""
from collections import Counter


class Registro:
    CLASES = {"INUNDACION": Inundacion, "INCENDIO FORESTAL": IncendioForestal}

    def __init__(self, emergencias=None):
        self._emergencias = list(emergencias or [])

    @classmethod
    def desde_api(cls, filas):
        emergencias = []
        for f in filas:
            clase = cls.CLASES.get(f["evento"], Emergencia)
            datos = dict(municipio=f["municipio"].title(), evento=f["evento"], personas=f.get("personas", 0))
            if clase is IncendioForestal:
                datos["hectareas"] = f.get("hectareas", 0)
            emergencias.append(clase(**datos))
        return cls(emergencias)

    def __len__(self):
        return len(self._emergencias)

    def __iter__(self):
        return iter(self._emergencias)

    def filtrar(self, condicion):
        return Registro(e for e in self if condicion(e))

    def por_severidad(self):
        return Counter(e.severidad() for e in self)

    def mayores(self, n=3):
        return sorted(self, key=lambda e: e.personas, reverse=True)[:n]
""")

nb.code(r"""
import requests

url = "https://www.datos.gov.co/resource/2343-nuqp.json"
filas = requests.get(url, params={"$limit": 10000, "$select": "municipio,evento,personas,hectareas"}, timeout=120).json()

registro = Registro.desde_api(filas)
print(len(registro), "emergencias en 2025")
print(Counter(type(e).__name__ for e in registro))
print("Severidad:", registro.por_severidad())
""")

nb.code(r"""
inundaciones = registro.filtrar(lambda e: isinstance(e, Inundacion))
print(len(inundaciones), "inundaciones; las de más personas afectadas:")
for e in inundaciones.mayores(3):
    print(" ", e, "→", e.severidad())

incendios_grandes = registro.filtrar(lambda e: isinstance(e, IncendioForestal) and e.hectareas >= 500)
print(len(incendios_grandes), "incendios forestales de 500 ha o más")
""")

nb.md(r"""
## 6. `dataclasses`: clases cortas para guardar datos

Escribir `__init__`, `__repr__` y `__eq__` para cada clase de datos es repetitivo. El decorador `@dataclass` los genera a partir de las anotaciones de tipo. Con `order=True` también genera las comparaciones (compara los campos en orden), y con `frozen=True` el objeto no se puede modificar después de creado, como una tupla.
""")

nb.code(r"""
from dataclasses import dataclass, field
import math


@dataclass(frozen=True, order=True)
class Municipio:
    divipola: str
    nombre: str
    departamento: str = field(compare=False)
    lon: float = field(compare=False, repr=False)
    lat: float = field(compare=False, repr=False)

    def distancia_km(self, otro: "Municipio") -> float:
        # Distancia sobre la esfera (fórmula del haversine), radio terrestre medio de 6 371 km
        f1, f2 = math.radians(self.lat), math.radians(otro.lat)
        df, dl = f2 - f1, math.radians(otro.lon - self.lon)
        a = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
        return 2 * 6371 * math.asin(math.sqrt(a))


divipola = requests.get("https://www.datos.gov.co/resource/gdxc-w37w.json", params={"$limit": 2000}, timeout=60).json()
num = lambda t: float(t.replace(",", "."))
municipios = {m["cod_mpio"]: Municipio(m["cod_mpio"], m["nom_mpio"], m["dpto"], num(m["longitud"]), num(m["latitud"]))
              for m in divipola}

monteria, quibdo = municipios["23001"], municipios["27001"]
print(monteria)
print(f"Montería – Quibdó: {monteria.distancia_km(quibdo):.0f} km en línea recta")
try:
    monteria.nombre = "Otra"
except Exception as err:
    print("No se puede modificar:", type(err).__name__)
""")

nb.md(r"""
## 7. ¿Clase, función o diccionario?

La POO es una herramienta, no una obligación. Una guía práctica:

| Situación | Use |
| --- | --- |
| Una transformación de datos de entrada a salida | una **función** |
| Datos de paso, sin reglas, que se van a convertir en tabla | un **diccionario** o un `DataFrame` |
| Un registro con campos fijos | una **dataclass** |
| Datos con reglas que deben cumplirse siempre (validación) | una **clase con propiedades** |
| Varias variantes de lo mismo con comportamiento distinto | **herencia** y polimorfismo |
| Un objeto que administra una colección o un recurso (archivo, conexión) | una **clase** con composición |

Para analizar 6 506 registros, pandas suele ser mejor que una lista de objetos: opera por columnas y es mucho más rápido. Las clases brillan al construir herramientas que otros reutilizan; de hecho, pandas, geopandas y requests están hechos de clases.

## 8. Ejercicios
""")

nb.ejercicio(1, r"""
Agregue a `Registro` un método `por_municipio(self, municipio)` que devuelva un nuevo `Registro` con las emergencias de ese municipio, sin importar mayúsculas ni tildes al comparar. Pruébelo con `"quibdo"`. Pista: reutilice `filtrar` y normalice los textos con `unicodedata`.
""")
nb.solucion(r"""
import unicodedata

def normalizar(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().upper().strip()

def por_municipio(self, municipio):
    buscado = normalizar(municipio)
    return self.filtrar(lambda e: normalizar(e.municipio) == buscado)

Registro.por_municipio = por_municipio    # se agrega el método a la clase ya definida
quibdo = registro.por_municipio("quibdo")
print(len(quibdo), "emergencias en Quibdó:", Counter(e.evento for e in quibdo).most_common(3))
""")

nb.ejercicio(2, r"""
Cree la clase `Sismo(Emergencia)` con un atributo extra `magnitud` y una `severidad()` que devuelva `"alta"` si la magnitud es 6 o más, sin importar las personas, y en otro caso use la regla de `Emergencia`. Cree un sismo en Pasto de magnitud 6,2 con 0 personas y compruebe su severidad.
""")
nb.solucion(r"""
class Sismo(Emergencia):
    def __init__(self, municipio, evento="SISMO", personas=0, magnitud=0.0):
        super().__init__(municipio, evento, personas)
        self.magnitud = float(magnitud)

    def severidad(self):
        return "alta" if self.magnitud >= 6 else super().severidad()

s = Sismo("Pasto", personas=0, magnitud=6.2)
print(s, s.magnitud, s.severidad())
print(Sismo("Pasto", personas=600, magnitud=4.1).severidad())
""")

nb.ejercicio(3, r"""
Con el diccionario `municipios` de dataclasses, encuentre las **cinco cabeceras municipales más cercanas a Montería**, sin contarla a ella misma. Use `distancia_km` y `sorted` con `key`.
""")
nb.solucion(r"""
cercanos = sorted((m for m in municipios.values() if m != monteria), key=monteria.distancia_km)[:5]
for m in cercanos:
    print(f"{m.nombre:20} {m.departamento:10} {monteria.distancia_km(m):6.1f} km")
""")

nb.md(r"""
## Resumen

| Concepto | En Python |
| --- | --- |
| clase y objeto | `class Emergencia:` · `e = Emergencia(...)` |
| atributos y métodos | `self.personas` · `def severidad(self):` |
| representación y comparación | `__repr__`, `__eq__`, `__lt__` |
| colección propia | `__len__`, `__iter__` |
| validación | `@property` y `@x.setter` |
| herencia | `class Inundacion(Emergencia):` · `super()` |
| polimorfismo | el mismo método, comportamiento según la clase |
| constructor alternativo | `@classmethod` |
| clases de datos | `@dataclass(frozen=True, order=True)` |

En el siguiente cuaderno, **SQL**, los datos dejan la memoria del programa y pasan a una base de datos, donde se consultan con un lenguaje estándar.

## Fuentes

- Python Software Foundation. (2026). *Classes*. The Python Tutorial. <https://docs.python.org/3/tutorial/classes.html>
- Python Software Foundation. (2026). *dataclasses — Data Classes*. <https://docs.python.org/3/library/dataclasses.html>
- Ramalho, L. (2022). *Fluent Python* (2.ª ed.). O'Reilly.
- DANE. *DIVIPOLA: códigos de municipios*. datos.gov.co, conjunto `gdxc-w37w`. <https://www.datos.gov.co/d/gdxc-w37w>
- UNGRD. *Emergencias UNGRD*. datos.gov.co, conjunto `2343-nuqp`. <https://www.datos.gov.co/d/2343-nuqp>
""")

if __name__ == "__main__":
    guardar(nb)
