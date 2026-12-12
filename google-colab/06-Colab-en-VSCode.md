---
title: Usar Google Colab desde VS Code
subtitle: Ejecutar cuadernos locales en servidores de Colab (CPU, GPU o TPU) sin salir del editor
date: 2026-12-12
keywords: [Google Colab, VS Code, Jupyter, GPU, TPU, GitHub Copilot]
---

Desde el **13 de noviembre de 2025**, Google publica una extensión oficial llamada **Colab** para Visual Studio Code ([Google, 2025](https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/)). Con ella, un cuaderno `.ipynb` guardado en tu computador se ejecuta en un servidor de Colab: el código y los archivos se editan en VS Code, pero el cálculo ocurre en la nube, con la memoria, la GPU o la TPU que asigne Colab.

:::{figure} images/colab-vscode-hello-world.gif
:label: fig-colab-vscode-hello
:alt: Animación en la que se crea un servidor de Colab desde VS Code y se ejecuta una celda de código
:width: 100%

Conexión a un servidor nuevo de Colab y ejecución de una celda. Fuente: repositorio oficial [googlecolab/colab-vscode](https://github.com/googlecolab/colab-vscode) (licencia Apache-2.0).
:::

## ¿Para qué sirve?

Antes, quien quería la GPU gratuita de Colab tenía que trabajar en el navegador, y quien prefería VS Code (con Git, depuración, extensiones y asistentes de IA) tenía que renunciar a esos recursos o armar túneles SSH no oficiales. Google reconoce que la extensión nació de esos atajos de la comunidad ([Google, 2025](https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/)). Ahora se puede combinar lo mejor de los dos:

| | Colab en el navegador | Colab dentro de VS Code |
| --- | --- | --- |
| Dónde vive el cuaderno | Google Drive | Tu disco (o tu repositorio Git) |
| Dónde se ejecuta | Servidor de Colab | Servidor de Colab |
| Editor | El de Colab | VS Code, con todas sus extensiones |
| Asistente de IA | Gemini en Colab | GitHub Copilot u otro asistente de VS Code |
| Control de versiones | Limitado | Git integrado |

:::{note} Lo que no cambia
Las cuotas, los tiempos de uso y la disponibilidad de GPU son los mismos de Colab. La extensión **no** regala hardware adicional: si tu cuenta es gratuita, tendrás lo que Colab gratuito ofrezca en ese momento, y una GPU o TPU nunca está garantizada ([Google, 2025](https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/)).
:::

## Requisitos

1. [Visual Studio Code](https://code.visualstudio.com/) instalado (una versión reciente).
2. Una cuenta de Google (sirve la gratuita; Colab Pro o Pro+ da acceso a GPU más potentes).
3. La extensión **Jupyter** de Microsoft (`ms-toolsai.jupyter`). Si no la tienes, VS Code la instala al instalar Colab.

## Paso 1. Instalar la extensión

1. Abre la vista de extensiones con {kbd}`Ctrl+Shift+X` (Windows/Linux) o {kbd}`Cmd+Shift+X` (macOS).
2. Busca **Colab** y elige la publicada por **Google** (identificador `Google.colab`).
3. Pulsa **Install**. Si VS Code pide instalar la extensión Jupyter, acéptalo.

También se puede instalar desde la [página del Marketplace](https://marketplace.visualstudio.com/items?itemName=Google.colab) o, en editores derivados de VS Code como Cursor, desde [Open VSX](https://open-vsx.org/extension/Google/colab).

## Paso 2. Abrir o crear un cuaderno

Abre cualquier `.ipynb` de tu carpeta de trabajo, o crea uno con **File → New File… → Jupyter Notebook**. Puedes usar los cuadernos de este mismo libro: clona el repositorio y abre, por ejemplo, `google-colab/02-Tutorial-Colab.ipynb`.

## Paso 3. Conectar el cuaderno a Colab

1. En la esquina superior derecha del cuaderno pulsa **Select Kernel** (si ya hay un kernel, pulsa su nombre y luego **Select Another Kernel…**).
2. Elige **Colab**.
3. Escoge una de las dos opciones ([Guía de usuario oficial](https://github.com/googlecolab/colab-vscode/wiki/User-Guide)):
   - **Auto Connect**: se conecta a un servidor por defecto (o reutiliza el último). Es lo más rápido.
   - **New Colab Server**: crea un servidor nuevo y te deja elegir el tipo de máquina: CPU, GPU (por ejemplo T4 en la cuenta gratuita; L4 o A100 con Pro) o TPU, según disponibilidad ([Chong, 2025](https://thomas-chong.github.io/blog/blog-colab-vscode-2025-11-18)).
4. La primera vez, VS Code pide permiso para abrir un enlace externo: el navegador muestra la pantalla de inicio de sesión de Google. Elige tu cuenta, pulsa **Allow** y vuelve a VS Code.
5. Si creaste un servidor nuevo, ponle un alias corto (máximo 10 caracteres, por ejemplo `gpu-dev`) y selecciona el kernel **Python 3** que aparece.
6. Ejecuta una celda con {kbd}`Shift+Enter`. Si responde, el cuaderno ya está corriendo en Colab.

El equipo de Colab muestra el flujo completo en este video de demostración del anuncio oficial:

```{figure} https://storage.googleapis.com/gweb-developer-goog-blog-assets/original_videos/Copy_of_Colab_VS_Code_Extension_Demo_compressed.mp4
:label: vid-colab-demo
:width: 100%
Demostración oficial de la extensión Colab para VS Code. Fuente: Google Developers Blog ([Google, 2025](https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/)).
```

## Paso 4. Comprobar qué máquina te asignaron

Ejecuta estas celdas para confirmar que el código corre en Colab y no en tu computador ([Chong, 2025](https://thomas-chong.github.io/blog/blog-colab-vscode-2025-11-18)):

```python
# Sistema operativo y procesadores del servidor
import os, platform
print(platform.node(), platform.platform())
print("CPU:", os.cpu_count())
```

```python
# GPU (solo si elegiste un servidor con GPU)
!nvidia-smi
```

```python
# Con PyTorch
import torch
print("CUDA disponible:", torch.cuda.is_available())
if torch.cuda.is_available():
    print(torch.cuda.get_device_name(0))
```

```python
# TPU (solo si elegiste un servidor con TPU)
import jax
print(jax.devices())
```

La carpeta de trabajo del servidor es `/content`, igual que en Colab en el navegador. Su contenido no está en tu disco: lo que guardes ahí desaparece cuando se apaga el servidor.

## Paso 5. Trabajar con archivos

El cuaderno está en tu disco, pero el código corre en la nube. Por eso, `pd.read_csv("datos.csv")` **no** encuentra un archivo que solo existe en tu computador. Hay tres caminos ([Guía de usuario oficial](https://github.com/googlecolab/colab-vscode/wiki/User-Guide)):

- **Subir archivos al servidor.** En el explorador de VS Code, clic derecho sobre el archivo → **Upload to Colab**. Luego compruébalo con `!ls /content`.
- **Montar Google Drive.** Abre la paleta de comandos ({kbd}`Ctrl+Shift+P` / {kbd}`Cmd+Shift+P`) y ejecuta **Colab: Mount Google Drive to Server…**. La extensión agrega una celda con el código de montaje; ejecútala y autoriza el acceso.
- **Descargar desde internet** dentro del cuaderno, con `!wget`, `!curl` o leyendo una URL directamente (`pd.read_csv("https://…")`).

Este video en español muestra cómo cargar archivos locales con la extensión:

```{iframe} https://www.youtube.com/embed/jtqtrQkeC4w
:width: 100%
¿Cómo cargar archivos locales usando la extensión de Google Colab desde VSCode? Canal La Academia De Barb (noviembre de 2025).
```

## Paso 6. Vigilar y apagar el servidor

- La **barra de estado** (abajo a la derecha) muestra el ítem **Colab** con la tasa de consumo de unidades de cómputo.
- El ícono **Colab** de la barra de actividad abre dos vistas: **Resources** (RAM, disco y GPU) y **Contents** (los archivos de `/content`).
- Cuando termines, apaga el servidor: paleta de comandos → **Colab: Remove Server**. Para cerrar la sesión de Google, **Colab: Sign Out**.

:::{tip} Ahorra cómputo
Escribe y prueba la lógica con un kernel local (o con un servidor CPU) y cambia a GPU solo para el entrenamiento o el cálculo pesado. Si dudas de que el servidor se haya apagado, revísalo en [colab.research.google.com](https://colab.research.google.com) → **Runtime → Manage sessions** ([Chong, 2025](https://thomas-chong.github.io/blog/blog-colab-vscode-2025-11-18)).
:::

## Combinar Colab con la IA de VS Code

Cuando el cuaderno está conectado a Colab sigue siendo un cuaderno de VS Code, así que funcionan las herramientas de IA para cuadernos que describe la documentación oficial de VS Code ([Microsoft, 2026](https://code.visualstudio.com/docs/agents/guides/notebooks-with-ai)):

- **Chat en modo agente** ({kbd}`Ctrl+Alt+I` / {kbd}`Ctrl+Cmd+I`): describe un análisis y el agente crea o edita el cuaderno, ejecuta celdas en el kernel seleccionado (aquí, el servidor de Colab), lee las salidas y corrige errores. Escribir `/newNotebook` al inicio del mensaje pide explícitamente un cuaderno nuevo.
- **Contexto del cuaderno**: escribe `#` en el chat para añadir una variable del kernel (por ejemplo, `#df`), o usa **Add Cell Output to Chat** en la barra de una salida para preguntar por un gráfico o un error.
- **Chat en línea** ({kbd}`Ctrl+I` / {kbd}`Cmd+I`) dentro de una celda: pide un cambio, revisa la diferencia y pulsa **Accept and Run**.

Ejemplos de instrucciones:

```text
Crea un cuaderno que cargue #precipitacion.csv con pandas, limpie valores faltantes
y grafique la serie mensual con seaborn.

Ejecuta el cuaderno de principio a fin, corrige los errores que aparezcan
y explica el resultado principal.
```

:::{warning}
El agente ejecuta código en el servidor de Colab y puede leer los archivos de tu carpeta de trabajo. Revisa los permisos que pide y usa solo carpetas de confianza ([Microsoft, 2026](https://code.visualstudio.com/docs/agents/guides/notebooks-with-ai)).
:::

## Limitaciones conocidas

La extensión evoluciona rápido. Según la página oficial de problemas conocidos ([problemas conocidos, wiki oficial](https://github.com/googlecolab/colab-vscode/wiki/Known-Issues-and-Workarounds)):

| Función de Colab | Estado en VS Code | Alternativa |
| --- | --- | --- |
| `drive.mount()` | Funciona desde la versión 0.2.1 | Comando **Colab: Mount Google Drive to Server…** |
| `auth.authenticate_user()` | Funciona desde la versión 0.3.0 | — |
| `userdata.get()` (secretos de Colab) | No funciona | Pedir la clave con un widget de texto, o usar un archivo `.env` con `python-dotenv` que **no** subas a Git |
| `files.upload()` | No funciona tal cual | **Upload to Colab** o el widget `FileUpload` de `ipywidgets` |
| `files.download()` | No funciona tal cual | Botón de descarga con `ipywidgets` |
| `sheets.InteractiveSheet()` | Se queda en el inicio de sesión | Abrir el enlace de la hoja |
| Gráficos de Plotly | No se ven | `import plotly.io as pio; pio.renderers.default = "vscode"` |

:::{note}
Algunas guías de noviembre de 2025 dicen que no se puede montar Google Drive. Eso cambió: la wiki oficial indica que ya funciona ([problemas conocidos, wiki oficial](https://github.com/googlecolab/colab-vscode/wiki/Known-Issues-and-Workarounds)). Ante una contradicción, confía en la fuente oficial y en la fecha más reciente.
:::

Otras limitaciones:

- **Desconexión con el cuaderno abierto.** Si el servidor se desconecta mientras el cuaderno sigue abierto, VS Code puede quedar en un estado de kernel inválido. La solución es cerrar el cuaderno, quitar el servidor y volver a conectar ([issue #200](https://github.com/googlecolab/colab-vscode/issues/200)).
- **Funciones experimentales.** Se activan en la configuración: abrir una terminal del servidor (**Colab: Open Terminal**) y montar `/content` como carpeta del espacio de trabajo (**Colab: Mount Server To Workspace…**) ([Guía de usuario oficial](https://github.com/googlecolab/colab-vscode/wiki/User-Guide)).

## Videos recomendados

::::{grid} 1 1 2 2

:::{card} Usar Colab con Visual Studio Code
:link: https://www.youtube.com/watch?v=8g84Oj7Rr6U
![Miniatura del video](https://img.youtube.com/vi/8g84Oj7Rr6U/hqdefault.jpg)
+++
Laboratorio de Códigos · español · 2 min
:::

:::{card} Usa la GPU de Colab GRATIS en VS Code (paso a paso)
:link: https://www.youtube.com/watch?v=NKVrXOfHC74
![Miniatura del video](https://img.youtube.com/vi/NKVrXOfHC74/hqdefault.jpg)
+++
Carlos Alarcón · español · 12 min
:::

:::{card} Google's Colab Extension for VS Code / Cursor
:link: https://www.youtube.com/watch?v=EJvG8av1Z44
![Miniatura del video](https://img.youtube.com/vi/EJvG8av1Z44/hqdefault.jpg)
+++
Daniel Gwerzman · inglés · 9 min
:::

:::{card} Integrate Google Colab with VS Code
:link: https://www.youtube.com/watch?v=fnuVw9TeYmA
![Miniatura del video](https://img.youtube.com/vi/fnuVw9TeYmA/hqdefault.jpg)
+++
Data Science Basics · inglés · 12 min
:::

::::

## Fuentes

Fuentes oficiales (prioritarias):

- Google Developers Blog. (2025, 13 de noviembre). *Google Colab is coming to VS Code*. <https://developers.googleblog.com/en/google-colab-is-coming-to-vs-code/>
- Google Colab. (2026). *colab-vscode: User Guide* [wiki]. GitHub. <https://github.com/googlecolab/colab-vscode/wiki/User-Guide>
- Google Colab. (2026). *colab-vscode: Known Issues and Workarounds* [wiki]. GitHub. <https://github.com/googlecolab/colab-vscode/wiki/Known-Issues-and-Workarounds>
- Microsoft. (2026). *Work with Jupyter notebooks using AI in VS Code*. <https://code.visualstudio.com/docs/agents/guides/notebooks-with-ai>
- Visual Studio Marketplace. *Colab* (`Google.colab`). <https://marketplace.visualstudio.com/items?itemName=Google.colab>

Guías complementarias:

- Chong, T. (2025, 18 de noviembre). *Google Colab comes to VS Code: Complete setup guide and real-world review*. <https://thomas-chong.github.io/blog/blog-colab-vscode-2025-11-18> (también en [Medium](https://medium.com/@chongcht/google-colab-comes-to-vs-code-complete-setup-guide-a55a2fdc296c)).
