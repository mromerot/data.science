from nb import Cuaderno

nb = Cuaderno("python/07-1-inferencia.ipynb", "Del dato a la población: límite central e intervalos de confianza")

AYUDA = r'''
# Solo para Colab: muestra las ilustraciones interactivas del libro dentro del cuaderno.
from IPython.display import HTML, display
import uuid

def interactivo(nombre):
    base = "https://cdn.jsdelivr.net/gh/mromerot/data.science@main/python/interactivos/"
    uid = "w" + uuid.uuid4().hex[:8]
    display(HTML(f"""<div id="{uid}"></div><script type="module">
    import w from "{base}{nombre}.mjs";
    w.render({{model: {{get: k => undefined, set() {{}}, on() {{}}, save_changes() {{}}}}, el: document.getElementById("{uid}")}});
    </script>"""))
'''


def interactivo(nombre):
    nb.md(f":::{{anywidget}} interactivos/{nombre}.mjs\n:::")
    nb._celda("code", f'interactivo("{nombre}")  # En Colab: ejecute para ver la ilustración', tags=["remove-cell"])


nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- distinguir población, muestra, parámetro y estimación;
- explicar qué dice el teorema del límite central y cuándo su aproximación todavía no sirve;
- calcular el error estándar y un intervalo de confianza para una media y para una proporción;
- interpretar un intervalo sin caer en los errores más comunes;
- comprobar con una simulación si un intervalo del 95 % acierta de verdad el 95 % de las veces;
- decidir cuántos datos necesita y reconocer cuándo sus datos no son independientes.
:::

El [cuaderno 07](07-estadistica-modelos.ipynb) usa valores *p* e intervalos. Este explica de dónde salen. La pregunta: **si solo pudiera revisar unos pocos reportes de emergencia, ¿qué tan cerca estaría de la verdad?**

Para responderla hacemos una trampa útil. Tomamos todos los reportes de la UNGRD con familias afectadas entre 2019 y 2025 como si fueran la **población** completa. Así conocemos la respuesta y podemos ver cuánto se equivoca una muestra.
""")
nb._celda("code", AYUDA, tags=["remove-cell"])

nb.code(r"""
from pathlib import Path
import urllib.request

if not Path("ungrd.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/mromerot/data.science/main/python/utiles/ungrd.py", "ungrd.py")

import ungrd
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left"})
AZUL, NARANJA, GRIS = "#1a6fa3", "#c8811a", "#6b7785"

e = ungrd.cargar_emergencias()
e = e[e["fecha"].dt.year <= 2025]
poblacion = e.loc[e["familias"] > 0, "familias"].to_numpy(float)

mu, sigma = poblacion.mean(), poblacion.std()
print(f"{len(poblacion):,} reportes con familias afectadas")
print(f"media {mu:.1f} · mediana {np.median(poblacion):.0f} · desviación estándar {sigma:.1f} · máximo {poblacion.max():,.0f}")
print(f"reportes por debajo de la media: {np.mean(poblacion < mu):.0%}")
""")

nb.md(r"""
Es una población muy **sesgada**: la mitad de los reportes afecta a 5 familias o menos, pero unos pocos llegan a miles y arrastran la media hasta 115. El 87 % de los reportes está por debajo de «el promedio». Es el tipo de dato que se encuentra en gestión del riesgo, y es difícil para la estadística clásica. Por eso sirve de prueba.

## 1. Cuatro palabras

| Término | Qué es | Aquí |
| --- | --- | --- |
| **Población** | Todo lo que interesa conocer | Los 11 891 reportes |
| **Muestra** | La parte que se observa | *n* reportes elegidos al azar |
| **Parámetro** | Un número de la población, casi siempre desconocido | μ = 114,7 familias |
| **Estimación** | El mismo número calculado con la muestra | x̄, que cambia de una muestra a otra |

Dos muestras de 30 reportes dan promedios distintos:
""")
nb.code(r"""
rng = np.random.default_rng(7)
for i in range(6):
    m = rng.choice(poblacion, 30)
    print(f"muestra {i + 1}: promedio {m.mean():6.1f}   mediana {np.median(m):4.0f}")
""")
nb.md(r"""
Ninguna está «mal calculada». La diferencia es el **error de muestreo**, y la inferencia estadística consiste en medirlo.

## 2. El teorema del límite central

Repita el sorteo miles de veces y guarde cada promedio. El teorema dice que, si las observaciones son independientes y la población tiene varianza finita, al crecer *n* esos promedios:

1. se centran en la media verdadera, $\mu$;
2. se dispersan con una desviación de $\sigma/\sqrt{n}$, el **error estándar**;
3. forman una **curva normal**, sin importar la forma de la población.

$$\bar{X} \;\approx\; N\!\left(\mu,\; \frac{\sigma}{\sqrt{n}}\right)$$

Los dos primeros puntos se cumplen con cualquier *n*. El tercero es una aproximación, y la pregunta práctica es cuántos datos necesita. Pruébelo: empiece con el dado, que se vuelve campana casi enseguida, y siga con las familias.
""")
interactivo("tcl")
nb.md(r"""
Con el dado bastan 5 lanzamientos. Con las familias, 30 reportes dan una distribución torcida, y ni siquiera con 400 se parece del todo a la curva. El mismo experimento en Python:
""")
nb.code(r"""
def promedios(n, veces=10_000):
    return rng.choice(poblacion, (veces, n)).mean(axis=1)

fig, ejes = plt.subplots(1, 3, figsize=(11, 3.2))
filas = []
for ax, n in zip(ejes, [30, 400, 2000]):
    x = promedios(n)
    ee = sigma / np.sqrt(n)
    ax.hist(x, bins=np.linspace(max(0, mu - 4 * ee), mu + 5 * ee, 50), density=True, color=AZUL)
    t = np.linspace(max(0, mu - 4 * ee), mu + 5 * ee, 200)
    ax.plot(t, stats.norm.pdf(t, mu, ee), color="black", ls="--", lw=1.5)
    ax.set(title=f"n = {n}", xlabel="promedio de familias", yticks=[])
    filas.append({"n": n, "σ/√n": ee, "desviación observada": x.std(), "asimetría": stats.skew(x)})
fig.suptitle("El promedio necesita cientos de reportes para parecerse a la curva normal (punteada)", x=0.01, ha="left")
fig.tight_layout()
plt.show()
pd.DataFrame(filas).round(2)
""")
nb.md(r"""
Las columnas `σ/√n` y `desviación observada` casi coinciden en las tres filas: la fórmula del error estándar no necesita normalidad. La `asimetría`, que en una campana es 0, baja despacio.

:::{warning} La regla de «n mayor que 30» no es una ley
Funciona con datos poco sesgados. Con daños, lluvias extremas, caudales o ingresos puede quedarse muy corta.
:::

La raíz cuadrada tiene una consecuencia costosa: para reducir el error **a la mitad** se necesitan **cuatro veces** más datos.

## 3. El intervalo de confianza

En la vida real se tiene **una** muestra, y no se conocen ni μ ni σ. Se reemplaza σ por la desviación de la muestra, *s*, y la curva normal por la *t* de Student, que es un poco más ancha y compensa ese reemplazo:

$$\bar{x} \pm t_{\,n-1} \cdot \frac{s}{\sqrt{n}}$$
""")
nb.code(r"""
def intervalo(x, confianza=0.95):
    n = len(x)
    t = stats.t.ppf((1 + confianza) / 2, df=n - 1)
    margen = t * x.std(ddof=1) / np.sqrt(n)
    return x.mean() - margen, x.mean() + margen

muestra = rng.choice(poblacion, 400)
lo, hi = intervalo(muestra)
print(f"promedio {muestra.mean():.1f}, IC 95 %: {lo:.1f} a {hi:.1f}")
print("scipy:  ", stats.ttest_1samp(muestra, 0).confidence_interval(0.95))
""")
nb.md(r"""
¿Qué significa el 95 %? Habla del **método**, no de este intervalo. Si repitiera el estudio muchas veces, cerca del 95 % de los intervalos contendría la media verdadera. El suyo la contiene o no, y normalmente no hay forma de saberlo.

| Se oye decir | ¿Es correcto? |
| --- | --- |
| «El método acierta en el 95 % de las muestras» | Sí |
| «Hay 95 % de probabilidad de que μ esté entre estos dos números» | No: μ es fija; lo que varía es el intervalo. Esa lectura es de la estadística bayesiana |
| «El 95 % de los reportes está en el intervalo» | No: el intervalo habla de la media, no de los datos |
| «Si dos intervalos se cruzan, no hay diferencia» | No: hay que calcular el intervalo **de la diferencia** (sección 6) |

## 4. ¿El 95 % es de verdad 95 %?

Como aquí conocemos μ, podemos comprobarlo. En la ilustración, cada línea es el intervalo de una muestra. Empiece con el logaritmo y cambie después a las familias sin transformar.
""")
interactivo("intervalos")
nb.code(r"""
def cobertura(pob, n, veces=10_000, confianza=0.95):
    m = rng.choice(pob, (veces, n))
    margen = stats.t.ppf((1 + confianza) / 2, n - 1) * m.std(axis=1, ddof=1) / np.sqrt(n)
    return np.mean(np.abs(m.mean(axis=1) - pob.mean()) <= margen)

tamanos = [5, 10, 30, 100, 400, 1000]
cob = pd.DataFrame({"familias": [cobertura(poblacion, n) for n in tamanos],
                    "log10(familias)": [cobertura(np.log10(poblacion), n) for n in tamanos]}, index=tamanos)

fig, ax = plt.subplots(figsize=(8, 3.8))
for col, color, dy in [("familias", NARANJA, -14), ("log10(familias)", AZUL, -12)]:
    ax.plot(cob.index, 100 * cob[col], marker="o", color=color, lw=2)
    ax.annotate(col, (tamanos[-1], 100 * cob[col].iloc[-1]), xytext=(8, dy), textcoords="offset points", va="center")
ax.axhline(95, color="black", ls="--", lw=1)
ax.text(5, 96.5, "lo prometido: 95 %")
ax.set(xscale="log", xticks=tamanos, xticklabels=tamanos, xlim=(4.5, 3000), ylim=(40, 100),
       xlabel="tamaño de la muestra", ylabel="% de intervalos que contienen μ",
       title="Con datos muy sesgados, un intervalo «del 95 %» acierta mucho menos")
ax.minorticks_off()
plt.show()
(100 * cob).round(1)
""")
nb.md(r"""
Con 30 reportes, el intervalo «del 95 %» contiene la media verdadera solo **dos de cada tres veces**. La fórmula no avisa: entrega dos números igual de convincentes. La razón es que casi todas las muestras pequeñas se quedan sin ningún desastre grande, y por eso subestiman a la vez la media y la desviación.

En la escala logarítmica, donde la población es menos sesgada, funciona casi como promete desde *n* = 30. Qué hacer entonces:

- **Preguntar otra cosa.** Si interesa el reporte típico, use la mediana o la media del logaritmo. Al devolver esta última con `10**x` se obtiene la media **geométrica** (8,4 familias), no los 114,7.
- **Usar un modelo** para datos sesgados o para extremos, como en el [cuaderno 07](07-estadistica-modelos.ipynb).
- **Conseguir más datos.** Si lo que importa es el total de familias, como en un presupuesto, la media es la cantidad correcta y no hay atajo.

### ¿Lo arregla el *bootstrap*?

El *bootstrap* remuestrea la propia muestra y no supone normalidad. Ayuda, pero no inventa los desastres que la muestra no vio:
""")
nb.code(r"""
def cobertura_bootstrap(n, veces=300):
    aciertos = 0
    for _ in range(veces):
        x = rng.choice(poblacion, n)
        ic = stats.bootstrap((x,), np.mean, n_resamples=999, method="BCa", rng=rng).confidence_interval
        aciertos += ic.low <= mu <= ic.high
    return aciertos / veces

for n in [30, 100, 400]:
    print(f"n = {n:3d}   t de Student: {cobertura(poblacion, n):.0%}   bootstrap BCa: {cobertura_bootstrap(n):.0%}")
""")
nb.md(r"""
Acierta más que la *t* en los tres tamaños, pero ninguno llega al 95 %, y con 30 reportes se queda cerca del 80 %. El *bootstrap* resuelve la falta de una fórmula, no la falta de información.

## 5. Intervalos para una proporción

¿Qué fracción de los reportes deja al menos una persona muerta? En los departamentos con pocos reportes, el porcentaje solo dice poco. Para proporciones no use la fórmula de la media: con pocos casos produce límites negativos. Use el intervalo de **Wilson**:
""")
nb.code(r"""
g = (e.assign(mortal=e["muertos"] > 0).groupby("departamento")["mortal"].agg(casos="sum", n="size").query("n >= 40"))
ic = [stats.binomtest(int(f.casos), int(f.n)).proportion_ci(method="wilson") for f in g.itertuples()]
g["p"], g["lo"], g["hi"] = g["casos"] / g["n"], [i.low for i in ic], [i.high for i in ic]
nacional = (e["muertos"] > 0).mean()

d = g.sort_values("p")
fig, ax = plt.subplots(figsize=(8, 8))
fuera = (d["lo"] > nacional) | (d["hi"] < nacional)
for y, (nombre, f) in enumerate(d.iterrows()):
    color = AZUL if fuera[nombre] else GRIS
    ax.plot([100 * f["lo"], 100 * f["hi"]], [y, y], color=color, lw=2)
    ax.plot(100 * f["p"], y, "o", color=color, ms=7)
ax.axvline(100 * nacional, color="black", ls="--", lw=1)
ax.set_yticks(range(len(d)), [f"{k.title().replace(' De ', ' de ').replace(' Del ', ' del ')} ({int(v)})" for k, v in d["n"].items()], fontsize=9)
ax.set(xlabel="% de reportes con al menos una persona muerta (IC 95 % de Wilson)",
       title="Los departamentos con pocos reportes tienen los intervalos más anchos")
ax.text(100 * nacional + 0.3, 0, f"nacional: {100 * nacional:.1f} %")
plt.show()
print(g.sort_values("p", ascending=False).head(3).round(3))
print("\nintervalos que no incluyen el valor nacional:", int(fuera.sum()), "de", len(g))
""")
nb.md(r"""
Lea la figura por el **ancho** de las líneas antes que por el orden de los puntos. Vaupés encabeza la lista con 7 casos en 57 reportes: su valor podría estar entre 6 y 23 %. Antioquia, con 3495 reportes, tiene un intervalo de apenas 1,7 puntos.

En azul están los departamentos cuyo intervalo no incluye el valor nacional: 21 de 33. Al hacer 33 comparaciones, alguna saldrá azul por azar, cerca de una o dos si no hubiera ninguna diferencia real.

:::{note} Qué mide y qué no mide este porcentaje
Es la fracción de **reportes** con muertes, no el riesgo de morir. Si un departamento solo reporta los eventos graves, su porcentaje sube sin que sea más peligroso. Ningún intervalo corrige eso.
:::

## 6. Comparar dos grupos

Para comparar no mire si dos intervalos se cruzan: calcule el intervalo **de la diferencia**. Si no contiene el cero, la diferencia es significativa al 5 %. El intervalo dice además de qué tamaño puede ser, y por eso informa más que un valor *p* solo.
""")

nb.code(r"""
from statsmodels.stats.proportion import confint_proportions_2indep

def diferencia(a, b):
    p, q = g.loc[a], g.loc[b]
    lo, hi = confint_proportions_2indep(int(p["casos"]), int(p["n"]), int(q["casos"]), int(q["n"]), method="newcomb")
    print(f"{a.title()} − {b.title()}: {100 * (p['p'] - q['p']):.1f} puntos (IC 95 %: {100 * lo:.1f} a {100 * hi:.1f})")

diferencia("ANTIOQUIA", "CAUCA")
diferencia("VAUPES", "ANTIOQUIA")
""")
nb.md(r"""
Antioquia supera a Cauca en unos 3 puntos, con un intervalo lejos del cero. Entre Vaupés y Antioquia la diferencia parece mayor, 5,6 puntos, pero su intervalo va de −0,7 a 16,6 puntos: los datos de Vaupés no alcanzan para decir de qué tamaño es.

«No significativo» tampoco quiere decir «iguales». Un intervalo ancho que incluye el cero dice que **no se sabe**, y uno angosto alrededor del cero, que la diferencia es pequeña.

## 7. ¿Cuántos datos necesito?

Se despeja *n* de la fórmula del margen. Para una media, $n = (z\,\sigma / m)^2$. Para una proporción, $n = z^2\,p(1-p) / m^2$.
""")
nb.code(r"""
def tamano_media(margen, desviacion, confianza=0.95):
    z = stats.norm.ppf((1 + confianza) / 2)
    return int(np.ceil((z * desviacion / margen) ** 2))

def tamano_proporcion(margen, p=0.5, confianza=0.95):
    z = stats.norm.ppf((1 + confianza) / 2)
    return int(np.ceil(z**2 * p * (1 - p) / margen**2))

print("proporción, margen de 5 puntos:", tamano_proporcion(0.05))
print("proporción, margen de 2,5 puntos:", tamano_proporcion(0.025))
print("media de familias, margen de 20:", tamano_media(20, sigma))
""")
nb.md(r"""
Reducir el margen a la mitad cuadruplica la muestra. `p=0.5` es el peor caso, y se usa cuando no se sabe nada de la proporción.

## 8. Cuando los datos no son independientes

El teorema pide observaciones independientes. Los reportes diarios no lo son: a un día con muchas emergencias suele seguirle otro parecido, porque la lluvia o la sequía duran varios días.
""")
nb.code(r"""
diario = (e[e["fecha"].dt.year == 2025].groupby("fecha").size()
            .reindex(pd.date_range("2025-01-01", "2025-12-31"), fill_value=0))
n, r = len(diario), diario.autocorr(1)
n_ef = n * (1 - r) / (1 + r)              # aproximación para un proceso AR(1)
print(f"media: {diario.mean():.1f} reportes por día; autocorrelación de un día al siguiente: {r:.2f}")
for nombre, k in [("como si fueran independientes", n), ("con n efectivo", n_ef)]:
    print(f"{nombre:30s} n = {k:3.0f}   margen ±{1.96 * diario.std() / np.sqrt(k):.2f}")
""")
nb.md(r"""
Los 365 días aportan tanta información como unos 126 días independientes, y el margen correcto es 1,7 veces más ancho que el ingenuo. Ignorar la dependencia produce intervalos demasiado optimistas. Pasa lo mismo con municipios vecinos o con varias mediciones de una misma persona.

La fórmula del *n* efectivo supone que la dependencia se apaga rápido y no considera la temporada del año. En una regresión, use los errores HAC del [cuaderno 07](07-estadistica-modelos.ipynb).
""")

nb.md("## Ejercicios")
nb.ejercicio(1, r"""
Con `cobertura()`, encuentre qué tamaño de muestra necesita la media de familias para que el intervalo «del 95 %» acierte al menos el 90 % de las veces. Pruebe 500, 700, 1000 y 1500.
""")
nb.solucion(r"""
for n in [500, 700, 1000, 1500]:
    print(n, f"{cobertura(poblacion, n, veces=4000):.1%}")
""")
nb.ejercicio(2, r"""
Construya un intervalo del 95 % para la **mediana** de familias con `stats.bootstrap` y una muestra de 100 reportes. ¿Contiene la mediana verdadera (5)? ¿Es más o menos estable que el de la media?
""")
nb.solucion(r"""
x = rng.choice(poblacion, 100)
for f in (np.median, np.mean):
    ic_f = stats.bootstrap((x,), f, method="percentile", rng=rng).confidence_interval
    print(f"{f.__name__:6s} {f(x):6.1f}   IC 95 %: {ic_f.low:.1f} a {ic_f.high:.1f}")
# La mediana apenas depende de los pocos reportes enormes: su intervalo es mucho más estrecho.
""")
nb.ejercicio(3, r"""
Calcule con Wilson la proporción de reportes con alguna persona muerta para cada **tipo de evento** con al menos 100 reportes. ¿Cuáles están claramente por encima del valor nacional?
""")
nb.solucion(r"""
t = e.assign(mortal=e["muertos"] > 0).groupby("evento")["mortal"].agg(casos="sum", n="size").query("n >= 100")
ic_t = [stats.binomtest(int(f.casos), int(f.n)).proportion_ci(method="wilson") for f in t.itertuples()]
t["%"], t["lo"], t["hi"] = 100 * t["casos"] / t["n"], [100 * i.low for i in ic_t], [100 * i.high for i in ic_t]
print(t[t["lo"] > 100 * nacional].sort_values("%", ascending=False).round(1))
""")
nb.ejercicio(4, r"""
**Reto.** Repita la simulación de cobertura con muestras de **20 días consecutivos** de `diario` en lugar de 20 días al azar. ¿Qué le pasa a la cobertura?
""")
nb.solucion(r"""
v, k = diario.to_numpy(float), 20
def cubre(x):
    lo, hi = intervalo(x)
    return lo <= v.mean() <= hi
azar = np.mean([cubre(rng.choice(v, k)) for _ in range(3000)])
seguidos = np.mean([cubre(v[i:i + k]) for i in rng.integers(0, len(v) - k, 3000)])
print(f"20 días al azar: {azar:.0%}   20 días seguidos: {seguidos:.0%}")
""")
nb.md(r"""
## Resumen

| Idea | En una línea |
| --- | --- |
| Error estándar | $s/\sqrt{n}$: cuánto varía una estimación de una muestra a otra. No es la desviación de los datos |
| Límite central | Los promedios tienden a una curva normal; con datos muy sesgados se necesitan cientos o miles |
| Intervalo del 95 % | Un método que acierta en 95 de cada 100 muestras, **si se cumplen sus supuestos** |
| Proporciones | Intervalo de Wilson, sobre todo con pocos casos |
| Dos grupos | El intervalo de la **diferencia**, no comparar a ojo si se cruzan |
| Más precisión | La mitad del margen cuesta cuatro veces más datos |
| Dependencia | Datos parecidos entre sí valen por menos: use el *n* efectivo o errores HAC |

Un intervalo mide solo el error de **muestreo**. No corrige un registro incompleto, un municipio que no reporta ni un cambio en la forma de clasificar los eventos.

**Anterior:** [07 Estadística y modelos](07-estadistica-modelos.ipynb) · **Siguiente:** [08 Datos vectoriales con geopandas](08-geopandas.ipynb).

## Para profundizar

- Diez, D., Çetinkaya-Rundel, M. y Barr, C. *OpenIntro Statistics*. Libro abierto; capítulos sobre inferencia. <https://www.openintro.org/book/os/>
- Greenland, S. et al. (2016). Statistical tests, P values, confidence intervals, and power: a guide to misinterpretations. *European Journal of Epidemiology*, 31, 337–350. <https://doi.org/10.1007/s10654-016-0149-3>
- Brown, L. D., Cai, T. T. y DasGupta, A. (2001). Interval Estimation for a Binomial Proportion. *Statistical Science*, 16(2), 101–133. <https://doi.org/10.1214/ss/1009213286>
- SciPy. *Resampling and Monte Carlo methods*. <https://docs.scipy.org/doc/scipy/tutorial/stats/resampling.html>
""")

if __name__ == "__main__":
    from pathlib import Path
    nb.guardar(Path(__file__).resolve().parents[2])
