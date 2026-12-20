from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/08-recomendacion.ipynb", "Sistemas de recomendación")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- plantear un problema de recomendación como una **matriz dispersa** de usuarios por ítems que hay que completar;
- distinguir la información **explícita** de la **implícita**, y explicar qué significa un cero en cada una;
- construir recomendadores por **popularidad**, por **contenido** y por **filtrado colaborativo** (usuario-usuario, ítem-ítem y factorización de matrices);
- evaluarlos con **partición temporal** y métricas de orden: *recall* en $k$ y NDCG;
- reconocer el **arranque en frío**, el sesgo de popularidad y los catálogos que cambian con el tiempo;
- decidir con honestidad si la personalización vale lo que cuesta.
:::

Los sistemas de recomendación deciden qué película, producto o noticia mostrarle a cada persona. La pregunta de fondo es más general: si conocemos **una parte** de las relaciones entre dos conjuntos, ¿cuáles de las que faltan son más probables?

**El caso.** Los «usuarios» son los municipios y los «ítems», los tipos de emergencia. Un municipio ya sabe que tiene inundaciones si las ha reportado. La pregunta útil para su plan de gestión del riesgo es otra: **¿para qué emergencias que todavía no ha reportado debería prepararse?** Los municipios parecidos a él pueden dar la pista.
""")

nb.md(r"""
## 1. La matriz de interacciones

Construimos la matriz con los reportes de **2019 a 2023** y la ponemos a prueba con las emergencias **nuevas** de 2024 y 2025: tipos que el municipio reportó en esos años y nunca antes.
""")

nb.code(CARGAR_UNGRD + r"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

e = ungrd.cargar_emergencias()
divipola = ungrd.cargar_divipola().set_index("divipola")
e = e[e["divipola"].isin(divipola.index)]
antes, despues = e[e["fecha"].dt.year <= 2023], e[e["fecha"].dt.year >= 2024]

t = pd.DataFrame({"2019–2023": antes["evento"].value_counts(), "2024–2025": despues["evento"].value_counts()}).fillna(0).astype(int)
t = t[t.sum(axis=1) >= 80].sort_values("2019–2023", ascending=False)
t.index = t.index.str.capitalize()
t
""")

nb.md(r"""
Antes de modelar, la tabla enseña algo: **el catálogo cambia**. *Temporal* desaparece después de 2023; *Racionamiento* aparece de la nada en 2024, y *Desabastecimiento de agua* pasa de casi nada a ser frecuente. En parte son cambios reales (la sequía de El Niño 2023-2024) y en parte, de cómo se clasifica. Ningún método que aprenda del pasado puede recomendar una categoría que no existía.

Dejamos los tipos con al menos 30 reportes **antes** de 2024. Elegirlos mirando 2024 sería fuga de información. También quitamos *Caso fortuito*, que no es una amenaza para la que se pueda preparar un municipio.
""")

nb.code(r"""
conteo = antes["evento"].value_counts()
tipos = [x for x in conteo[conteo >= 30].index if x != "CASO FORTUITO"]
nombres = [x.capitalize() for x in tipos]
def matriz(d):
    return pd.crosstab(d["divipola"], d["evento"]).reindex(index=divipola.index, columns=tipos, fill_value=0).to_numpy()
C = matriz(antes)                                            # conteos 2019–2023
A = (C > 0).astype(float)                                    # ¿lo ha reportado?
N = (matriz(despues) > 0) & (C == 0)                         # tipos nuevos en 2024–2025: lo que hay que adivinar
evaluables = np.where(N.any(axis=1))[0]

print(f"{A.shape[0]:,} municipios × {A.shape[1]} tipos de emergencia · {A.mean():.1%} de celdas con valor")
print(f"Tipos nuevos en 2024–2025: {N.sum():,}, en {len(evaluables)} municipios ({N[evaluables].sum(axis=1).mean():.1f} por municipio)")
orden = np.argsort(-A.sum(axis=1))
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.imshow(A[orden].T, aspect="auto", cmap="Blues", interpolation="nearest")
ax.set_yticks(range(len(tipos)), nombres, fontsize=7)
ax.set(xlabel="municipios, de más a menos tipos reportados", title="Matriz de interacciones 2019–2023 (azul = reportado)")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Es una matriz de información **implícita**. En una escala de estrellas (información explícita), un 1 es un «no me gusta». Aquí, un 0 puede significar tres cosas: que el municipio no está expuesto, que está expuesto y tuvo suerte, o que ocurrió y **no se reportó**. Recomendar es, precisamente, ordenar los ceros.

Con cerca de una quinta parte de las celdas llenas, es una matriz **poco** dispersa para este tipo de problema. En una tienda en línea es normal que falte más del 99 %.

## 2. Cómo se evalúa

A cada municipio le recomendamos $k$ tipos entre los que **no** ha reportado, y miramos cuántos de los que aparecieron después estaban en la lista:

- ***Recall* en $k$**: fracción de los tipos nuevos que quedaron entre los $k$ recomendados (dividida por $k$ si hubo más de $k$);
- **NDCG en $k$**: también premia que los aciertos estén **arriba** en la lista. Un acierto en la posición $j$ aporta $1 / \log_2(j + 1)$, y el total se divide por el mejor posible;
- **cobertura**: cuántos tipos distintos recomienda el sistema en total. Un sistema que a todos les dice lo mismo tiene poca.
""")

nb.code(r"""
def ranking(S):
    return np.argsort(-np.where(A > 0, -np.inf, S), axis=1, kind="stable")         # nunca recomienda lo ya reportado

def evaluar(S, filas=evaluables, detalle=False):
    o = ranking(S)
    aciertos = np.take_along_axis(N, o[:, :5], axis=1)[filas]
    n = N[filas].sum(axis=1)
    peso = 1 / np.log2(np.arange(2, 7))
    ideal = np.array([peso[:min(5, m)].sum() for m in n])
    d = pd.DataFrame({"recall@3": aciertos[:, :3].sum(axis=1) / np.minimum(3, n), "NDCG@5": (aciertos * peso).sum(axis=1) / ideal})
    return d if detalle else {**d.mean(), "cobertura (top 3)": len(np.unique(o[filas, :3]))}

rng = np.random.default_rng(0)
popularidad = np.tile(A.mean(axis=0), (len(A), 1))
S = {"al azar": rng.random(A.shape), "popularidad": popularidad}
pd.DataFrame({k: evaluar(v) for k, v in S.items()}).T.round(3)
""")

nb.md(r"""
La **popularidad**, recomendar a todos los tipos más comunes que aún no tienen, es la línea base obligatoria. Acierta cuatro veces más que el azar, y no conoce nada del municipio.

## 3. Filtrado colaborativo

La idea: si dos municipios han reportado cosas parecidas, lo que tiene uno y le falta al otro es un buen candidato. Nadie tiene que describir a los municipios; basta la matriz.

- **Usuario-usuario**: para cada municipio, buscar los más parecidos y promediar lo que reportan.
- **Ítem-ítem**: para cada tipo de emergencia, buscar los tipos que suelen aparecer en los mismos municipios.

El parecido se mide con el **coseno** entre filas (o columnas): $\cos(a, b) = \frac{a \cdot b}{\lVert a \rVert \lVert b \rVert}$.
""")

nb.code(r"""
def normalizar(M):
    return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)

def usuario_usuario(W, A, k=150):
    sim = normalizar(W) @ normalizar(W).T
    np.fill_diagonal(sim, 0)
    S = np.zeros_like(A)
    for i in range(len(A)):
        j = np.argpartition(-sim[i], k)[:k]
        S[i] = sim[i, j] @ A[j] / max(sim[i, j].sum(), 1e-9)
    return S

def item_item(W):
    sim = normalizar(W.T) @ normalizar(W.T).T
    np.fill_diagonal(sim, 0)
    return W @ sim, sim

L = np.log1p(C)                                              # el logaritmo modera a los municipios con muchos reportes
S["usuario-usuario"] = usuario_usuario(L, A)
S["ítem-ítem"], sim_item = item_item(A)

fig, ax = plt.subplots(figsize=(7, 5.8))
im = ax.imshow(sim_item, cmap="viridis", vmax=0.8)
ax.set_xticks(range(len(tipos)), nombres, rotation=90, fontsize=7)
ax.set_yticks(range(len(tipos)), nombres, fontsize=7)
fig.colorbar(im, label="coseno")
ax.set_title("Tipos de emergencia que aparecen en los mismos municipios")
fig.tight_layout()
plt.show()
pd.DataFrame({k: evaluar(v) for k, v in S.items()}).T.round(3)
""")

nb.md(r"""
La matriz de parecidos muestra un bloque claro: los seis o siete tipos más comunes aparecen juntos en casi todas partes. Fuera de ese bloque casi no hay coincidencias, salvo alguna con sentido físico, como **granizada con helada**.

Los dos métodos mejoran a la popularidad por muy poco. Antes de sacar conclusiones, probemos otras ideas.

## 4. Factorización de matrices

Otra forma de aprovechar la matriz es suponer que tiene **bajo rango**: que detrás de los 22 tipos hay pocos factores ocultos, como «montañoso», «costero» o «urbano». Cada municipio tiene un vector $u_i$, cada tipo un vector $v_j$, y el puntaje es su producto:

$$\hat A_{ij} = \mu_j + u_i^\top v_j.$$

La **descomposición en valores singulares** (SVD) da la mejor aproximación de rango $r$. Conservar solo los valores singulares grandes, el **umbral de valores singulares**, separa la señal del ruido. ¿Con qué rango? Para no usar los datos de prueba, lo elegimos **dentro** del entrenamiento: aprendemos con 2019-2021 y validamos con los tipos nuevos de 2022 y 2023.
""")

nb.code(r"""
def svd(A, r):
    mu = A.mean(axis=0)
    U, s, Vt = np.linalg.svd(A - mu, full_matrices=False)
    return mu + (U[:, :r] * s[:r]) @ Vt[:r]

C0 = matriz(antes[antes["fecha"].dt.year <= 2021])
A0 = (C0 > 0).astype(float)
N0 = (A > 0) & (A0 == 0)
def recall_validacion(S, k=3):
    o = np.argsort(-np.where(A0 > 0, -np.inf, S), axis=1)[:, :k]
    f = N0.any(axis=1)
    return (np.take_along_axis(N0, o, axis=1).sum(axis=1) / np.minimum(k, N0.sum(axis=1).clip(1)))[f].mean()

rangos = [0, 1, 2, 3, 5, 8, 12]
val = [recall_validacion(svd(A0, r)) for r in rangos]
pru = [evaluar(svd(A, r))["recall@3"] for r in rangos]
r_mejor = rangos[int(np.argmax(val))]

fig, ax = plt.subplots(1, 2, figsize=(11, 3.5))
ax[0].bar(range(1, len(tipos) + 1), np.linalg.svd(A - A.mean(axis=0), compute_uv=False), color="#9ecae1")
ax[0].set(xlabel="componente", ylabel="valor singular", title="Valores singulares de la matriz centrada")
ax[1].plot(rangos, val, "o-", label="validación (2022–2023)")
ax[1].plot(rangos, pru, "s--", color="gray", label="prueba (2024–2025)")
ax[1].set(xlabel="rango r (0 = popularidad)", ylabel="recall@3", title="¿Cuántos factores?")
ax[1].legend(fontsize=8)
fig.tight_layout()
plt.show()
S[f"SVD (rango {r_mejor})"] = svd(A, r_mejor)
print(f"Rango elegido por validación: {r_mejor}")
""")

nb.md(r"""
El resultado es incómodo y útil: la validación elige **rango 0**, es decir, ningún factor oculto. La popularidad sola gana, y cada factor añadido empeora las cosas. La figura de la izquierda lo explica: fuera de los dos primeros, los valores singulares decrecen despacio, sin el codo que delataría una estructura de bajo rango.

La factorización ganó fama con millones de calificaciones de películas. Con 22 columnas, los factores terminan **reproduciendo los ceros** de la propia matriz, que es justo lo que no queremos. La curva gris de la prueba cuenta la misma historia, pero no la usamos para decidir.

## 5. Recomendar por contenido y combinar

Un recomendador **por contenido** usa características de los usuarios o de los ítems, no las interacciones. De un municipio sabemos algo muy informativo: **dónde está**. En el cuaderno [05](05-redes-grafos.ipynb) vimos que los vecinos se parecen. Este recomendador promedia lo que han reportado los 40 municipios más cercanos. Después sumamos los puntajes geográfico y colaborativo en un **híbrido**:
""")

nb.code(r"""
from scipy.spatial import cKDTree

coord = divipola[["latitud", "longitud"]].to_numpy()
def geografico(A, k=40):
    vecinos = cKDTree(coord).query(coord, k + 1)[1][:, 1:]
    return A[vecinos].mean(axis=1)

S["contenido: 40 más cercanos"] = geografico(A)
S["híbrido: cercanos + usuario-usuario"] = S["contenido: 40 más cercanos"] + S["usuario-usuario"]

tabla = pd.DataFrame({k: evaluar(v) for k, v in S.items()}).T
tabla.round(3)
""")

nb.md(r"""
Las diferencias son pequeñas. ¿Son reales? Comparamos cada método con la popularidad **en los mismos municipios** y remuestreamos los municipios con *bootstrap*:
""")

nb.code(r"""
base = evaluar(S["popularidad"], detalle=True)
idx = np.random.default_rng(0).integers(0, len(evaluables), (2000, len(evaluables)))
filas = []
for nombre, s in S.items():
    if nombre in ("popularidad", "al azar"): continue
    fila = {"método": nombre}
    for m in ["recall@3", "NDCG@5"]:
        d = (evaluar(s, detalle=True)[m] - base[m]).to_numpy()
        b = d[idx].mean(axis=1)
        fila[f"Δ {m}"] = f"{d.mean():+.3f} [{np.quantile(b, 0.025):+.3f}, {np.quantile(b, 0.975):+.3f}]"
    filas.append(fila)
print("Diferencia con la popularidad e intervalo bootstrap del 95 %")
pd.DataFrame(filas).set_index("método")
""")

nb.md(r"""
Por separado, ningún método mejora con claridad el *recall* en 3: todos los intervalos incluyen el cero. En NDCG, que mira el orden de la lista, sí hay mejoras pequeñas. El **híbrido** es el único que gana en las dos métricas: unos tres puntos de *recall* (0,679 frente a 0,647). Los dos métodos se equivocan en municipios distintos, y por eso combinarlos ayuda.

¿Vale la pena? La popularidad consigue el 95 % de ese resultado con una línea de código. La mejora es real, pero modesta, y hay que decir ambas cosas. Además, elegimos los 40 y los 150 vecinos sin afinarlos; el ejercicio 1 comprueba que el primero no es decisivo.

## 6. Arranque en frío

El filtrado colaborativo necesita historia. A un municipio sin reportes no se le puede buscar parecidos: es el problema del **arranque en frío**. Separamos los resultados según cuántos tipos había reportado cada municipio antes de 2024:
""")

nb.code(r"""
previos = A.sum(axis=1)
grupos = {"0 a 2 tipos": previos <= 2, "3 a 5 tipos": (previos >= 3) & (previos <= 5), "6 o más tipos": previos >= 6}
metodos = ["popularidad", "usuario-usuario", "contenido: 40 más cercanos", "híbrido: cercanos + usuario-usuario"]
filas = {}
for g, f in grupos.items():
    ii = evaluables[f[evaluables]]
    filas[f"{g} (n = {len(ii)})"] = {m: evaluar(S[m], ii)["recall@3"] for m in metodos}
print("recall@3 según la historia del municipio")
pd.DataFrame(filas).round(3)
""")

nb.md(r"""
En los municipios con poca historia, el filtrado colaborativo no le gana a la popularidad, como se esperaba. El contenido sí (0,749 frente a 0,692), porque la ubicación se conoce aunque no haya un solo reporte. A medida que el municipio acumula historia, el híbrido toma la delantera. Los grupos son pequeños, sobre todo el primero, así que lea estas diferencias como indicios.

Es la receta habitual en la práctica: contenido para los usuarios nuevos, filtrado colaborativo cuando hay datos.

## 7. Lo que ve el usuario

Una recomendación sin explicación no convence a nadie, y menos a un consejo municipal de gestión del riesgo. La ventaja de los métodos por vecindad es que la razón se puede decir en una frase:
""")

nb.code(r"""
H = S["híbrido: cercanos + usuario-usuario"]
vec = cKDTree(coord).query(coord, 41)[1][:, 1:]
def recomendar(codigo, k=3):
    i = divipola.index.get_loc(codigo)
    print(f"{divipola['municipio_dane'].iloc[i].title()} ({divipola['departamento_dane'].iloc[i].title()})")
    print("  Ya reportó:", ", ".join(nombres[j].lower() for j in np.where(A[i] > 0)[0]) or "nada")
    for j in ranking(H)[i, :k]:
        print(f"  → {nombres[j]}: {int(A[vec[i], j].sum())} de los 40 municipios más cercanos ya lo reportaron"
              + ("  ✓ ocurrió en 2024–2025" if N[i, j] else ""))

for codigo in ["44650", "15244", "70429", "05579"]:
    recomendar(codigo)
""")

nb.md(r"""
Las razones se entienden y se pueden discutir. También se ven los límites:

- El sistema recomienda *Temporal*, una categoría que dejó de usarse en 2024. Quien conoce los datos la quitaría.
- Que una recomendación no se haya cumplido en dos años no la hace mala. Un tipo de emergencia puede tardar décadas en presentarse.
- El sistema aprende de **reportes**. Si en una región no se reportan las sequías, tampoco las recomendará a los vecinos. El error se propaga con apariencia de objetividad.

:::{warning} Esto no es un análisis de amenaza
La lista sirve para abrir la conversación («sus vecinos reportan avenidas torrenciales, ¿lo han revisado?»), no para decidir qué amenazas existen. Eso lo dicen los estudios de amenaza, la geología y el clima.
:::

:::{note} ¿Y las redes neuronales?
Los recomendadores modernos de gran escala aprenden los vectores $u_i$ y $v_j$ con redes neuronales (modelos de «dos torres» o *Neural Collaborative Filtering*), que combinan interacciones, texto, imágenes y contexto. Valen la pena con millones de interacciones. Con 1 122 filas y unas 20 columnas, el problema no los necesita. Incluso en bases de datos estándar, métodos simples bien ajustados han igualado o superado a varios modelos neuronales publicados (Ferrari Dacrema et al., 2019).
:::

## 8. Ejercicios
""")

nb.ejercicio(1, r"""
¿Cambia el resultado con el número de vecinos geográficos? Elija $k$ entre 5, 10, 20, 40, 80 y 160 con la **validación** 2022–2023 (`recall_validacion` y `geografico(A0, k)`) y después mire la prueba.
""")
nb.solucion(r"""
print(pd.DataFrame({k: {"validación": recall_validacion(geografico(A0, k)), "prueba": evaluar(geografico(A, k))["recall@3"]}
                    for k in [5, 10, 20, 40, 80, 160]}).T.round(3))
# La curva es plana en un rango amplio: el método no depende de afinar k con precisión.
""")

nb.ejercicio(2, r"""
**El sesgo de popularidad.** Calcule el *recall* en 3 por separado para cada tipo de emergencia: de los municipios donde apareció por primera vez, ¿en qué fracción estaba entre los 3 recomendados por el híbrido? ¿Qué tipos nunca se recomiendan?
""")
nb.solucion(r"""
top3 = np.zeros_like(N)
np.put_along_axis(top3, ranking(H)[:, :3], True, axis=1)
r = pd.DataFrame({"municipios nuevos": N.sum(axis=0), "recomendado": (N & top3).sum(axis=0)}, index=nombres)
r["fracción"] = (r["recomendado"] / r["municipios nuevos"].clip(lower=1)).round(2)
print(r.sort_values("fracción", ascending=False))
# El sistema acierta en lo común y casi nunca sugiere lo raro. Para gestión del riesgo es un defecto serio:
# un sismo es poco frecuente en los reportes, y no por eso un municipio debe dejar de prepararse.
""")

nb.ejercicio(3, r"""
Una partición **al azar** de las celdas es común en los tutoriales. Oculte el 20 % de los unos de `A`, recomiende con la SVD de rango 1 y con popularidad, y mida el *recall* en 3 sobre los ocultos. ¿Es más optimista que la prueba temporal?
""")
nb.solucion(r"""
g = np.random.default_rng(1)
oculto = (A > 0) & (g.random(A.shape) < 0.2)
Av = np.where(oculto, 0, A)
def recall_azar(S):
    o = np.argsort(-np.where(Av > 0, -np.inf, S), axis=1)[:, :3]
    f = oculto.any(axis=1)
    return (np.take_along_axis(oculto, o, axis=1).sum(axis=1) / np.minimum(3, oculto.sum(axis=1).clip(1)))[f].mean()
print(f"Celdas al azar: popularidad = {recall_azar(np.tile(Av.mean(axis=0), (len(Av), 1))):.3f} · SVD = {recall_azar(svd(Av, 1)):.3f}")
print(f"Temporal:       popularidad = {tabla.loc['popularidad', 'recall@3']:.3f} · SVD = {evaluar(svd(A, 1))['recall@3']:.3f}")
# Es más optimista: al ocultar celdas al azar se esconden sobre todo los tipos comunes, los más fáciles.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| información implícita | un cero no es un «no»: hay que ordenarlos | matriz binaria |
| popularidad | línea base obligatoria, difícil de superar | `A.mean(axis=0)` |
| filtrado colaborativo | usar las coincidencias entre usuarios o entre ítems | coseno y vecinos |
| factorización | pocos factores ocultos explican la matriz | `np.linalg.svd` y rango |
| por contenido | usar atributos: sirve sin historia | vecinos geográficos |
| métricas de orden | acertar, y acertar arriba | *recall* y NDCG en $k$ |
| partición temporal | adivinar lo que vino después, no celdas al azar | corte por año |
| arranque en frío | sin historia no hay filtrado colaborativo | recurrir al contenido |

En el siguiente cuaderno, [Agentes y RAG](09-agentes-rag.ipynb), los datos pasan a ser texto: un sistema que busca en documentos de gestión del riesgo y responde citando la fuente.

## Fuentes

- Koren, Y., Bell, R. y Volinsky, C. (2009). Matrix factorization techniques for recommender systems. *Computer*, 42(8), 30–37. <https://doi.org/10.1109/MC.2009.263>
- Hu, Y., Koren, Y. y Volinsky, C. (2008). Collaborative filtering for implicit feedback datasets. *ICDM 2008*. <https://doi.org/10.1109/ICDM.2008.22>
- Chatterjee, S. (2015). Matrix estimation by universal singular value thresholding. *Annals of Statistics*, 43(1), 177–214. <https://doi.org/10.1214/14-AOS1272>
- Järvelin, K. y Kekäläinen, J. (2002). Cumulated gain-based evaluation of IR techniques. *ACM Transactions on Information Systems*, 20(4), 422–446. <https://doi.org/10.1145/582415.582418>
- Ferrari Dacrema, M., Cremonesi, P. y Jannach, D. (2019). Are we really making much progress? A worrying analysis of recent neural recommendation approaches. *RecSys 2019*. <https://arxiv.org/abs/1907.06902>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`).
""")

if __name__ == "__main__":
    guardar(nb)
