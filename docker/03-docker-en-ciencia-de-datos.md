---
title: Docker en ciencia de datos
short_title: 3. Ciencia de datos
subtitle: Reproducibilidad, entornos complejos, Jupyter en contenedores y despliegue de modelos
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Objetivos
Al terminar esta página podrá explicar qué aporta Docker a un proyecto de ciencia de datos, abrir JupyterLab en un contenedor con un solo comando y escribir un `Dockerfile` para su propio proyecto de análisis.
:::

## ¿Por qué usar Docker en ciencia de datos?

Un entorno virtual (`venv`) aísla los paquetes de Python, y `conda` también instala algunas bibliotecas compiladas, pero ninguno de los dos **controla el sistema operativo que hay debajo**. Docker sí lo incluye, y eso ayuda en cinco situaciones:

1. **Dependencias del sistema fuera de Python:** `geopandas` y `rasterio` se instalan con `pip` sin problema en los casos comunes, pero si el proyecto usa las herramientas de línea de comandos de **GDAL** o paquetes que se compilan contra ellas, las versiones deben coincidir. Otros flujos necesitan compiladores, Java, `ffmpeg` o clientes de bases de datos. Un `Dockerfile` fija tanto los paquetes del sistema (`apt-get`) como los de Python (`pip`/`conda`).
2. **Entornos de aprendizaje profundo y GPU:** alinear las versiones de **CUDA**, **cuDNN** y PyTorch o TensorFlow suele ser frágil, y las imágenes oficiales ya las traen combinadas. El controlador de la tarjeta NVIDIA no va en la imagen: se instala en el anfitrión junto con [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), y el contenedor se inicia con `--gpus all`. En macOS los contenedores no tienen acceso a CUDA.
3. **Reproducibilidad científica:** un `Dockerfile` con versiones fijas, adjunto a un repositorio o artículo, permite que otra persona (o usted mismo dos años después) reconstruya un entorno equivalente. Para conservar el entorno idéntico hay que guardar también la imagen ya construida.
4. **Del cuaderno exploratorio a producción:** la misma imagen base donde probó un modelo en Jupyter puede servir para una API con **FastAPI** o una aplicación interactiva con **Streamlit** o **Gradio**.
5. **Aislamiento entre proyectos:** puede mantener proyectos con versiones incompatibles de `pandas`, `scikit-learn` o `numpy` sin riesgo de romper su entorno principal.

:::{iframe} https://www.youtube.com/embed/27d6A9rEI6k
:width: 100%
Docker for Data Science tutorial | Docker for Python (canal Red Eyed Coder Club, julio de 2021, 33 minutos, en inglés). Imágenes, contenedores, puertos, volúmenes, paquetes de Python y Docker Compose. Es de 2021: los conceptos siguen vigentes, pero use las versiones y los comandos de esta página.
:::

## Jupyter en Docker en un solo comando

El proyecto [Jupyter Docker Stacks](https://jupyter-docker-stacks.readthedocs.io/) mantiene imágenes listas para usar. La imagen `datascience-notebook` trae Python, R, Julia y las principales bibliotecas científicas. Para abrirla sin instalar nada más que Docker, ejecute desde la carpeta de su proyecto:

```bash
docker run -it --rm -p 127.0.0.1:8888:8888 -v "${PWD}:/home/jovyan/work" quay.io/jupyter/datascience-notebook:2026-12-15
```

La primera vez descarga unos 2,5 GB; las siguientes abre en segundos. Cuando termine de iniciar, copie en el navegador la dirección que aparece en la terminal y empieza por `http://127.0.0.1:8888/lab?token=`. Sus archivos están en la carpeta `work`. Para cerrar, presione {kbd}`Ctrl+C` en la terminal.

:::{warning} Use la imagen actualizada
Muchos tutoriales usan `jupyter/datascience-notebook`, sin `quay.io/`. Ese nombre apunta a Docker Hub, donde estas imágenes **no se actualizan desde el 20 de octubre de 2023**.
:::

Qué hace cada parte del comando:

| Opción | Función |
| --- | --- |
| `-it` | Conecta la terminal al contenedor, para ver los mensajes y detenerlo con {kbd}`Ctrl+C`. |
| `--rm` | Elimina el contenedor al cerrarlo para no acumular contenedores detenidos. |
| `-p 127.0.0.1:8888:8888` | Conecta el puerto `8888` de su computador con el `8888` del contenedor. Con `127.0.0.1`, Jupyter solo es accesible desde su computador y no desde el resto de la red. |
| `-v "${PWD}:/home/jovyan/work"` | Monta la carpeta actual dentro del contenedor (*bind mount*). Lo que guarde en `work` queda en su disco; lo que guarde fuera de ella se pierde al cerrar. |
| `:2026-12-15` | Etiqueta con la fecha de la imagen. Fijarla permite repetir el análisis con las mismas versiones. |

:::{iframe} https://www.youtube.com/embed/zThF5mE-NoI
:width: 100%
Setup Jupyter Notebook in Machine Learning Docker in 5 Minutes (canal TechInFive, abril de 2024, en inglés). Demostración paso a paso para crear un Dockerfile con Jupyter y bibliotecas de machine learning.
:::

## Ejemplo práctico: `Dockerfile` para un proyecto de análisis

Suponga una carpeta de proyecto con sus cuadernos, sus datos y un archivo `requirements.txt`:

```text
mi-proyecto/
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── datos/
└── notebooks/
    └── analisis.ipynb
```

El archivo `requirements.txt` fija las versiones e incluye JupyterLab, que el contenedor necesita para abrir los cuadernos:

```text
pandas==3.1.2
matplotlib==3.11.2
jupyterlab==4.7.0
```

El archivo `.dockerignore` indica qué no debe copiarse a la imagen:

```text
.git/
.venv/
__pycache__/
.ipynb_checkpoints/
.env
datos/
```

Y el `Dockerfile` describe cómo construir el entorno:

```dockerfile
# 1. Imagen base oficial y ligera
FROM python:3.14-slim

# 2. Usuario sin privilegios, para no trabajar como root
RUN useradd --create-home --uid 1000 analista

# 3. Carpeta de trabajo dentro del contenedor
WORKDIR /app

# 4. Primero los paquetes: esta capa se reutiliza si requirements.txt no cambia
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Después el resto del proyecto, que cambia más seguido
COPY --chown=analista:analista . .

# 6. Usuario, puerto y comando por defecto
USER analista
EXPOSE 8888
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser"]
```

Para construir la imagen y ejecutarla:

```bash
# Construir la imagen con nombre "mi-proyecto" y etiqueta "v1"
docker build -t mi-proyecto:v1 .

# Ejecutar con la carpeta local montada, para guardar los cambios en los cuadernos
docker run -it --rm -p 127.0.0.1:8888:8888 -v "${PWD}:/app" mi-proyecto:v1
```

Como en el ejemplo anterior, abra la dirección con `token` que aparece en la terminal. Al montar la carpeta con `-v`, el contenedor ve los archivos de su disco en lugar de los que se copiaron con `COPY . .`: así trabaja con la versión actual de los cuadernos y con la carpeta `datos/`. Los archivos copiados sirven cuando comparte la imagen y otra persona la ejecuta sin montar nada.

:::{tip} El orden de las instrucciones importa
Docker guarda cada instrucción como una capa y reutiliza las que no cambian. Como los paquetes se instalan antes de copiar el código, editar un cuaderno y reconstruir la imagen toma segundos: `pip install` solo se repite si cambia `requirements.txt`.
:::

## Buenas prácticas en ciencia de datos

- **Deje los datos pesados fuera de la imagen.** Exclúyalos con `.dockerignore` y conéctelos al ejecutar con `-v`. Así la imagen es más ligera y rápida de compartir.
- **No guarde credenciales en la imagen.** Quien la descargue puede extraer claves y archivos `.env`, aunque los borre en una capa posterior. Páselos al ejecutar, por ejemplo con `--env-file .env`.
- **No trabaje como `root`.** La instrucción `USER` limita el daño si algo falla dentro del contenedor.
- **Fije las versiones.** Evite `:latest` en la imagen base y use versiones exactas en `requirements.txt`. Una etiqueta como `python:3.14-slim` también recibe actualizaciones; si necesita la misma base siempre, fije su huella: `python:3.14-slim@sha256:…`.
- **Combine servicios con Docker Compose.** Si su flujo usa una base de datos (como PostgreSQL con PostGIS) junto a Jupyter o un tablero en Streamlit, defínalos en un archivo `compose.yaml` e inícielos juntos con `docker compose up`.

:::{seealso} Docker desde VS Code
La extensión Dev Containers abre un proyecto completo dentro de un contenedor, con sus extensiones. Vea [Productividad intermedia](../vscode/08-productividad.md). Para organizar el resto del proyecto (configuración, pruebas y procedencia de los datos), vea el cuaderno [Proyecto reproducible](../python/13-proyecto-reproducible.ipynb).
:::

## Práctica

1. Ejecute `docker run --rm python:3.14-slim python --version` y compare el resultado con la versión de Python de su computador.
2. Cree la carpeta `mi-proyecto` con los archivos del ejemplo y un cuaderno vacío, construya la imagen y abra JupyterLab.
3. Cree un gráfico en el cuaderno, guárdelo, cierre el contenedor y compruebe que el archivo sigue en su disco.
4. Modifique el cuaderno y reconstruya la imagen. Identifique en la salida los pasos marcados como `CACHED`.
5. Agregue un paquete a `requirements.txt`, reconstruya y observe qué pasos se repiten.

## Fuentes

- Docker. (2026). *Building best practices*. <https://docs.docker.com/build/building/best-practices/>
- Docker. (2026). *GPU access*. <https://docs.docker.com/engine/containers/gpu/>
- Docker. (2026). *How Compose works*. <https://docs.docker.com/compose/intro/compose-application-model/>
- Project Jupyter. (2026). *Jupyter Docker Stacks*. <https://jupyter-docker-stacks.readthedocs.io/>
