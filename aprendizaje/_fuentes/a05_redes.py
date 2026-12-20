from comun import Cuaderno, guardar, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/05-redes-grafos.ipynb", "Redes y grafos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- representar relaciones con un **grafo** y su **matriz de adyacencia**, y describirlo con su densidad, sus grados y sus distancias;
- calcular e interpretar cuatro **centralidades**: de grado, de cercanía, de intermediación y de vector propio;
- detectar **comunidades** con Louvain y evaluarlas con la **modularidad**;
- construir una red a partir de **coincidencias** en los datos y comprobar, con un **modelo nulo**, que no son producto del azar ni de la estacionalidad;
- medir si los nodos conectados se parecen (**asortatividad**).
:::

Hasta ahora cada municipio fue una fila independiente de las demás. Pero los municipios tienen vecinos, comparten cuencas y carreteras, y una misma temporada de lluvias los afecta juntos. Un **grafo** (o red) representa justamente eso: un conjunto de **nodos** y las **aristas** que los conectan.

**El caso.** Trabajamos con dos redes de los mismos nodos, los municipios de Colombia:

1. la red de **vecindad**: dos municipios están conectados si comparten límite;
2. la red de **coincidencia**: dos municipios están conectados si reportan inundaciones en las mismas semanas.

La primera es un hecho geográfico. La segunda hay que inferirla, y ahí están las trampas.
""")

nb.md(r"""
## 1. Construir la red de vecindad

Los polígonos municipales vienen del DANE ([Python 08](../python/08-geopandas.ipynb)). Una unión espacial encuentra los pares que se tocan. Como la geometría está simplificada, algunos pares comparten solo un punto o unos metros; exigimos al menos 50 m de límite común.
""")

nb.code(CARGAR_UNGRD + r"""
import geopandas as gpd
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd

mun = ungrd.cargar_municipios().dropna(subset=["divipola"]).to_crs(9377).set_index("divipola")
mun["nombre"] = mun["municipio_dane"].str.title()
mun["departamento"] = mun["departamento_dane"].str.title()

pares = gpd.sjoin(mun[["geometry"]].reset_index(), mun[["geometry"]].reset_index(), predicate="intersects")
pares = pares[pares["divipola_left"] < pares["divipola_right"]]
geom = mun["geometry"].to_dict()
pares["limite_km"] = [geom[a].intersection(geom[b]).length / 1000 for a, b in zip(pares["divipola_left"], pares["divipola_right"])]
pares = pares[pares["limite_km"] > 0.05]

G = nx.Graph()
G.add_nodes_from(mun.index)
G.add_weighted_edges_from(pares[["divipola_left", "divipola_right", "limite_km"]].itertuples(index=False), weight="limite_km")
componentes = sorted(nx.connected_components(G), key=len, reverse=True)
print(f"{G.number_of_nodes():,} nodos y {G.number_of_edges():,} aristas")
print("Componentes:", [len(c) for c in componentes], "· aislados:", [mun.loc[next(iter(c)), "nombre"] for c in componentes[1:]])
""")

nb.md(r"""
Los dos nodos aislados son las islas. Para lo que sigue usamos la **componente gigante**: los municipios continentales, donde siempre hay un camino entre dos cualesquiera.

## 2. Describir una red

La **matriz de adyacencia** $A$ tiene una fila y una columna por nodo: $A_{ij} = 1$ si $i$ y $j$ están conectados y 0 si no. De ella salen las medidas básicas:

- **grado** de un nodo: cuántos vecinos tiene, $k_i = \sum_j A_{ij}$;
- **densidad**: fracción de los pares posibles que están conectados, $\frac{2m}{n(n-1)}$, con $m$ aristas;
- **distancia**: número de aristas del camino más corto entre dos nodos;
- **coeficiente de agrupamiento**: con qué frecuencia dos vecinos de un nodo son vecinos entre sí.

Para ver si un valor es alto o bajo hace falta una referencia. Usamos una red **al azar** con los mismos nodos y las mismas aristas:
""")

nb.code(r"""
G = G.subgraph(componentes[0]).copy()
A = nx.to_scipy_sparse_array(G, weight=None)
print(f"Matriz de adyacencia: {A.shape}, {A.nnz:,} unos; {1 - A.nnz / A.shape[0]**2:.1%} de ceros")

azar = nx.gnm_random_graph(G.number_of_nodes(), G.number_of_edges(), seed=0)
azar = azar.subgraph(max(nx.connected_components(azar), key=len))
def describir(g):
    return {"grado medio": 2 * g.number_of_edges() / g.number_of_nodes(), "grado máximo": max(d for _, d in g.degree()),
            "densidad": nx.density(g), "agrupamiento": nx.average_clustering(g),
            "distancia media": nx.average_shortest_path_length(g), "diámetro": nx.diameter(g)}
print(pd.DataFrame({"vecindad": describir(G), "al azar": describir(azar)}).round(3))

fig, ax = plt.subplots(figsize=(6.5, 3.2))
for g, color, nombre in [(G, "#08519c", "vecindad"), (azar, "#bdbdbd", "al azar")]:
    ax.hist([d for _, d in g.degree()], bins=np.arange(0.5, 21.5), alpha=0.65, color=color, label=nombre)
ax.set(xlabel="grado (número de vecinos)", ylabel="municipios", title="Distribución de grados")
ax.legend()
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Casi toda la matriz son ceros, y por eso se guarda en formato **disperso**. La red de vecindad tiene un agrupamiento altísimo frente a la del azar (los vecinos de un municipio suelen limitar entre sí) y distancias mucho más largas: no hay atajos, porque solo se avanza de un municipio al de al lado. Es la firma de una red **espacial**. Las redes sociales o la de vuelos, en cambio, tienen nodos con muchísimas conexiones y caminos cortos.

## 3. Centralidad: ¿qué municipios son importantes?

«Importante» puede querer decir cosas distintas, y hay una centralidad para cada una:

| Centralidad | Pregunta | Fórmula |
| --- | --- | --- |
| de grado | ¿cuántos vecinos tiene? | $k_i / (n-1)$ |
| de cercanía | ¿qué tan cerca está de todos? | $(n-1) / \sum_j d(i,j)$ |
| de intermediación | ¿por cuántos caminos más cortos pasa? | $\sum_{s \neq t} \sigma_{st}(i) / \sigma_{st}$ |
| de vector propio | ¿sus vecinos también son importantes? | $A x = \lambda_{\max} x$ |

En la tercera, $\sigma_{st}$ es el número de caminos más cortos entre $s$ y $t$ y $\sigma_{st}(i)$ los que pasan por $i$.
""")

nb.code(r"""
centralidad = pd.DataFrame({
    "grado": nx.degree_centrality(G),
    "cercanía": nx.closeness_centrality(G),
    "intermediación": nx.betweenness_centrality(G),
    "vector propio": nx.eigenvector_centrality(G, max_iter=5000),
})
etiqueta = mun["nombre"] + " (" + mun["departamento"] + ")"
pd.DataFrame({c: etiqueta[centralidad[c].nlargest(6).index].to_numpy() for c in centralidad}, index=range(1, 7))
""")

nb.code(r"""
mapa = mun.join(centralidad)
fig, ax = plt.subplots(1, 4, figsize=(15, 5))
for a, c in zip(ax, centralidad):
    mapa.assign(r=mapa[c].rank(pct=True)).plot("r", ax=a, cmap="viridis", lw=0, missing_kwds={"color": "#eeeeee"})
    a.set(title=c, xlim=(4.25e6, 5.75e6))
    a.axis("off")
fig.suptitle("Centralidad de cada municipio (percentil: amarillo = más central)")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Cada medida cuenta una historia distinta:

- por **grado** gana Bogotá, que limita con muchos municipios pequeños de Cundinamarca, y aparecen municipios muy extensos, como Solano;
- por **intermediación** y **cercanía** gana el **Magdalena Medio**: Puerto Boyacá, Puerto Berrío, La Dorada. Para ir del Caribe al sur pasando de municipio en municipio casi siempre se cruza por allí. Sin datos de carreteras, ríos ni historia, la red señala el corredor por el que de verdad pasa buena parte del país;
- por **vector propio**, la importancia se concentra alrededor de Bogotá y sus vecinos del Meta. Es la más engañosa aquí: en redes espaciales tiende a localizarse en la zona más densa y deja casi en cero al resto.

:::{warning} La medida supone algo sobre lo que circula
La intermediación cuenta caminos **más cortos**, como si todo límite se pudiera cruzar. Entre dos municipios vecinos puede haber una cordillera sin vía. Para decidir rutas de ayuda humanitaria hay que usar la **red vial**, con tiempos de viaje como peso de las aristas. Las fórmulas son las mismas; la red, no.
:::

### Qué pasa si se pierde un nodo

La intermediación también sirve para estudiar la **robustez**: se quitan nodos y se observa cuánto queda conectado.
""")

nb.code(r"""
def tamano_gigante(g, orden, pasos):
    h, n, res = g.copy(), g.number_of_nodes(), []
    for i in range(max(pasos) + 1):
        if i in pasos:
            res.append(len(max(nx.connected_components(h), key=len)) / n)
        h.remove_node(orden[i])
    return res

pasos = list(range(0, 121, 10))
rng = np.random.default_rng(0)
al_azar = np.mean([tamano_gigante(G, list(rng.permutation(list(G))), pasos) for _ in range(20)], axis=0)
por_inter = tamano_gigante(G, list(centralidad["intermediación"].sort_values(ascending=False).index), pasos)
por_grado = tamano_gigante(G, list(centralidad["grado"].sort_values(ascending=False).index), pasos)

fig, ax = plt.subplots(figsize=(6.5, 3.5))
ax.plot(pasos, al_azar, "o-", color="gray", label="al azar")
ax.plot(pasos, por_grado, "s-", color="#08519c", label="mayor grado primero")
ax.plot(pasos, por_inter, "^-", color="#d95f02", label="mayor intermediación primero")
ax.set(xlabel="municipios retirados", ylabel="fracción en la componente gigante", title="Robustez de la red de vecindad", ylim=(0, 1.03))
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
print(pd.DataFrame({"al azar": al_azar, "grado": por_grado, "intermediación": por_inter}, index=pasos).loc[[20, 60, 120]].round(2))
""")

nb.md(r"""
Retirar municipios al azar, o los de mayor grado, apenas fragmenta la red: con 120 municipios menos, cerca del 90 % del resto sigue conectado. Retirar los de mayor **intermediación** la parte en pedazos: con 60, la componente gigante baja a 78 %, y con 120, a 28 %. Los nodos críticos no son los que más vecinos tienen, sino los que hacen de **puente**.

## 4. Comunidades: Louvain y modularidad

Una **comunidad** es un conjunto de nodos con muchas conexiones entre sí y pocas hacia afuera. La **modularidad** compara las aristas internas de una partición con las que habría al azar, si cada nodo conservara su grado:

$$Q = \frac{1}{2m} \sum_{ij} \left[A_{ij} - \frac{k_i k_j}{2m}\right] \delta(c_i, c_j),$$

donde $\delta(c_i, c_j) = 1$ si $i$ y $j$ están en la misma comunidad. El algoritmo de **Louvain** la maximiza de forma voraz: mueve cada nodo a la comunidad vecina que más aumenta $Q$, luego trata cada comunidad como un nodo y repite.

Aquí tenemos con qué comparar: los **departamentos** son una partición del país hecha por personas.
""")

nb.code(r"""
from sklearn.metrics import adjusted_rand_score

def como_serie(particion):
    return pd.Series({n: i for i, c in enumerate(particion) for n in c})

corridas = [nx.community.louvain_communities(G, weight=None, seed=s) for s in range(20)]
Q = [nx.community.modularity(G, c, weight=None) for c in corridas]
comunidades = como_serie(corridas[int(np.argmax(Q))]).reindex(list(G))
departamentos = mun.loc[list(G), "departamento"]
Q_dep = nx.community.modularity(G, [set(x.index) for _, x in departamentos.groupby(departamentos)], weight=None)

print(f"Louvain (20 semillas): entre {min(map(len, corridas))} y {max(map(len, corridas))} comunidades, Q entre {min(Q):.3f} y {max(Q):.3f}")
print(f"Departamentos: {departamentos.nunique()} grupos, Q = {Q_dep:.3f}")
print(f"Acuerdo entre corridas (ARI medio con la mejor): {np.mean([adjusted_rand_score(comunidades, como_serie(c).reindex(list(G))) for c in corridas]):.2f}")
print(f"Acuerdo Louvain–departamentos (ARI): {adjusted_rand_score(comunidades, departamentos):.2f}")

fig, ax = plt.subplots(1, 2, figsize=(11, 6))
mun.join(comunidades.rename("com")).plot("com", ax=ax[0], cmap="tab20", lw=0, categorical=True, missing_kwds={"color": "#eee"})
mun.assign(c=mun["departamento"].astype("category").cat.codes * 7 % 20).plot("c", ax=ax[1], cmap="tab20", lw=0)
for a, t in zip(ax, ["Comunidades de Louvain", "Departamentos"]):
    a.set(title=t, xlim=(4.25e6, 5.75e6))
    a.axis("off")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Louvain parte el país en unas 16 regiones compactas que no conocen los nombres de los departamentos, aunque varias se les parecen: Nariño, Chocó o la Orinoquia. Su modularidad supera a la de los departamentos porque eso es lo único que busca, mientras que los límites departamentales responden a la historia.

Dos advertencias:

- **Las comunidades cambian con la semilla.** El ARI medio entre corridas es 0,69, con modularidades casi idénticas. Hay muchas particiones distintas igual de buenas, y ninguna es *la* verdadera.
- **Una modularidad alta no demuestra que existan comunidades.** Cualquier red espacial, incluso una cuadrícula perfecta, tiene modularidad alta.

## 5. Una red inferida: municipios que se inundan juntos

Ahora construimos una red a partir de los datos. Conectamos dos municipios si reportan **inundaciones en la misma semana** más de lo esperable. La frase «más de lo esperable» es la parte difícil. Empecemos por la versión ingenua, que cuenta semanas en común:
""")

nb.code(r"""
e = ungrd.cargar_emergencias()
inu = e[(e["evento"] == "INUNDACION") & e["divipola"].isin(list(G))].copy()
inu["semana"] = inu["fecha"].dt.day_of_year.sub(1).floordiv(7).clip(upper=51)
inu["anio"] = inu["fecha"].dt.year - 2019
inu = inu.drop_duplicates(["divipola", "anio", "semana"])
cuenta = inu["divipola"].value_counts()
nodos = sorted(cuenta[cuenta >= 5].index)

cubo = np.zeros((len(nodos), 7, 52), dtype=np.float32)                       # municipio × año × semana
pos = {n: i for i, n in enumerate(nodos)}
sel = inu[inu["divipola"].isin(nodos)]
cubo[sel["divipola"].map(pos), sel["anio"], sel["semana"]] = 1
M = cubo.reshape(len(nodos), -1)
comunes = M @ M.T
np.fill_diagonal(comunes, 0)

print(f"{len(nodos)} municipios con 5 o más semanas con inundaciones")
grado_ingenuo = pd.Series((comunes >= 2).sum(axis=1), index=nodos)
print(f"Correlación (Spearman) entre el grado en la red ingenua y el número de reportes: "
      f"{grado_ingenuo.corr(cuenta[nodos], method='spearman'):.2f}")
""")

nb.md(r"""
Con la regla «2 o más semanas en común», el grado de un municipio depende sobre todo de **cuántos reportes tiene**. La red ingenua no mide sincronía: mide frecuencia. Además, en las temporadas de lluvias todos reportan más, y dos municipios sin ninguna relación coincidirán solo por la estación.

Necesitamos un **modelo nulo**: una versión de los datos que conserve todo lo que no nos interesa (cuántas semanas reporta cada municipio y en qué época del año) y destruya lo que queremos medir (que coincidan en las **mismas** semanas). Lo logramos barajando los **años** de cada municipio por separado: la inundación de la semana 18 de 2021 pasa a la semana 18 de otro año. Con 500 barajadas obtenemos, para cada par, las coincidencias esperadas y la probabilidad de igualar o superar lo observado:
""")

nb.code(r"""
rng = np.random.default_rng(0)
B = 500
suma, supera = np.zeros_like(comunes), np.zeros_like(comunes)
for b in range(B):
    orden = rng.permuted(np.tile(np.arange(7), (len(nodos), 1)), axis=1)
    N = cubo[np.arange(len(nodos))[:, None], orden].reshape(len(nodos), -1)
    C = N @ N.T
    suma += C
    supera += C >= comunes
esperado, p = suma / B, (supera + 1) / (B + 1)

i, j = np.triu_indices(len(nodos), 1)
xy = mun.loc[nodos].geometry.centroid
dist = np.hypot(xy.x.to_numpy()[i] - xy.x.to_numpy()[j], xy.y.to_numpy()[i] - xy.y.to_numpy()[j]) / 1000
t = pd.DataFrame({"i": i, "j": j, "observado": comunes[i, j], "esperado": esperado[i, j], "p": p[i, j], "km": dist})
t["tramo"] = pd.cut(t["km"], [0, 50, 100, 200, 400, 2000], labels=["< 50", "50–100", "100–200", "200–400", "> 400"])
r = t.groupby("tramo", observed=True).agg(pares=("p", "size"), observado=("observado", "mean"), esperado=("esperado", "mean"))
r["razón"] = r["observado"] / r["esperado"]
print(f"En todos los pares: observado / esperado = {t['observado'].sum() / t['esperado'].sum():.2f}")
r.round(3)
""")

nb.md(r"""
La sincronía es real y **decae con la distancia**: los municipios a menos de 50 km coinciden 2,6 veces más de lo esperado, y los que están a más de 400 km, apenas 1,2 veces. Que la razón siga por encima de 1 a grandes distancias también tiene sentido: hay años lluviosos en todo el país, como los de La Niña, y al barajar los años ese efecto común se pierde.

Para dibujar la red hay que decidir qué pares conectar. Son más de 43 000 pruebas, y con $p < 0{,}05$ se colarían muchas conexiones falsas. Aplicamos la corrección de **Benjamini-Hochberg**, que controla la proporción esperada de falsos positivos entre las conexiones aceptadas (aquí, 10 %). El $p$ mínimo de 500 barajadas es 0,002, demasiado grueso para tantas pruebas, así que usamos una aproximación de Poisson con el valor esperado de cada par:
""")

nb.code(r"""
from scipy.stats import poisson, false_discovery_control

t["p_poisson"] = poisson.sf(t["observado"] - 1, t["esperado"].clip(lower=1 / B))
t["q"] = false_discovery_control(t["p_poisson"])
print(f"Pares con p < 0,05 sin corregir: {(t['p_poisson'] < 0.05).sum():,} de {len(t):,}")
print(f"Pares con q < 0,10 tras corregir: {(t['q'] < 0.10).sum()}  (q mínimo = {t['q'].min():.2f})")
print("Coincidencias del par más sincronizado:", t.loc[t["p_poisson"].idxmin(), ["observado", "esperado", "km"]].round(2).to_dict())
""")

nb.md(r"""
**Ninguna** conexión entre dos municipios concretos sobrevive. No contradice la tabla anterior: en conjunto, la sincronía es clarísima; par por par, con una o dos coincidencias, no hay datos para afirmar nada. Quien hubiera dibujado la red con $p < 0{,}05$ habría publicado un mapa con cientos de líneas sin sustento.

### Subir de escala

La salida es agregar. Entre **departamentos** hay muchas más coincidencias por par. Contamos, para cada departamento y semana, cuántos municipios reportaron inundación, y barajamos los años de cada departamento **en bloque**, para conservar la sincronía interna y medir solo la que hay entre departamentos:
""")

nb.code(r"""
inu["dep"] = inu["divipola"].map(mun["departamento"])
deps = sorted(inu["dep"].value_counts().loc[lambda s: s >= 40].index)
cd = np.zeros((len(deps), 7, 52))
for (d, a, s), n in inu[inu["dep"].isin(deps)].groupby(["dep", "anio", "semana"]).size().items():
    cd[deps.index(d), a, s] = np.sqrt(n)                                       # la raíz modera las semanas extremas

def similitud(q):
    q = q.reshape(len(deps), -1)
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    return q @ q.T                                                            # coseno entre series semanales

obs_d, B2 = similitud(cd), 5000
nulas = np.zeros((B2, len(deps), len(deps)), dtype=np.float32)
for b in range(B2):
    orden = rng.permuted(np.tile(np.arange(7), (len(deps), 1)), axis=1)
    nulas[b] = similitud(cd[np.arange(len(deps))[:, None], orden])
pd_ = ((nulas >= obs_d).sum(axis=0) + 1) / (B2 + 1)
z = (obs_d - nulas.mean(axis=0)) / (nulas.std(axis=0) + 1e-9)

i2, j2 = np.triu_indices(len(deps), 1)
q2 = false_discovery_control(pd_[i2, j2])
H = nx.Graph()
H.add_nodes_from(deps)
H.add_weighted_edges_from((deps[a], deps[b], z[a, b]) for a, b, q in zip(i2, j2, q2) if q < 0.10)
print(f"{len(deps)} departamentos, {len(i2)} pares · conexiones con q < 0,10: {H.number_of_edges()}")

centro = mun.dissolve("departamento").geometry.representative_point()
km = np.array([centro[deps[a]].distance(centro[deps[b]]) / 1000 for a, b in zip(i2, j2)])
print(f"Distancia mediana: conectados = {np.median(km[q2 < 0.10]):.0f} km · todos los pares = {np.median(km):.0f} km")

coms = sorted(nx.community.louvain_communities(H, seed=0), key=len, reverse=True)
color = {n: plt.cm.tab10(k) if len(c) > 1 else "#bbbbbb" for k, c in enumerate(coms) for n in c}
fig, ax = plt.subplots(figsize=(7, 7.5))
mun.dissolve("departamento").plot(ax=ax, color="#f2f2f2", ec="white", lw=0.8)
xy_d = {d: (centro[d].x, centro[d].y) for d in deps}
nx.draw_networkx_edges(H, xy_d, ax=ax, alpha=0.5, width=[0.4 * H[a][b]["weight"] for a, b in H.edges()], edge_color="#555")
nx.draw_networkx_nodes(H, xy_d, ax=ax, node_size=[50 + 35 * H.degree(d) for d in H], node_color=[color[d] for d in H], linewidths=0.5, edgecolors="k")
nx.draw_networkx_labels(H, {d: (x, y + 28000) for d, (x, y) in xy_d.items()}, ax=ax, font_size=7.5)
ax.set(title="Departamentos que se inundan en las mismas semanas", xlim=(4.3e6, 5.5e6), ylim=(1.5e6, 2.95e6))
ax.axis("off")
plt.show()
print("Comunidades:", [sorted(c) for c in coms if len(c) > 1])
print("Más conexiones:", dict(sorted(H.degree(), key=lambda x: -x[1])[:5]))
""")

nb.md(r"""
Ahora sí hay conexiones que resisten la corrección: 77 de 300 pares. La red tiene sentido geográfico: los departamentos conectados están más cerca que el promedio (283 km frente a 463 km) y las comunidades separan el **Caribe y los Santanderes** de la **región Andina**, con un grupo pequeño en el piedemonte del **suroriente**. Chocó queda solo: allí llueve casi todo el año y no hay una temporada que compartir.

También hay rarezas, como Nariño dentro del grupo del Caribe. No hay que inventarle una explicación: con 300 pruebas y un 10 % de falsos positivos admitido, se esperan unas ocho conexiones espurias entre las 77. Las aristas son **asociaciones** en el tiempo, no causas: dos departamentos se inundan a la vez porque comparten el clima, no porque uno inunde al otro.

## 6. ¿Los vecinos se parecen?

La **asortatividad** mide si los nodos conectados tienen valores parecidos: es la correlación entre el valor en un extremo y otro de cada arista. Volvemos a la red de vecindad y la calculamos para la proporción de reportes de cada tipo de evento. La referencia es la misma cuenta después de repartir los valores al azar entre los municipios:
""")

nb.code(r"""
tipos = ["INCENDIO FORESTAL", "MOVIMIENTO EN MASA", "INUNDACION", "VENDAVAL", "CRECIENTE SUBITA", "INCENDIO ESTRUCTURAL"]
ee = e[e["divipola"].isin(list(G))]
n_rep = ee.groupby("divipola").size()
prop = pd.crosstab(ee["divipola"], ee["evento"])[tipos].div(n_rep, axis=0)[n_rep >= 15]
g = G.subgraph(prop.index)
u, v = map(list, zip(*g.edges()))
def asortatividad(s):
    a, b = s[u].to_numpy(), s[v].to_numpy()
    return np.corrcoef(np.r_[a, b], np.r_[b, a])[0, 1]
filas = {}
for tipo in tipos:
    nula = [asortatividad(pd.Series(rng.permutation(prop[tipo]), index=prop.index)) for _ in range(200)]
    filas[tipo.capitalize()] = {"asortatividad": asortatividad(prop[tipo]), "máximo en 200 repartos al azar": max(nula)}
pd.DataFrame(filas).T.sort_values("asortatividad", ascending=False).round(2)
""")

nb.md(r"""
Todos los tipos de emergencia muestran asortatividad positiva, muy por encima de lo que produce el azar. Los movimientos en masa (relieve) y los incendios forestales (clima y vegetación) son los más regionales; las crecientes súbitas y los incendios estructurales, los más locales.

Esto tiene una consecuencia para **todos** los cuadernos anteriores: los municipios vecinos no son observaciones independientes. Si una validación cruzada pone a un municipio en entrenamiento y a su vecino en prueba, el modelo hace trampa con el espacio igual que antes la hacía con el tiempo. La solución es análoga: validar por **bloques espaciales**, por ejemplo por departamentos.

:::{note} De aquí a las redes neuronales sobre grafos
Si los vecinos se parecen, el promedio de los vecinos ayuda a predecir. Una **red neuronal sobre grafos** generaliza la idea: cada capa combina las variables de un nodo con las de sus vecinos, con pesos aprendidos. El ejercicio 3 hace la versión más simple, sin red neuronal.
:::

## 7. Ejercicios
""")

nb.ejercicio(1, r"""
¿Cuál es el camino más corto, en municipios, entre Riohacha (`44001`) e Ipiales (`52356`)? Use `nx.shortest_path` e imprima los nombres. ¿Es el único?
""")
nb.solucion(r"""
camino = nx.shortest_path(G, "44001", "52356")
print(len(camino) - 1, "pasos:", " → ".join(mun.loc[camino, "nombre"]))
print("Caminos igual de cortos:", sum(1 for _ in nx.all_shortest_paths(G, "44001", "52356")))
""")

nb.ejercicio(2, r"""
Repita la comparación observado/esperado de la sección 5 con los **movimientos en masa**. ¿La sincronía entre vecinos es mayor o menor que la de las inundaciones?
""")
nb.solucion(r"""
def razon_por_distancia(evento, B=200):
    d = e[(e["evento"] == evento) & e["divipola"].isin(list(G))].copy()
    d["s"], d["a"] = d["fecha"].dt.day_of_year.sub(1).floordiv(7).clip(upper=51), d["fecha"].dt.year - 2019
    d = d.drop_duplicates(["divipola", "a", "s"])
    c = d["divipola"].value_counts()
    ns = sorted(c[c >= 5].index)
    d = d[d["divipola"].isin(ns)]
    q = np.zeros((len(ns), 7, 52), dtype=np.float32)
    q[d["divipola"].map({n: k for k, n in enumerate(ns)}), d["a"], d["s"]] = 1
    obs = q.reshape(len(ns), -1) @ q.reshape(len(ns), -1).T
    esp = np.zeros_like(obs)
    for _ in range(B):
        o = rng.permuted(np.tile(np.arange(7), (len(ns), 1)), axis=1)
        N = q[np.arange(len(ns))[:, None], o].reshape(len(ns), -1)
        esp += N @ N.T / B
    c = mun.loc[ns].geometry.centroid
    a, b = np.triu_indices(len(ns), 1)
    km = np.hypot(c.x.to_numpy()[a] - c.x.to_numpy()[b], c.y.to_numpy()[a] - c.y.to_numpy()[b]) / 1000
    x = pd.DataFrame({"o": obs[a, b], "e": esp[a, b], "tramo": pd.cut(km, [0, 50, 100, 200, 400, 2000])})
    s = x.groupby("tramo", observed=True).sum()
    return s["o"] / s["e"]

pd.DataFrame({ev.capitalize(): razon_por_distancia(ev) for ev in ["INUNDACION", "MOVIMIENTO EN MASA"]}).round(2)
""")

nb.ejercicio(3, r"""
Suponga que no conoce la proporción de incendios forestales de un municipio. Prediga con (a) la media nacional y (b) el promedio de sus vecinos en la red. Compare el error absoluto medio de ambas.
""")
nb.solucion(r"""
y = prop["INCENDIO FORESTAL"]
con_vecinos = [n for n in g if g.degree(n) > 0]
vecinos = pd.Series({n: y[list(g.neighbors(n))].mean() for n in con_vecinos})
print(f"Error con la media nacional:      {(y[con_vecinos] - y.mean()).abs().mean():.3f}")
print(f"Error con el promedio de vecinos: {(y[con_vecinos] - vecinos).abs().mean():.3f}")
# El promedio de vecinos reduce el error en cerca de un tercio. Es, en esencia, una capa de red neuronal sobre
# grafos sin pesos aprendidos.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| matriz de adyacencia | 1 si hay conexión; casi siempre dispersa | `nx.to_scipy_sparse_array` |
| red espacial | mucho agrupamiento y caminos largos | `average_clustering`, `average_shortest_path_length` |
| intermediación | por dónde pasan los caminos más cortos | `betweenness_centrality` |
| vector propio | importante si sus vecinos lo son; cuidado con la localización | `eigenvector_centrality` |
| modularidad | aristas internas frente a las esperadas según los grados | `modularity` |
| Louvain | comunidades por maximización voraz de la modularidad | `louvain_communities` |
| modelo nulo | conserva lo que no interesa, destruye lo que se mide | barajar los años |
| comparaciones múltiples | miles de pruebas producen conexiones falsas | `false_discovery_control` |
| asortatividad | ¿se parecen los nodos conectados? | correlación sobre las aristas |

En el siguiente cuaderno, [Series de tiempo](06-series-tiempo.ipynb), la dependencia deja de ser entre lugares y pasa a ser entre un mes y los anteriores.

## Fuentes

- Newman, M. (2018). *Networks* (2.ª ed.). Oxford University Press.
- Barabási, A.-L. (2016). *Network Science*. Cambridge University Press. <https://networksciencebook.com/>
- Blondel, V. D., Guillaume, J.-L., Lambiotte, R. y Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics*, P10008. <https://doi.org/10.1088/1742-5468/2008/10/P10008>
- Benjamini, Y. y Hochberg, Y. (1995). Controlling the false discovery rate. *Journal of the Royal Statistical Society B*, 57(1), 289–300. <https://doi.org/10.1111/j.2517-6161.1995.tb02031.x>
- Hagberg, A., Schult, D. y Swart, P. (2008). Exploring network structure, dynamics, and function using NetworkX. *SciPy 2008*. <https://networkx.org/>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`) y Marco Geoestadístico Nacional 2020, vía geoBoundaries.
""")

if __name__ == "__main__":
    guardar(nb)
