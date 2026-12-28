from comun import Cuaderno, guardar, interactivo

nb = Cuaderno("aprendizaje/07-redes-neuronales-vision.ipynb", "Redes neuronales y visión")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- explicar qué calcula una **neurona** y por qué hacen falta las funciones de **activación**;
- entrenar un **perceptrón multicapa** escrito en NumPy, con entropía cruzada, **retropropagación** y **descenso de gradiente por mini-lotes**;
- reescribirlo en **PyTorch** y reconocer las cuatro líneas del ciclo de entrenamiento;
- explicar qué detecta una **convolución** y construir una red convolucional (CNN) pequeña;
- usar **aumento de datos** y **transferencia de aprendizaje** cuando hay pocas imágenes etiquetadas;
- comprobar si un modelo de visión resiste cambios en las imágenes antes de confiar en él.
:::

En los cuadernos anteriores, las variables las construimos nosotros: rezagos, proporciones, coordenadas. En una imagen de satélite no hay columnas con nombre, solo miles de píxeles. Las redes neuronales **aprenden sus propias variables** a partir de los datos crudos, y por eso dominan la visión por computador y el lenguaje.

**El caso.** Clasificar recortes de imágenes **Sentinel-2** según su cobertura: bosque, cultivo, río, zona residencial, industrial… Saber qué hay en el terreno es un insumo básico del análisis de riesgo, porque la **exposición** se mide sobre ese mapa. Usamos EuroSAT (Helber et al., 2019): 27 000 recortes de 64 × 64 píxeles, a 10 m por píxel, en diez clases, con licencia MIT.

:::{tip} Sin GPU
Todo el cuaderno corre en CPU, porque usa pocas imágenes a propósito: ese es también el caso real más común. Ejecutarlo completo tarda unos 10 minutos o más, según el equipo; casi todo se va en entrenar las redes y en pasar las imágenes por ResNet-18. El código no usa la GPU: activarla en Colab no lo acelera.
:::
""")

nb.md(r"""
## 1. De la regresión logística a la neurona

Una **neurona** suma sus entradas con pesos, agrega un sesgo y aplica una función de **activación** $g$:

$$a = g(w_1 x_1 + \dots + w_p x_p + b) = g(w^\top x + b).$$

Con $g$ = sigmoide es exactamente la regresión logística del cuaderno [02](02-clasificacion.ipynb). Una **capa** son muchas neuronas en paralelo, y una **red**, varias capas en cadena. La activación es indispensable: sin ella, encadenar capas lineales da otra función lineal. La más usada es **ReLU**, $g(z) = \max(0, z)$.

Un problema de juguete muestra lo que se gana. Dos medias lunas entrelazadas no se pueden separar con una recta:
""")

nb.code(r"""
import contextlib
import io
import warnings
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression

warnings.filterwarnings("ignore", category=FutureWarning)
X, y = make_moons(600, noise=0.2, random_state=0)
Xtr, ytr, Xte, yte = X[:400], y[:400], X[400:], y[400:]
print(f"Regresión logística: exactitud en prueba = {LogisticRegression().fit(Xtr, ytr).score(Xte, yte):.3f}")
""")

nb.md(r"""
## 2. Una red en NumPy

Nuestra red tiene una capa oculta de 16 neuronas ReLU y una salida sigmoide. Entrenarla es buscar los pesos que minimizan la **entropía cruzada** (la misma verosimilitud de la logística):

$$L = -\frac{1}{n}\sum_i \left[ y_i \log \hat p_i + (1 - y_i) \log(1 - \hat p_i) \right].$$

No hay fórmula cerrada. Se usa el **descenso de gradiente**: calcular hacia dónde crece el error y dar un paso pequeño en sentido contrario, $w \leftarrow w - \eta\, \nabla_w L$, donde $\eta$ es la **tasa de aprendizaje**.
""")

interactivo(nb, "descenso")

nb.md(r"""
El gradiente se obtiene con la **retropropagación**, que es la regla de la cadena aplicada desde la salida hacia la entrada. Para la sigmoide con entropía cruzada, el primer paso queda muy simple: $\partial L / \partial z = \hat p - y$.
""")

nb.code(r"""
def sigmoide(z):
    return 1 / (1 + np.exp(-z))

def iniciar(p, h, rng):
    return {"W1": rng.normal(0, np.sqrt(2 / p), (p, h)), "b1": np.zeros(h), "W2": rng.normal(0, np.sqrt(1 / h), (h, 1)), "b2": np.zeros(1)}

def adelante(P, X):
    z1 = X @ P["W1"] + P["b1"]
    a1 = np.maximum(0, z1)                                             # ReLU
    return z1, a1, sigmoide(a1 @ P["W2"] + P["b2"])[:, 0]

def perdida(P, X, y):
    p = adelante(P, X)[2].clip(1e-9, 1 - 1e-9)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

def gradiente(P, X, y):
    z1, a1, p = adelante(P, X)
    d2 = (p - y)[:, None] / len(y)                                     # error en la salida
    d1 = (d2 @ P["W2"].T) * (z1 > 0)                                   # error que llega a la capa oculta
    return {"W2": a1.T @ d2, "b2": d2.sum(axis=0), "W1": X.T @ d1, "b1": d1.sum(axis=0)}

# Comprobación: el gradiente analítico debe coincidir con uno numérico
P = iniciar(2, 16, np.random.default_rng(0))
h, Q = 1e-6, {k: v.copy() for k, v in P.items()}
Q["W1"][0, 3] += h
print(f"Gradiente de un peso: numérico = {(perdida(Q, Xtr, ytr) - perdida(P, Xtr, ytr)) / h:.6f} · "
      f"retropropagación = {gradiente(P, Xtr, ytr)['W1'][0, 3]:.6f}")
""")

nb.md(r"""
Comparar con el gradiente numérico es la forma de saber que la retropropagación está bien escrita. Ahora, a entrenar. En cada paso usamos un **mini-lote** de 32 casos y no los 400: el gradiente es más ruidoso, pero mucho más barato, y se dan muchos más pasos. Una pasada completa por los datos se llama **época**.
""")

nb.code(r"""
def entrenar(X, y, tasa, epocas=200, lote=32, h=16, semilla=0):
    rng = np.random.default_rng(semilla)
    P, hist = iniciar(X.shape[1], h, rng), []
    for _ in range(epocas):
        orden = rng.permutation(len(X))
        for i in range(0, len(X), lote):
            idx = orden[i:i + lote]
            G = gradiente(P, X[idx], y[idx])
            for k in P:
                P[k] -= tasa * G[k]
        hist.append(perdida(P, X, y))
    return P, hist

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
for tasa in [0.001, 0.05, 0.5, 8]:
    P_t, hist = entrenar(Xtr, ytr, tasa)
    ax[0].plot(hist, label=f"tasa = {tasa}")
ax[0].set(xlabel="época", ylabel="entropía cruzada", title="La tasa de aprendizaje", ylim=(0, 1))
ax[0].legend(fontsize=8)

P, _ = entrenar(Xtr, ytr, 0.5)
gx, gy = np.meshgrid(np.linspace(-1.8, 2.8, 200), np.linspace(-1.3, 1.8, 200))
ax[1].contourf(gx, gy, adelante(P, np.c_[gx.ravel(), gy.ravel()])[2].reshape(gx.shape), levels=20, cmap="RdBu_r", alpha=0.6)
ax[1].scatter(*Xte.T, c=yte, cmap="RdBu_r", s=12, ec="k", lw=0.3)
ax[1].set_title("Probabilidad que asigna la red (puntos de prueba)")
fig.tight_layout()
plt.show()
print(f"Red de 16 neuronas en NumPy: exactitud en prueba = {((adelante(P, Xte)[2] > 0.5) == yte).mean():.3f}")
""")

nb.md(r"""
La red pasa de 0,895 (la recta) a 0,955, con una frontera que se dobla siguiendo las dos lunas. A la izquierda, el papel de la tasa de aprendizaje:

- con 0,001 avanza tan despacio que 200 épocas no bastan;
- con 0,05 mejora, pero sigue lejos de terminar;
- con 0,5 converge;
- con 8, cada paso se pasa de largo: el error salta y nunca se estabiliza.

## 3. Lo mismo en PyTorch

Derivar gradientes a mano no escala. **PyTorch** registra las operaciones y calcula los gradientes solo (*autograd*). El ciclo de entrenamiento siempre tiene las mismas cuatro líneas: predecir, medir el error, retropropagar y dar el paso.
""")

nb.code(r"""
import torch
from torch import nn

torch.manual_seed(0)
Xt, yt = torch.tensor(Xtr, dtype=torch.float32), torch.tensor(ytr, dtype=torch.float32)
red = nn.Sequential(nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 1))
optimizador = torch.optim.SGD(red.parameters(), lr=0.5)
for epoca in range(200):
    for idx in torch.randperm(len(Xt)).split(32):
        error = nn.functional.binary_cross_entropy_with_logits(red(Xt[idx])[:, 0], yt[idx])    # 1 y 2. predecir y medir
        optimizador.zero_grad()
        error.backward()                                                                       # 3. retropropagar
        optimizador.step()                                                                     # 4. dar el paso
with torch.no_grad():
    acierto = ((red(torch.tensor(Xte, dtype=torch.float32))[:, 0] > 0).numpy() == yte).mean()
print(f"La misma red en PyTorch: exactitud en prueba = {acierto:.3f} · parámetros: {sum(p.numel() for p in red.parameters())}")
""")

nb.md(r"""
## 4. Las imágenes

Descargamos EuroSAT (unos 90 MB) y tomamos una muestra: hasta 300 imágenes por clase para entrenar y 200 por clase, distintas, para probar.
""")

nb.code(r"""
from torchvision import models, transforms
from torchvision.datasets import EuroSAT

with contextlib.redirect_stderr(io.StringIO()):                       # oculta la barra de descarga
    datos = EuroSAT("datos", download=True)
CLASES = {"AnnualCrop": "cultivo anual", "Forest": "bosque", "HerbaceousVegetation": "herbáceas", "Highway": "carretera",
          "Industrial": "industrial", "Pasture": "pasto", "PermanentCrop": "cultivo permanente", "Residential": "residencial",
          "River": "río", "SeaLake": "mar o lago"}
nombres = [CLASES[c] for c in datos.classes]
etiquetas = np.array(datos.targets)

rng = np.random.default_rng(0)
i_tr, i_te = [], []
for c in range(10):
    i = rng.permutation(np.where(etiquetas == c)[0])
    i_te.append(i[:200])
    i_tr.append(i[200:500])
i_tr, i_te = np.array(i_tr), np.concatenate(i_te)                     # i_tr: clase × 300

def cargar(indices):
    return torch.stack([transforms.functional.to_tensor(datos[i][0]) for i in indices])
I_tr, I_te = cargar(i_tr.ravel()).reshape(10, 300, 3, 64, 64), cargar(i_te)
Y_te = torch.tensor(etiquetas[i_te])
print("Entrenamiento:", tuple(I_tr.shape), "· prueba:", tuple(I_te.shape))

fig, ax = plt.subplots(3, 10, figsize=(13, 4.3))
for c in range(10):
    for f in range(3):
        ax[f, c].imshow((I_tr[c, f].permute(1, 2, 0) * 1.3).clamp(0, 1))
        ax[f, c].axis("off")
    ax[0, c].set_title(nombres[c], fontsize=9)
fig.tight_layout()
plt.show()
""")

nb.md(r"""
## 5. Qué hace una convolución

Conectar cada píxel con cada neurona es un desperdicio: un río es un río esté a la izquierda o a la derecha del recorte. Una **convolución** desliza un filtro pequeño por toda la imagen y calcula en cada posición el producto con los píxeles que cubre:

$$(I * K)_{ij} = \sum_{u, v} I_{i+u,\, j+v}\, K_{u, v}.$$

El mismo filtro se usa en todas partes (**pesos compartidos**), así que detecta su patrón en cualquier lugar y necesita muy pocos parámetros.
""")

interactivo(nb, "convolucion")

nb.md(r"""
Estos dos filtros están escritos a mano. Una CNN **aprende** los suyos:
""")

nb.code(r"""
filtros = {"bordes verticales": [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], "bordes horizontales": [[-1, -2, -1], [0, 0, 0], [1, 2, 1]]}
muestras = [(8, 1), (3, 1), (7, 0)]
fig, ax = plt.subplots(3, 3, figsize=(7.5, 7.5))
for f, (c, j) in enumerate(muestras):
    img = I_tr[c, j]
    ax[f, 0].imshow((img.permute(1, 2, 0) * 1.3).clamp(0, 1))
    ax[f, 0].set_title(nombres[c], fontsize=9)
    for k, (nombre, K) in enumerate(filtros.items(), 1):
        K = torch.tensor(K, dtype=torch.float32)[None, None]
        ax[f, k].imshow(nn.functional.conv2d(img.mean(dim=0)[None, None], K)[0, 0].abs(), cmap="magma")
        ax[f, k].set_title(nombre, fontsize=9)
for a in ax.ravel():
    a.axis("off")
fig.tight_layout()
plt.show()
densa = 64 * 64 * 3 * 32
print(f"32 neuronas conectadas a todos los píxeles: {densa:,} pesos · 32 filtros de 3 × 3 × 3: {3 * 3 * 3 * 32:,} pesos")
""")

nb.md(r"""
## 6. Una CNN pequeña, desde cero

Una CNN alterna convoluciones con **agrupaciones** (*pooling*), que reducen la resolución. Las primeras capas ven bordes y colores; las siguientes combinan esos rasgos en texturas y formas. Al final, una capa lineal asigna las clases, con la **entropía cruzada** de varias clases como pérdida.

También usamos **aumento de datos**: en cada lote, las imágenes se voltean y se rotan al azar. Vista desde un satélite, una imagen girada sigue siendo de la misma clase, así que son ejemplos nuevos gratis. (Con fotos de señales de tránsito no valdría.)
""")

nb.code(r"""
def cnn():
    capas, canales = [], 3
    for sal in [16, 32, 64]:
        capas += [nn.Conv2d(canales, sal, 3, padding=1), nn.BatchNorm2d(sal), nn.ReLU(), nn.MaxPool2d(2)]
        canales = sal
    return nn.Sequential(*capas, nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(64, 10))

def aumentar(x):
    if torch.rand(1) < 0.5: x = x.flip(-1)
    if torch.rand(1) < 0.5: x = x.flip(-2)
    return torch.rot90(x, int(torch.randint(4, (1,))), dims=(-2, -1))

def entrenar_cnn(n, aumento, pasos=1400, semilla=0):
    torch.manual_seed(semilla)
    x, t = I_tr[:, :n].reshape(-1, 3, 64, 64), torch.arange(10).repeat_interleave(n)
    red, hist = cnn(), []
    opt = torch.optim.AdamW(red.parameters(), lr=3e-3)
    plan = torch.optim.lr_scheduler.OneCycleLR(opt, 3e-3, total_steps=pasos)
    while len(hist) < pasos:
        for idx in torch.randperm(len(x)).split(32):
            if len(hist) == pasos: break
            lote = torch.stack([aumentar(v) for v in x[idx]]) if aumento else x[idx]
            error = nn.functional.cross_entropy(red(lote), t[idx])
            opt.zero_grad(); error.backward(); opt.step(); plan.step()
            hist.append(error.item())
    return red.eval()

@torch.no_grad()
def exactitud(red, x, t):
    return (torch.cat([red(b) for b in x.split(500)]).argmax(dim=1) == t).float().mean().item()

filas, redes = [], {}
for n in [20, 300]:
    for aumento in [False, True]:
        redes[n, aumento] = r = entrenar_cnn(n, aumento)
        filas.append({"imágenes por clase": n, "aumento de datos": "sí" if aumento else "no",
                      "entrenamiento": exactitud(r, I_tr[:, :n].reshape(-1, 3, 64, 64), torch.arange(10).repeat_interleave(n)),
                      "prueba": exactitud(r, I_te, Y_te)})
print(f"Parámetros de la CNN: {sum(p.numel() for p in cnn().parameters()):,}")
pd.DataFrame(filas).set_index(["imágenes por clase", "aumento de datos"]).round(3)
""")

nb.md(r"""
Con 20 imágenes por clase, la CNN **memoriza** el entrenamiento (exactitud de 1,0) y se queda en 0,76 en la prueba. Es el mismo sobreajuste del árbol sin podar. Con 300 por clase mejora mucho y la distancia entre entrenamiento y prueba casi desaparece.

El aumento de datos ayuda un poco con pocas imágenes y **no ayuda** con 300: una red tan pequeña, entrenada con un número fijo de pasos, ya no está sobreajustando, y hacerle la tarea más difícil no sirve. Las diferencias son de apenas un punto, con una sola corrida de cada modelo, así que podrían ser ruido. El aumento de datos es un remedio contra el sobreajuste, no un ingrediente que siempre mejora.

## 7. Transferencia de aprendizaje

Las primeras capas de cualquier red de visión aprenden cosas parecidas: bordes, colores, texturas. ¿Por qué aprenderlas otra vez con 3 000 imágenes? La **transferencia de aprendizaje** parte de una red ya entrenada con millones. Hay dos formas:

- **extraer características**: congelar la red, usar su penúltima capa como variables y entrenar encima un clasificador sencillo;
- **ajuste fino** (*fine-tuning*): continuar el entrenamiento de algunas o de todas las capas, con una tasa pequeña.

Usamos la primera con **ResNet-18**, entrenada con ImageNet: 1,3 millones de fotos corrientes de perros, tazas y carros. **Ninguna** es satelital. Cada imagen se convierte en 512 números, y encima va una regresión logística:
""")

nb.code(r"""
with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
    resnet = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
resnet.fc = nn.Identity()                                                # quitamos la capa de clasificación
resnet.eval()
MEDIA, DESV = torch.tensor([0.485, 0.456, 0.406])[:, None, None], torch.tensor([0.229, 0.224, 0.225])[:, None, None]

@torch.no_grad()
def caracteristicas(x):
    return torch.cat([resnet(nn.functional.interpolate((b - MEDIA) / DESV, size=128, mode="bilinear")) for b in x.split(100)]).numpy()

F_tr, F_te = caracteristicas(I_tr.reshape(-1, 3, 64, 64)).reshape(10, 300, 512), caracteristicas(I_te)

def con_resnet(n):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(C=0.01, max_iter=2000)).fit(F_tr[:, :n].reshape(-1, 512), np.repeat(range(10), n))

def con_color(n):                                                        # línea base: media y desviación de cada banda
    f = lambda x: torch.cat([x.mean(dim=(-2, -1)), x.std(dim=(-2, -1))], dim=-1).numpy()
    from sklearn.ensemble import RandomForestClassifier
    m = RandomForestClassifier(300, random_state=0, n_jobs=-1).fit(f(I_tr[:, :n].reshape(-1, 3, 64, 64)), np.repeat(range(10), n))
    return m.score(f(I_te), Y_te)

filas = []
for n in [5, 20, 100, 300]:
    filas.append({"imágenes por clase": n, "color + bosque aleatorio": con_color(n),
                  "CNN desde cero": exactitud(redes[n, True] if (n, True) in redes else entrenar_cnn(n, True), I_te, Y_te),
                  "ResNet-18 + logística": con_resnet(n).score(F_te, Y_te)})
curva = pd.DataFrame(filas).set_index("imágenes por clase")
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for col, marca in zip(curva, "s^o"):
    ax.plot(curva.index, curva[col], marker=marca, label=col)
ax.set(xscale="log", xlabel="imágenes de entrenamiento por clase", ylabel="exactitud en prueba", title="¿Cuántos datos hacen falta?")
ax.set_xticks(curva.index, curva.index)
ax.legend(fontsize=8)
fig.tight_layout()
plt.show()
curva.round(3)
""")

nb.md(r"""
La red preentrenada gana en todos los tamaños, sin haber visto jamás una imagen de satélite. La ventaja es mayor cuanto menos datos hay: con **5 imágenes por clase** (50 en total) llega a 0,70, y con 20 ya casi iguala lo que la CNN propia logra con 100. Etiquetar imágenes es caro, y esa es la razón por la que casi nadie entrena desde cero.

La línea base de color, seis números por imagen y un bosque aleatorio, también es informativa: acierta el 72 % con 300 imágenes. El color dice mucho; la forma y la textura explican el resto.

Para un caso real hay mejores puntos de partida: redes preentrenadas con **imágenes de satélite** y con todas las bandas de Sentinel-2, como las que distribuye [TorchGeo](https://torchgeo.readthedocs.io/). Aquí solo usamos rojo, verde y azul.

## 8. ¿En qué se equivoca?
""")

nb.code(r"""
from sklearn.metrics import ConfusionMatrixDisplay

modelo = con_resnet(300)
pred = modelo.predict(F_te)
fig, ax = plt.subplots(1, 2, figsize=(13, 5.2), width_ratios=[1.1, 1])
ConfusionMatrixDisplay.from_predictions(Y_te, pred, display_labels=nombres, cmap="Blues", ax=ax[0], colorbar=False, xticks_rotation=90)
ax[0].set(xlabel="predicción", ylabel="clase real", title="ResNet-18 + logística (200 por clase)")
ax[1].axis("off")
malos = np.where(pred != Y_te.numpy())[0]
for k, i in enumerate(malos[np.linspace(0, len(malos) - 1, 12).astype(int)]):
    a = ax[1].inset_axes([0.25 * (k % 4), 0.70 - 0.35 * (k // 4), 0.23, 0.21])
    a.imshow((I_te[i].permute(1, 2, 0) * 1.3).clamp(0, 1)); a.axis("off")
    a.set_title(f"{nombres[Y_te[i]]}\n→ {nombres[pred[i]]}", fontsize=7)
fig.tight_layout()
plt.show()
""")

nb.md(r"""
Los errores tienen sentido. La confusión principal es **río con carretera** (34 casos entre las dos direcciones): ambos son franjas alargadas que cruzan el recorte. Le siguen industrial con residencial y los distintos tipos de vegetación. Algunas imágenes las dudaría también una persona, porque un recorte con un río y un cultivo tiene una sola etiqueta.

Para el análisis de exposición no todos los errores cuestan lo mismo. Confundir pasto con herbáceas importa poco; perder una zona residencial, mucho. El ejercicio 3 mira el problema así.

## 9. ¿Y si las imágenes cambian?

Un modelo entrenado con Europa en días despejados se usará en Colombia, con bruma, otra luz y otros cultivos. No tenemos aquí recortes colombianos etiquetados, pero sí podemos simular cambios sencillos en las imágenes de **prueba**, sin volver a entrenar:
""")

nb.code(r"""
torch.manual_seed(0)
cambios = {
    "original": lambda x: x,
    "más oscura (× 0,6)": lambda x: x * 0.6,
    "bruma (30 % de blanco)": lambda x: 0.7 * x + 0.3,
    "ruido del sensor": lambda x: (x + 0.06 * torch.randn_like(x)).clamp(0, 1),
    "menor resolución (× 4)": lambda x: nn.functional.interpolate(nn.functional.avg_pool2d(x, 4), size=64, mode="bilinear"),
}
filas = []
for nombre, f in cambios.items():
    x = f(I_te)
    filas.append({"cambio": nombre, "CNN desde cero": exactitud(redes[300, True], x, Y_te), "ResNet-18 + logística": modelo.score(caracteristicas(x), Y_te)})
pd.DataFrame(filas).set_index("cambio").round(3)
""")

nb.md(r"""
Este es el resultado más importante del cuaderno. La CNN propia, con 0,845 de exactitud en la prueba, **se derrumba** ante cambios que a una persona no le costarían nada: 0,24 con imágenes más oscuras y 0,37 con bruma. La red preentrenada resiste el brillo y la bruma, porque ha visto fotos con toda clase de luz, pero también cae con el ruido y la pérdida de resolución.

La exactitud de prueba vale para imágenes **como las de prueba**. A la diferencia entre los datos de entrenamiento y los de uso se le llama **cambio de dominio**. Antes de usar un modelo europeo en Colombia hay que etiquetar una muestra local, aunque sea pequeña, y medir. Una muestra de 20 imágenes por clase, como vimos, además alcanza para reentrenar la última capa.

:::{note} Dos ideas para seguir
- **Aprendizaje contrastivo.** Para preentrenar sin etiquetas, se toman dos versiones aumentadas de la misma imagen y se le pide a la red que sus representaciones se parezcan entre sí y se diferencien de las de otras imágenes. Así se aprovechan millones de imágenes de satélite que nadie ha etiquetado. Es la base de SimCLR y, con pares de imagen y texto, de CLIP.
- **Convoluciones sobre grafos.** Una imagen es una cuadrícula en la que cada píxel tiene ocho vecinos. En un grafo, cada nodo tiene los suyos. La convolución se generaliza combinando cada nodo con sus vecinos, como el ejercicio 3 del cuaderno [05](05-redes-grafos.ipynb).
:::

## 10. Ejercicios
""")

nb.ejercicio(1, r"""
Quite la activación ReLU de la red de PyTorch de la sección 3 (deje solo las dos capas lineales) y entrénela igual. ¿A qué modelo se parece su exactitud? ¿Por qué?
""")
nb.solucion(r"""
torch.manual_seed(0)
lineal = nn.Sequential(nn.Linear(2, 16), nn.Linear(16, 1))
opt = torch.optim.SGD(lineal.parameters(), lr=0.1)
for _ in range(200):
    for idx in torch.randperm(len(Xt)).split(32):
        error = nn.functional.binary_cross_entropy_with_logits(lineal(Xt[idx])[:, 0], yt[idx])
        opt.zero_grad(); error.backward(); opt.step()
with torch.no_grad():
    print(f"Sin activación: {((lineal(torch.tensor(Xte, dtype=torch.float32))[:, 0] > 0).numpy() == yte).mean():.3f}")
# Se parece a la regresión logística: la composición de dos funciones lineales es lineal.
""")

nb.ejercicio(2, r"""
¿Cuánto mejora el modelo si la bruma se incluye en el **entrenamiento**? Entrene la regresión logística con las características de las imágenes originales y de las mismas imágenes con bruma, y evalúe en ambas condiciones.
""")
nb.solucion(r"""
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

bruma = cambios["bruma (30 % de blanco)"]
F_bruma = caracteristicas(bruma(I_tr.reshape(-1, 3, 64, 64)))
Fa, ya = np.r_[F_tr.reshape(-1, 512), F_bruma], np.tile(np.repeat(range(10), 300), 2)
m2 = make_pipeline(StandardScaler(), LogisticRegression(C=0.01, max_iter=2000)).fit(Fa, ya)
print(f"original: {m2.score(F_te, Y_te):.3f} · con bruma: {m2.score(caracteristicas(bruma(I_te)), Y_te):.3f}")
# El aumento de datos con los cambios que se esperan en el uso real devuelve casi toda la exactitud perdida.
""")

nb.ejercicio(3, r"""
Para un mapa de exposición quizá baste saber si hay **construcciones** (residencial o industrial) o no. Agrupe las predicciones de `modelo` en esas dos categorías y calcule la exactitud, la precisión y la sensibilidad.
""")
nb.solucion(r"""
from sklearn.metrics import accuracy_score, precision_score, recall_score

construido = [nombres.index("residencial"), nombres.index("industrial")]
real_b, pred_b = np.isin(Y_te, construido), np.isin(pred, construido)
print(f"exactitud = {accuracy_score(real_b, pred_b):.3f} · precisión = {precision_score(real_b, pred_b):.3f} · sensibilidad = {recall_score(real_b, pred_b):.3f}")
# Definir las clases según la decisión que se va a tomar suele mejorar el resultado más que cambiar de red.
""")

nb.md(r"""
## Resumen

| Idea | En una frase | Herramienta |
| --- | --- | --- |
| neurona | suma ponderada más activación | `nn.Linear`, `nn.ReLU` |
| retropropagación | regla de la cadena de la salida a la entrada | `error.backward()` |
| mini-lotes | gradiente aproximado y barato, muchos pasos | `randperm(...).split(32)` |
| tasa de aprendizaje | muy baja no avanza; muy alta no converge | `lr=` |
| convolución | un filtro pequeño que busca su patrón en toda la imagen | `nn.Conv2d` |
| aumento de datos | transformaciones que no cambian la clase | voltear, rotar |
| transferencia | reutilizar una red preentrenada y entrenar solo el final | `resnet18(weights=…)` |
| cambio de dominio | la exactitud de prueba vale para imágenes como las de prueba | evaluar con perturbaciones y datos locales |

En el siguiente cuaderno, [Sistemas de recomendación](08-recomendacion.ipynb), volvemos a los municipios con otra pregunta: ¿para qué emergencias que aún no ha reportado debería prepararse cada uno?

## Fuentes

- Goodfellow, I., Bengio, Y. y Courville, A. (2016). *Deep Learning*. MIT Press. <https://www.deeplearningbook.org/>
- Rumelhart, D. E., Hinton, G. E. y Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323, 533–536. <https://doi.org/10.1038/323533a0>
- Helber, P., Bischke, B., Dengel, A. y Borth, D. (2019). EuroSAT: A novel dataset and deep learning benchmark for land use and land cover classification. *IEEE JSTARS*, 12(7), 2217–2226. <https://doi.org/10.1109/JSTARS.2019.2918242>. Datos: <https://github.com/phelber/EuroSAT> (licencia MIT; contiene datos modificados de Copernicus Sentinel).
- He, K., Zhang, X., Ren, S. y Sun, J. (2016). Deep residual learning for image recognition. *CVPR 2016*. <https://arxiv.org/abs/1512.03385>
- Chen, T., Kornblith, S., Norouzi, M. y Hinton, G. (2020). A simple framework for contrastive learning of visual representations. *ICML 2020*. <https://arxiv.org/abs/2002.05709>
- Kipf, T. N. y Welling, M. (2017). Semi-supervised classification with graph convolutional networks. *ICLR 2017*. <https://arxiv.org/abs/1609.02907>
- PyTorch. *Learn the basics*. <https://docs.pytorch.org/tutorials/beginner/basics/intro.html>
""")

if __name__ == "__main__":
    guardar(nb)
