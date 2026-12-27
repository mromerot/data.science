from comun import Cuaderno, guardar, interactivo, CARGAR_UNGRD

nb = Cuaderno("aprendizaje/04-no-supervisado.ipynb", "Aprendizaje no supervisado")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- distinguir el aprendizaje **no supervisado** del supervisado y explicar por qué es más difícil evaluarlo;
- reducir la dimensión de una tabla con **PCA** e interpretar la varianza explicada y las cargas;
- usar **MDS** y **t-SNE** para visualizar, sin leer en ellos lo que no dicen;
- agrupar con **k-medias**, **mezclas gaussianas**, agrupamiento **jerárquico** y **DBSCAN**;
- elegir el número de grupos con el codo, la silueta y el BIC, y comprobar la **estabilidad** de los grupos con *bootstrap*;
- presentar los grupos como lo que son: una descripción útil, no una verdad descubierta.
:::

En los cuadernos anteriores siempre hubo una columna de respuesta: cuántos reportes, qué tipo de evento. Aquí no la hay. El aprendizaje **no supervisado** busca estructura en los datos mismos: pocas dimensiones que resuman muchas variables (**reducción de dimensión**) o casos que se parecen entre sí (**agrupamiento** o *clustering*).

La falta de respuesta tiene una consecuencia incómoda: **no hay exactitud que calcular**. Todo algoritmo de agrupamiento devuelve grupos, existan o no. Por eso dedicamos una sección completa a preguntar si los grupos son estables.

**El caso.** ¿Qué perfiles de municipios hay en Colombia según su historia de emergencias? Un municipio con incendios forestales de enero a marzo necesita una preparación distinta de otro con deslizamientos todo el año. Si encontramos unos pocos perfiles, sirven para diseñar asistencia técnica por tipo de municipio en lugar de hacerlo uno por uno.
""")

nb.md(r"""
## 1. Una fila por municipio

Partimos de los reportes de 2019 a 2025 y construimos una fila por municipio con diez variables:

- la **proporción** de sus reportes que corresponde a cada uno de los seis tipos de evento más frecuentes;
- la **estacionalidad**: fracción de reportes en la temporada seca de comienzo de año (diciembre a marzo) y en la de mitad de año (junio a septiembre);
- la **frecuencia** total de reportes y las **personas afectadas por reporte**, ambas en logaritmo porque son muy asimétricas.

Usamos proporciones y no conteos: con conteos, los grupos solo separarían municipios grandes de pequeños. A cambio, una proporción calculada con tres reportes es puro ruido, así que exigimos **al menos 15 reportes** por municipio.
""")

nb.code(CARGAR_UNGRD + r"""
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore", category=FutureWarning)
e = ungrd.cargar_emergencias()
divipola = ungrd.cargar_divipola()
e = e[e["divipola"].isin(divipola["divipola"])]

TIPOS = {"INCENDIO FORESTAL": "incendio forestal", "MOVIMIENTO EN MASA": "mov. en masa", "INUNDACION": "inundación",
         "VENDAVAL": "vendaval", "CRECIENTE SUBITA": "creciente súbita", "INCENDIO ESTRUCTURAL": "incendio estructural"}
total = e.groupby("divipola").size()
X = pd.crosstab(e["divipola"], e["evento"])[list(TIPOS)].div(total, axis=0).rename(columns=TIPOS)
mes = pd.crosstab(e["divipola"], e["fecha"].dt.month).div(total, axis=0)
X["dic–mar"] = mes[[12, 1, 2, 3]].sum(axis=1)
X["jun–sep"] = mes[[6, 7, 8, 9]].sum(axis=1)
X["log reportes"] = np.log1p(total)
X["log personas/reporte"] = np.log1p(e["personas"].fillna(0).groupby(e["divipola"]).sum() / total)

X = X[total >= 15]
print(f"Municipios con reportes: {len(total):,} de {len(divipola):,} · con 15 o más: {len(X)}")
X.describe().loc[["mean", "std", "min", "max"]].T.round(2)
""")

nb.md(r"""
:::{warning} Ya hay una decisión con consecuencias
El umbral de 15 reportes deja por fuera cerca de un tercio de los municipios. No son municipios sin riesgo: muchos son pequeños o apartados y **reportan poco**. Cualquier conclusión vale solo para los municipios incluidos. Volveremos al subregistro en el cuaderno 10.
:::

## 2. Escalar antes de medir distancias

Casi todos los métodos de este cuaderno se basan en distancias. Las proporciones van de 0 a 1 y el logaritmo de personas llega a valores mucho mayores: sin escalar, la distancia entre dos municipios dependería casi solo de las últimas columnas. Estandarizamos para que cada variable tenga media 0 y desviación 1, como en [Fundamentos 07](../fundamentos/07-preprocesamiento-datos.ipynb).
""")

nb.code(r"""
from sklearn.preprocessing import StandardScaler

Z = pd.DataFrame(StandardScaler().fit_transform(X), index=X.index, columns=X.columns)
aporte = pd.DataFrame({"sin escalar": X.var() / X.var().sum(), "escalada": Z.var() / Z.var().sum()})
(aporte * 100).round(1).rename_axis("% de la varianza total")
""")

nb.md(r"""
Sin escalar, las dos variables en logaritmo concentrarían casi toda la varianza y los tipos de evento apenas contarían.

## 3. PCA: resumir con pocas direcciones

El **análisis de componentes principales** (PCA) busca la dirección en la que los datos varían más; luego, la siguiente dirección de mayor varianza que sea perpendicular a la primera, y así sucesivamente. Con los datos centrados en la matriz $Z$ ($n$ filas, $p$ columnas), esas direcciones son los vectores propios de la matriz de covarianza $S = \frac{1}{n-1} Z^\top Z$:

$$S\, v_j = \lambda_j\, v_j, \qquad \text{varianza explicada por el componente } j = \frac{\lambda_j}{\sum_k \lambda_k}.$$

La coordenada de un municipio en el componente $j$ es $z^\top v_j$, y los números de $v_j$ se llaman **cargas**: dicen cuánto pesa cada variable original. Lo calculamos a mano y con scikit-learn:
""")

nb.code(r"""
from sklearn.decomposition import PCA

valores, vectores = np.linalg.eigh(np.cov(Z.to_numpy().T))
print("A mano:      ", (valores[::-1] / valores.sum())[:4].round(3))
pca = PCA().fit(Z)
print("scikit-learn:", pca.explained_variance_ratio_[:4].round(3))

cargas = pd.DataFrame(pca.components_[:3].T, index=Z.columns, columns=["CP1", "CP2", "CP3"])
fig, ax = plt.subplots(1, 2, figsize=(11, 4), width_ratios=[1, 1.3])
acum = pca.explained_variance_ratio_.cumsum()
ax[0].bar(range(1, 11), pca.explained_variance_ratio_, color="#9ecae1", label="cada componente")
ax[0].plot(range(1, 11), acum, "o-", color="#08519c", label="acumulada")
ax[0].set(xlabel="componente", ylabel="varianza explicada", title="¿Cuántos componentes hacen falta?")
ax[0].legend(fontsize=8)
im = ax[1].imshow(cargas.T, cmap="RdBu_r", vmin=-0.7, vmax=0.7, aspect="auto")
ax[1].set_xticks(range(10), cargas.index, rotation=40, ha="right", fontsize=8)
ax[1].set_yticks(range(3), cargas.columns)
for i in range(3):
    for j in range(10):
        ax[1].text(j, i, f"{cargas.iloc[j, i]:.2f}", ha="center", va="center", fontsize=7)
ax[1].set_title("Cargas de los tres primeros componentes")
fig.tight_layout()
plt.show()
print(f"Varianza acumulada: 2 componentes = {acum[1]:.0%} · 4 = {acum[3]:.0%} · 6 = {acum[5]:.0%}")
""")

nb.md(r"""
Dos componentes resumen cerca de la mitad de la varianza y seis, casi el 90 %. Con las cargas se les puede poner nombre:

- **CP1, incendio de temporada seca frente a lo demás.** A un lado, los municipios con muchos incendios forestales y reportes concentrados entre diciembre y marzo; al otro, los de vendavales, inundaciones y emergencias de mitad de año.
- **CP2, ladera frente a planicie.** A un lado, los movimientos en masa; al otro, las inundaciones, que son las que más personas afectan por reporte.
- **CP3, actividad urbana.** Muchos reportes en total y una proporción alta de incendios estructurales.

El signo de un componente es arbitrario: si se multiplican todas sus cargas por −1, describe lo mismo. Lo que importa es qué variables quedan en lados opuestos.
""")

nb.code(r"""
P = pca.transform(Z)
fig, ax = plt.subplots(figsize=(7, 5))
sc = ax.scatter(P[:, 0], P[:, 1], c=X["incendio forestal"], cmap="YlOrRd", s=14, lw=0.2, ec="k")
for var in cargas.index:
    ax.annotate("", xy=(cargas.loc[var, "CP1"] * 6, cargas.loc[var, "CP2"] * 6), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="#2c3e50", lw=1))
    ax.text(cargas.loc[var, "CP1"] * 6.6, cargas.loc[var, "CP2"] * 6.6, var, fontsize=7.5, ha="center", color="#2c3e50")
fig.colorbar(sc, label="proporción de incendios forestales")
ax.set(xlabel="CP1", ylabel="CP2", title="Municipios en los dos primeros componentes")
fig.tight_layout()
plt.show()
""")

nb.md(r"""
La figura ya anticipa algo: hay una nube **continua**, no islas separadas. Los perfiles, si los hay, se pasarán gradualmente de uno a otro.

## 4. MDS y t-SNE: mapas para mirar

PCA es una proyección lineal. Otros métodos buscan un mapa en dos dimensiones con otro criterio:

- **MDS** (escalamiento multidimensional) coloca los puntos de modo que las **distancias** del mapa se parezcan a las originales.
- **t-SNE** solo intenta conservar los **vecinos cercanos**: convierte distancias en probabilidades de ser vecinos y acomoda los puntos para reproducirlas. Su parámetro principal, la *perplejidad*, es más o menos el número de vecinos que considera.
""")

nb.code(r"""
from sklearn.manifold import MDS, TSNE

mapas = {"MDS": MDS(n_components=2, random_state=0, n_init=1, init="random", normalized_stress="auto").fit_transform(Z)}
for perp in [5, 30, 100]:
    mapas[f"t-SNE, perplejidad {perp}"] = TSNE(perplexity=perp, random_state=0, init="pca").fit_transform(Z)

fig, ax = plt.subplots(1, 4, figsize=(14, 3.7))
for a, (nombre, M) in zip(ax, mapas.items()):
    a.scatter(M[:, 0], M[:, 1], c=X["incendio forestal"], cmap="YlOrRd", s=8, lw=0.1, ec="k")
    a.set(title=nombre, xticks=[], yticks=[])
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Los tres mapas de t-SNE salen de los **mismos** datos. Con perplejidad 5 aparecen hilos y grumos pequeños por todas partes; con 100, unas pocas masas grandes. Por eso:

:::{warning} Lo que t-SNE no dice
- El **tamaño** de un grupo en el mapa no significa nada.
- La **distancia entre grupos** tampoco.
- Los grumos pueden aparecer incluso en datos sin ninguna estructura.

Use t-SNE para explorar y para mostrar, nunca para concluir cuántos grupos hay. Y no agrupe sobre las coordenadas de t-SNE: agrupe sobre los datos escalados (o sobre los componentes principales).
:::

## 5. k-medias

**k-medias** reparte los casos en $k$ grupos para minimizar la **inercia**, la suma de distancias al cuadrado de cada punto al centro de su grupo:

$$\min_{C_1,\dots,C_k} \sum_{j=1}^{k} \sum_{i \in C_j} \lVert z_i - \mu_j \rVert^2.$$

El algoritmo alterna dos pasos: asignar cada punto al centro más cercano y mover cada centro al promedio de sus puntos. Cada paso baja la inercia, así que siempre termina, aunque puede quedar en un óptimo local.
""")

interactivo(nb, "kmedias")

nb.md(r"""
El algoritmo en pocas líneas:
""")

nb.code(r"""
from sklearn.cluster import KMeans

def k_medias(A, k, rng, pasos=100):
    centros = A[rng.choice(len(A), k, replace=False)]
    for _ in range(pasos):
        grupo = ((A[:, None, :] - centros[None]) ** 2).sum(axis=2).argmin(axis=1)      # 1. asignar
        nuevos = np.array([A[grupo == j].mean(axis=0) if (grupo == j).any() else centros[j] for j in range(k)])   # 2. mover
        if np.allclose(nuevos, centros):
            break
        centros = nuevos
    return grupo, ((A - centros[grupo]) ** 2).sum()

A = Z.to_numpy()
inercias = [k_medias(A, 6, np.random.default_rng(s))[1] for s in range(20)]
print(f"Nuestro k-medias, 20 inicios al azar: inercia entre {min(inercias):,.0f} y {max(inercias):,.0f}")
print(f"scikit-learn (n_init=20):             {KMeans(6, n_init=20, random_state=0).fit(A).inertia_:,.0f}")
""")

nb.md(r"""
El resultado depende de los centros iniciales. La solución práctica es la de scikit-learn: escoger centros iniciales alejados entre sí (*k-means++*) y repetir varias veces (`n_init`), quedándose con la menor inercia.

## 6. ¿Cuántos grupos?

La inercia siempre baja al aumentar $k$, así que no sirve por sí sola. Hay tres ayudas habituales:

- **Codo**: el $k$ a partir del cual la inercia deja de bajar rápido. Es subjetivo.
- **Silueta**: para cada caso, $s = \frac{b - a}{\max(a, b)}$, donde $a$ es la distancia media a los de su grupo y $b$ la distancia media a los del grupo vecino más cercano. Va de −1 a 1; cerca de 0 significa que el caso está en la frontera.
- **BIC**: si se usa un modelo de probabilidad, como la **mezcla gaussiana**, se puede penalizar la verosimilitud por el número de parámetros (cuaderno 01). Menor es mejor.

La **mezcla gaussiana** supone que los datos provienen de $k$ distribuciones normales. A diferencia de k-medias, admite grupos alargados y da a cada caso una **probabilidad** de pertenecer a cada grupo.
""")

nb.code(r"""
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.mixture import GaussianMixture

filas = []
for k in range(2, 11):
    km = KMeans(k, n_init=20, random_state=0).fit(A)
    gm = GaussianMixture(k, covariance_type="diag", n_init=5, random_state=0, reg_covar=1e-3).fit(A)
    filas.append({"k": k, "inercia": km.inertia_, "silueta": silhouette_score(A, km.labels_), "BIC mezcla": gm.bic(A)})
eleccion = pd.DataFrame(filas).set_index("k")

fig, ax = plt.subplots(1, 3, figsize=(12, 3.3))
for a, col in zip(ax, eleccion.columns):
    a.plot(eleccion.index, eleccion[col], "o-", color="#08519c")
    a.set(xlabel="k", title=col)
fig.tight_layout()
plt.show()
eleccion.round(3)
""")

nb.md(r"""
Las tres ayudas no coinciden, y eso es lo normal:

- la inercia baja sin un codo claro;
- la silueta es máxima en $k = 6$, pero vale 0,24: es **baja**. Confirma lo que mostraba el PCA: los grupos se tocan;
- el BIC sigue bajando hasta $k = 10$. Con una nube continua que no es gaussiana, la mezcla siempre encuentra útil agregar otra campana para aproximar la forma. No está contando grupos.

Tomamos $k = 6$ como candidato y lo ponemos a prueba.

## 7. ¿Son estables los grupos?

Si los grupos describen algo real, deberían aparecer también con una muestra un poco distinta. Lo comprobamos con *bootstrap*: remuestreamos los municipios, volvemos a agrupar, asignamos **todos** los municipios a los nuevos centros y comparamos con los grupos originales.

Para comparar dos agrupamientos usamos el **índice de Rand ajustado** (ARI): mide en cuántos pares de municipios coinciden ambos («juntos» o «separados»), corregido por el azar. Vale 1 si son idénticos y cerca de 0 si coinciden solo por casualidad. Como control, hacemos lo mismo con datos **sin estructura**, en los que cada columna se desordena por separado.
""")

nb.code(r"""
def estabilidad(A, k, B=30):
    base = KMeans(k, n_init=10, random_state=0).fit_predict(A)
    rng = np.random.default_rng(0)
    ari = []
    for b in range(B):
        i = rng.integers(0, len(A), len(A))
        ari.append(adjusted_rand_score(base, KMeans(k, n_init=10, random_state=b).fit(A[i]).predict(A)))
    return np.mean(ari), silhouette_score(A, base)

rng = np.random.default_rng(1)
azar = np.column_stack([rng.permutation(A[:, j]) for j in range(A.shape[1])])
filas = []
for k in range(2, 9):
    (ari, s), (ari0, s0) = estabilidad(A, k), estabilidad(azar, k)
    filas.append({"k": k, "ARI datos": ari, "ARI desordenados": ari0, "silueta datos": s, "silueta desordenados": s0})
pd.DataFrame(filas).set_index("k").round(2)
""")

nb.md(r"""
Los datos tienen más estructura que el azar: la silueta es más o menos el doble de la de los datos desordenados y los grupos reaparecen al remuestrear, con un ARI cercano a 0,9 entre $k = 3$ y $k = 6$. De $k = 7$ en adelante la estabilidad cae. Es un segundo argumento, independiente de la silueta, para no pasar de seis.

Estable no quiere decir bien separado. Los grupos son **repetibles**, pero sus fronteras cortan una nube continua.

## 8. Leer los grupos

Un grupo sin nombre no sirve. Miramos el promedio de cada variable **en sus unidades originales** y después el mapa.
""")

nb.code(r"""
K = 6
km = KMeans(K, n_init=50, random_state=0).fit(A)
orden = pd.Series(km.labels_).value_counts().index                          # grupo 1 = el más numeroso
grupo = pd.Series(km.labels_, index=X.index).map({g: i + 1 for i, g in enumerate(orden)}).rename("grupo")

perfil = X.drop(columns=["log reportes", "log personas/reporte"]).groupby(grupo).mean()
perfil["reportes (mediana)"] = total[X.index].groupby(grupo).median()
perfil["personas/reporte (mediana)"] = np.expm1(X["log personas/reporte"]).groupby(grupo).median()
perfil.insert(0, "municipios", grupo.value_counts().sort_index())
info = divipola.set_index("divipola")
for g in range(1, K + 1):
    dep = info.loc[grupo.index[grupo == g], "departamento_dane"].str.title().value_counts().head(4)
    print(f"Grupo {g}: " + ", ".join(f"{d} ({n})" for d, n in dep.items()))
perfil.round(2).T
""")

nb.code(r"""
mapa = ungrd.cargar_municipios().merge(grupo.reset_index(), on="divipola", how="left")
colores = ["#d95f02", "#7570b3", "#1b9e77", "#e7298a", "#e6ab02", "#386cb0"]
fig, ax = plt.subplots(figsize=(7, 8))
mapa[mapa["grupo"].isna()].plot(ax=ax, color="#e5e5e5", lw=0)
for g in range(1, K + 1):
    mapa[mapa["grupo"] == g].plot(ax=ax, color=colores[g - 1], lw=0)
    ax.scatter([], [], c=colores[g - 1], marker="s", label=f"grupo {g}")
ax.scatter([], [], c="#e5e5e5", marker="s", label="menos de 15 reportes")
ax.set(xlim=(-79.3, -66.7), ylim=(-4.4, 12.7), title="Perfiles de municipios por su historia de emergencias")
ax.legend(fontsize=8, loc="lower left")
ax.axis("off")
plt.show()
""")

nb.md(r"""
Los perfiles se pueden nombrar, y el mapa tiene sentido aunque el algoritmo **nunca vio las coordenadas**:

| Grupo | Nombre propuesto | Rasgo principal | Dónde |
| --- | --- | --- | --- |
| 1 | Incendios de comienzo de año | 69 % incendios forestales; 65 % de los reportes entre diciembre y marzo | Orinoquia, Boyacá, Cesar |
| 2 | Ladera andina | 38 % movimientos en masa | Antioquia, Cundinamarca, Norte de Santander, Cauca |
| 3 | Incendios de mitad de año | 65 % incendios forestales; 53 % de los reportes entre junio y septiembre | Tolima, Nariño, Huila |
| 4 | Inundación | 38 % inundaciones y, de lejos, el mayor número de personas por reporte | Pacífico, La Mojana y bajo Magdalena |
| 5 | Urbano | 24 % incendios estructurales | capitales y municipios densos |
| 6 | Crecientes súbitas | 23 % crecientes súbitas | piedemonte del Meta y Santander |

Los grupos 1 y 3 tienen casi la misma proporción de incendios y se diferencian en la **época**: el calendario de preparación no puede ser el mismo en Boyacá que en el Tolima. Esa es la clase de hallazgo útil que entrega un buen agrupamiento. También es una descripción de los **reportes**, no del riesgo: refleja qué se reporta y quién lo reporta.

## 9. Agrupamiento jerárquico

El agrupamiento **jerárquico** aglomerativo no exige fijar $k$ de antemano. Empieza con cada caso en su propio grupo y une una y otra vez los dos grupos más parecidos. El criterio de **Ward** une los que menos aumentan la inercia. El resultado es un árbol, el **dendrograma**, que se corta a la altura que se quiera. Para que se pueda leer, lo aplicamos a los **departamentos**, con el promedio de sus municipios:
""")

nb.code(r"""
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster

dep = info.loc[X.index, "departamento_dane"].str.title()
cuantos = dep.value_counts()
Zd = Z.groupby(dep).mean().loc[lambda t: cuantos[t.index] >= 3]
fig, ax = plt.subplots(figsize=(10, 4.2))
dendrogram(linkage(Zd, method="ward"), labels=Zd.index.to_list(), leaf_rotation=60, leaf_font_size=8, ax=ax)
ax.set(ylabel="distancia de Ward", title="Departamentos con al menos 3 municipios incluidos")
fig.tight_layout()
plt.show()

ward = fcluster(linkage(A, method="ward"), K, criterion="maxclust")
mezcla = GaussianMixture(K, covariance_type="diag", n_init=10, random_state=0, reg_covar=1e-3).fit(A)
print(f"Acuerdo con k-medias (ARI): Ward = {adjusted_rand_score(grupo, ward):.2f} · "
      f"mezcla gaussiana = {adjusted_rand_score(grupo, mezcla.predict(A)):.2f}")
print(f"Municipios con probabilidad máxima < 0,8 en la mezcla: {(mezcla.predict_proba(A).max(axis=1) < 0.8).mean():.0%}")
""")

nb.md(r"""
El dendrograma separa primero el Caribe, la Orinoquia y Boyacá de los departamentos andinos. Después aparecen parejas que cualquiera reconocería: Bolívar y Córdoba, Caldas y Quindío, Magdalena y Vichada por sus incendios de comienzo de año. Chocó, Putumayo y Sucre quedan juntos por las inundaciones, aunque están lejos entre sí.

Con los municipios, Ward y la mezcla gaussiana coinciden con k-medias solo en parte (ARI de 0,65). Los tres métodos encuentran los perfiles principales y discrepan en los municipios de frontera. Si una decisión depende de a qué grupo pertenece **un** municipio en particular, conviene mirar sus variables, no su etiqueta.

## 10. DBSCAN: grupos por densidad

**DBSCAN** parte de otra idea: un grupo es una zona **densa** rodeada de zonas vacías. Tiene dos parámetros, el radio `eps` y el mínimo de vecinos `min_samples`. No pide el número de grupos, encuentra formas arbitrarias y marca como **ruido** los puntos aislados.

En diez dimensiones y con una nube continua como la nuestra no funciona bien. Donde brilla es en el **espacio geográfico**: ¿dónde se concentran los deslizamientos? Usamos las coordenadas de las cabeceras municipales, con distancia sobre la esfera (*haversine*, en radianes) y cada municipio pesado por sus reportes:
""")

nb.code(r"""
from sklearn.cluster import DBSCAN

mm = e[e["evento"] == "MOVIMIENTO EN MASA"].groupby("divipola").size().rename("n").to_frame()
mm = mm.join(info[["latitud", "longitud", "municipio_dane", "departamento_dane"]]).dropna()
RADIO_KM, MINIMO = 20, 120
db = DBSCAN(eps=RADIO_KM / 6371, min_samples=MINIMO, metric="haversine")
mm["nucleo"] = db.fit_predict(np.radians(mm[["latitud", "longitud"]]), sample_weight=mm["n"])
resumen = mm[mm["nucleo"] >= 0].groupby("nucleo").agg(
    municipios=("n", "size"), reportes=("n", "sum"), departamentos=("departamento_dane", lambda s: ", ".join(s.str.title().value_counts().index[:3])))
print(f"En núcleos: {resumen['municipios'].sum()} municipios ({resumen['municipios'].sum() / len(mm):.0%}) con "
      f"{resumen['reportes'].sum() / mm['n'].sum():.0%} de los reportes de movimientos en masa")

fig, ax = plt.subplots(figsize=(6, 6))
ungrd.cargar_municipios().plot(ax=ax, color="#f2f2f2", ec="white", lw=0.1)
ruido = mm["nucleo"] < 0
ax.scatter(mm.loc[ruido, "longitud"], mm.loc[ruido, "latitud"], s=mm.loc[ruido, "n"], c="#bdbdbd", label="ruido")
ax.scatter(mm.loc[~ruido, "longitud"], mm.loc[~ruido, "latitud"], s=mm.loc[~ruido, "n"], c=mm.loc[~ruido, "nucleo"], cmap="tab10")
ax.set(xlim=(-79, -71), ylim=(0, 9.5), title=f"Núcleos de movimientos en masa (radio {RADIO_KM} km)", xticks=[], yticks=[], xlabel="", ylabel="")
ax.legend(fontsize=8)
plt.show()
resumen.sort_values("reportes", ascending=False)
""")

nb.md(r"""
El 18 % de los municipios con movimientos en masa reúne el 34 % de los reportes, en ocho núcleos: los alrededores de Bogotá, el Eje Cafetero (dos núcleos vecinos), Huila (dos), el área de Medellín, el límite de Nariño y Cauca, y Norte de Santander. El resto queda como ruido, que aquí no significa «sin riesgo», sino «sin la densidad exigida».

El resultado depende mucho de los dos parámetros (ejercicio 3). Además, la cabecera no es el lugar del deslizamiento, y Cundinamarca forma un núcleo en parte porque tiene muchos municipios pequeños y cercanos entre sí.

## 11. Ejercicios
""")

nb.ejercicio(1, r"""
Repita el PCA **sin escalar** (`PCA().fit(X)`). ¿Cuánta varianza explica el primer componente y qué variables lo dominan?
""")
nb.solucion(r"""
p0 = PCA().fit(X)
print(f"CP1 explica {p0.explained_variance_ratio_[0]:.0%}")
print(pd.Series(p0.components_[0], index=X.columns).round(2).sort_values(key=abs, ascending=False).head(3))
# El primer componente es casi una sola variable, la de mayor varianza: no resume nada, solo refleja las unidades.
""")

nb.ejercicio(2, r"""
¿Cambian los perfiles si el umbral es de 30 reportes en lugar de 15? Agrupe los municipios con 30 o más y calcule el ARI con los grupos originales **en los municipios comunes**.
""")
nb.solucion(r"""
X30 = X[total[X.index] >= 30]
g30 = KMeans(K, n_init=50, random_state=0).fit_predict(StandardScaler().fit_transform(X30))
print(f"{len(X30)} municipios · ARI con los grupos originales = {adjusted_rand_score(grupo[X30.index], g30):.2f}")
# Un ARI claramente menor que 1 indica que parte de los perfiles depende de una decisión del analista, no de los datos.
""")

nb.ejercicio(3, r"""
Cambie el radio de DBSCAN a 10 y a 35 km, con el mismo mínimo. ¿Cuántos núcleos aparecen y qué fracción de los reportes contienen?
""")
nb.solucion(r"""
for radio in [10, 20, 35]:
    n = DBSCAN(eps=radio / 6371, min_samples=MINIMO, metric="haversine").fit_predict(
        np.radians(mm[["latitud", "longitud"]]), sample_weight=mm["n"])
    print(f"{radio} km: {n.max() + 1} núcleos · {mm.loc[n >= 0, 'n'].sum() / mm['n'].sum():.0%} de los reportes")
# Con 10 km nada alcanza la densidad exigida; con 35 km los núcleos se funden en franjas enteras de la cordillera.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| escalar | sin escalar, la variable de mayor varianza manda | `StandardScaler` |
| PCA | direcciones de máxima varianza; las cargas dicen qué significan | `PCA` |
| t-SNE | conserva vecinos, no distancias ni tamaños: solo para mirar | `TSNE` |
| k-medias | minimiza la distancia al centro; grupos redondos | `KMeans` |
| mezcla gaussiana | grupos con forma y probabilidad de pertenencia | `GaussianMixture` |
| jerárquico | árbol de uniones que se corta donde convenga | `linkage`, `dendrogram` |
| DBSCAN | zonas densas y ruido, sin fijar $k$ | `DBSCAN` |
| silueta y BIC | ayudan a elegir $k$, no lo deciden | `silhouette_score`, `.bic()` |
| estabilidad | ¿aparecen los mismos grupos en otra muestra? | *bootstrap* y `adjusted_rand_score` |

En el siguiente cuaderno, [Redes y grafos](05-redes-grafos.ipynb), los municipios dejan de ser filas independientes: importará con quién limitan y con quién comparten emergencias.

## Fuentes

- Jolliffe, I. T. y Cadima, J. (2016). Principal component analysis: a review and recent developments. *Philosophical Transactions of the Royal Society A*, 374, 20150202. <https://doi.org/10.1098/rsta.2015.0202>
- van der Maaten, L. y Hinton, G. (2008). Visualizing data using t-SNE. *Journal of Machine Learning Research*, 9, 2579–2605. <https://www.jmlr.org/papers/v9/vandermaaten08a.html>
- Wattenberg, M., Viégas, F. y Johnson, I. (2016). How to use t-SNE effectively. *Distill*. <https://distill.pub/2016/misread-tsne/>
- Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics*, 20, 53–65. <https://doi.org/10.1016/0377-0427(87)90125-7>
- Hubert, L. y Arabie, P. (1985). Comparing partitions. *Journal of Classification*, 2, 193–218. <https://doi.org/10.1007/BF01908075>
- Ester, M., Kriegel, H.-P., Sander, J. y Xu, X. (1996). A density-based algorithm for discovering clusters in large spatial databases with noise. *KDD-96*, 226–231.
- James, G., Witten, D., Hastie, T., Tibshirani, R. y Taylor, J. (2023). *An Introduction to Statistical Learning with Applications in Python*. Springer. Cap. 12. <https://www.statlearning.com/>
- UNGRD. *Emergencias UNGRD*. datos.gov.co (`wwkg-r6te`, `rgre-6ak4`, `2343-nuqp`). DANE. *DIVIPOLA* (`gdxc-w37w`) y Marco Geoestadístico Nacional 2020, vía geoBoundaries.
""")

if __name__ == "__main__":
    guardar(nb)
