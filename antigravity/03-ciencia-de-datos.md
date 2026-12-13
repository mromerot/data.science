---
title: Ciencia de datos con cuadernos
short_title: 3. Ciencia de datos
subtitle: Preparar un proyecto de análisis, trabajar con cuadernos Jupyter y usar la GPU de Colab
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Objetivos
Al terminar esta página podrá:

- organizar una carpeta de análisis para que un agente trabaje bien en ella;
- saber qué hace cada versión de Antigravity con los cuadernos `.ipynb`;
- verificar los resultados del agente;
- mandar el cálculo pesado a una GPU de Colab.
:::

## Un proyecto que el agente entiende

Un agente no recuerda conversaciones anteriores: lo que sabe de su proyecto lo lee de los archivos. Una estructura clara le ahorra errores a usted y al agente:

```text
emergencias-2025/
├── AGENTS.md            ← instrucciones permanentes para el agente (ver página 4)
├── requirements.txt     ← paquetes y versiones
├── datos/
│   └── crudos/          ← datos originales: nunca se modifican
├── cuadernos/           ← .ipynb numerados: 01-exploracion, 02-analisis…
├── src/                 ← funciones reutilizables (.py)
└── salidas/             ← tablas y figuras generadas
```

Cree un entorno virtual y declare los paquetes antes de empezar. Así el agente instala en el lugar correcto (vea [VS Code: Python y Jupyter](../vscode/04-python-jupyter.md)):

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pandas matplotlib seaborn jupyter nbconvert papermill
pip freeze > requirements.txt
```

## Cuadernos `.ipynb`: qué hace cada versión

Según la página de [cuadernos Jupyter](https://antigravity.google/docs/jupyter-notebooks/):

| Versión | Abrir y comentar | Ejecutar celdas |
| --- | --- | --- |
| **App** | Visor nativo con modos **Preview** y **Raw**, comentarios por celda (**Add inline comment**) y diferencias sin salidas (**Show Diff**) | **No** ejecuta celdas de forma interactiva. El agente ejecuta el cuaderno completo desde la terminal con `jupyter nbconvert --to notebook --execute --inplace cuaderno.ipynb` o con `papermill`. |
| **IDE** | Editor de cuadernos completo | **Sí**: se elige un kernel de Jupyter local o remoto y se ejecutan las celdas como en VS Code. |
| **CLI** | Se mencionan con `@ruta/cuaderno.ipynb`; `/diff` muestra los cambios | El agente usa la terminal, igual que en la App. |

:::{figure} images/notebook-viewer.png
:alt: Visor de cuadernos de la App de Antigravity mostrando celdas y un gráfico
:width: 100%

Visor de cuadernos de la App. Fuente: documentación oficial de Antigravity.
:::

La consecuencia práctica: **en la App, el cuaderno siempre se ejecuta de principio a fin**. Eso es una ventaja para la reproducibilidad: un cuaderno que el agente entrega ya corrió completo, sin depender de celdas ejecutadas en desorden. Si usted quiere explorar celda por celda, abra el mismo archivo en el IDE o en VS Code.

## Un ciclo de trabajo con el agente

El ejemplo usa las **Emergencias UNGRD V2** de [datos.gov.co](https://www.datos.gov.co/d/2343-nuqp): 6506 emergencias de 2025. El cuaderno de la [práctica](06-practica-emergencias.ipynb) trae el ejercicio completo.

**1. Exploración.** Pida un cuaderno nuevo, sin conclusiones todavía:

```text
/plan Crea cuadernos/01-exploracion.ipynb que descargue
https://www.datos.gov.co/resource/2343-nuqp.csv?$limit=10000, guarde una copia en
datos/crudos/emergencias_2025.csv y describa columnas, tipos, valores faltantes y
rango de fechas. Ejecútalo con nbconvert y muéstrame un resumen.
```

**2. Análisis.** Una vez revisada la exploración, pida el análisis:

```text
En cuadernos/02-analisis.ipynb: serie mensual por tipo de evento, top 10 de
departamentos por familias afectadas y un mapa de calor departamento × evento.
Guarda las figuras en salidas/. Usa solo pandas, matplotlib y seaborn.
```

**3. Verificación.** Pídale al agente que se revise:

```text
Verifica tus cifras: el total de registros debe ser 6506 y los incendios forestales
2979. Si algo no coincide, explica por qué antes de corregir.
```

**4. Revisión humana.** Abra los cuadernos en el visor y compare las figuras con los datos. Comente las celdas que no le convenzan y haga el commit solo cuando todo cuadre.

:::{warning} El agente puede equivocarse con seguridad
Un cuaderno que corre sin errores puede estar mal. Errores típicos de los agentes en análisis de datos:

- filtrar filas sin decirlo;
- confundir conteos de registros con sumas de personas;
- leer como texto columnas numéricas con formato de moneda (`$ 0.00`);
- inventar una conclusión que los datos no respaldan.

Revise siempre los totales contra la fuente.
:::

## Usar la GPU de Colab desde Antigravity

Antigravity corre en su computador y no trae GPU. Para entrenar un modelo o procesar imágenes, conecte Colab de una de estas formas:

| Opción | Cómo | Ventaja |
| --- | --- | --- |
| **CLI de Colab + skill** | `agy plugin install https://github.com/googlecolab/google-colab-cli`. Instala la skill `colab-operator` y el servidor MCP de Colab. | El agente crea una máquina con GPU (`colab new --gpu T4`), ejecuta el cuaderno y la apaga al terminar. |
| **Servidor MCP de Colab** | Agréguelo en **Customizations → Installed → MCP Servers** (página 4). | El agente escribe y ejecuta celdas en un cuaderno de Colab abierto en su navegador, donde usted ve todo. |
| **Extensión Colab en el IDE** | El IDE deriva de VS Code y la extensión también se publica en Open VSX. | Puede seguir el capítulo [Usar Google Colab desde VS Code](../google-colab/06-Colab-en-VSCode.md). Esta opción no se probó en el IDE de Antigravity. |

Detalles de la CLI y del servidor MCP: [Uso de asistentes de IA en Colab](../google-colab/05-Colab-IA.ipynb), sección 4.

## Ejemplos reales en ciencia

El canal oficial de Antigravity publica casos de investigación que muestran el ciclo completo: datos, plan, código, verificación y figuras.

:::{iframe} https://www.youtube.com/embed/afQqqcmLUWw
:width: 100%
Accelerating cheminformatics with Google Antigravity (noviembre de 2026).
:::

:::{iframe} https://www.youtube.com/embed/JDyatKs10Kk
:width: 100%
Accelerating antimicrobial peptide discovery with Google Antigravity (octubre de 2026).
:::

## Fuentes

- Google. (2026). *Jupyter notebooks*. <https://antigravity.google/docs/jupyter-notebooks/>
- Google. (2026, 5 de junio). *Introducing the Google Colab CLI*. Google Developers Blog. <https://developers.googleblog.com/en/introducing-the-google-colab-cli/>
- Google Colab. (2026). *google-colab-cli* [repositorio]. <https://github.com/googlecolab/google-colab-cli>
- Unidad Nacional para la Gestión del Riesgo de Desastres. (2026). *Emergencias UNGRD V2* [conjunto de datos]. <https://www.datos.gov.co/d/2343-nuqp>
