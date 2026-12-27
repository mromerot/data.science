---
title: Kaggle Notebooks
subtitle: Cuadernos en la nube con datos públicos, GPU gratuita y versiones reproducibles
date: 2026-12-27
keywords: [Kaggle, Kaggle Notebooks, Google Colab, Jupyter, GPU, TPU, kagglehub, reproducibilidad]
---

[Kaggle](https://www.kaggle.com/) es una plataforma de Google con conjuntos de datos, modelos, competencias y cursos de ciencia de datos. Su editor, **Kaggle Notebooks**, ejecuta cuadernos de Jupyter en la nube, como Colab: no hay que instalar nada y se puede usar una GPU sin costo.

La diferencia principal está en qué se guarda. Colab guarda un archivo `.ipynb` en su Google Drive. Kaggle guarda **versiones**: cada una reúne el código, los resultados, los archivos de salida, las fuentes de datos y la imagen de Docker con la que se ejecutó ([Kaggle, s. f.-a](https://www.kaggle.com/docs/notebooks)).

:::{important} Objetivos
Al terminar este capítulo podrá:

- decidir cuándo conviene Kaggle y cuándo Colab;
- crear un cuaderno, agregarle datos y activar una GPU;
- guardar una versión que se ejecute completa, de principio a fin;
- usar datos de Kaggle desde Colab o desde su computador.
:::

## ¿Kaggle o Colab?

| | Kaggle Notebooks | Google Colab |
| --- | --- | --- |
| Dónde vive el cuaderno | En su cuenta de Kaggle, con versiones | En Google Drive |
| Datos | Se conectan datasets, modelos y competencias de Kaggle | Se suben, se montan desde Drive o se descargan |
| Archivos de salida | Quedan en la versión guardada (`/kaggle/working`) | Se pierden al cerrar la sesión, salvo que los copie a Drive |
| GPU gratuita | Cuota semanal publicada, de unas 30 horas | Sin límite publicado; depende de la disponibilidad |
| Ejecución sin el navegador abierto | Sí, con **Save & Run All** | No en la versión gratuita |
| Trabajo en equipo | Colaboradores con permiso de ver o editar | Compartir y comentar, como en Google Docs |

En la práctica:

- **Use Kaggle** si los datos ya están allí, si va a participar en una competencia, si necesita planear cuántas horas de GPU tiene o si quiere publicar un análisis que otros puedan repetir.
- **Use Colab** si sus archivos están en Drive, si trabaja con documentos de Google o si quiere abrir directamente un cuaderno de GitHub, como los de este libro.

No tiene que elegir solo uno: al final del capítulo se explica cómo combinarlos.

## Paso 1. Crear la cuenta y el cuaderno

1. Regístrese en [kaggle.com](https://www.kaggle.com/). Puede entrar con su cuenta de Google.
2. Verifique su número de teléfono en la configuración de la cuenta. Sin ese paso no podrá usar la GPU ([fast.ai, s. f.](https://course.fast.ai/Resources/kaggle.html)).
3. Pulse **Create → New Notebook**. Se abre el editor con una sesión interactiva.

Si ya tiene un `.ipynb`, puede importarlo desde el menú **File** del editor.

El panel de la derecha reúne lo que va a usar en los pasos siguientes: **Input** (datos conectados), **Output** (archivos que produce el cuaderno), **Session options** (acelerador, lenguaje, internet y entorno) y las opciones para programar la ejecución.

## Paso 2. Agregar datos

En el panel **Input**, pulse **Add Input**, busque un dataset y agréguelo. También puede agregar un modelo, los datos de una competencia (antes debe aceptar sus reglas) o los archivos de salida de otro cuaderno. Esto último permite encadenar cuadernos: uno limpia los datos y otro los analiza.

Lo que agregue aparece dentro de `/kaggle/input`. Para no adivinar la ruta, liste los archivos:

```python
from pathlib import Path

for archivo in Path("/kaggle/input").rglob("*"):
    if archivo.is_file():
        print(archivo)
```

Hay tres ubicaciones que conviene distinguir:

| Ubicación | Para qué sirve | ¿Se conserva? |
| --- | --- | --- |
| `/kaggle/input` | Datos conectados al cuaderno; solo lectura | Sí, son parte de la configuración del cuaderno |
| `/kaggle/working` | Resultados: tablas, figuras, modelos | Hasta 20 GB, con la versión guardada |
| Otras carpetas, como `/tmp` | Archivos intermedios | No, se borran al terminar la sesión |

:::{warning} Antes de subir datos propios
Un dataset tiene su propia configuración de privacidad, distinta de la del cuaderno. Revise que esté en privado, y no suba datos personales ni información que no tenga permiso de compartir.
:::

## Paso 3. Un primer análisis

El siguiente ejemplo no necesita ningún dataset de Kaggle: lee de [datos.gov.co](https://www.datos.gov.co/) las emergencias que se reportaron en 2025 a la Unidad Nacional para la Gestión del Riesgo de Desastres (UNGRD). Compruebe que **Internet** esté activado en **Session options**.

```python
from pathlib import Path
import pandas as pd

# En Kaggle guarda en /kaggle/working; en otro entorno, en la carpeta actual
SALIDA = Path("/kaggle/working") if Path("/kaggle/working").exists() else Path(".")

URL = "https://www.datos.gov.co/resource/2343-nuqp.csv?$limit=100000"
emergencias = pd.read_csv(URL, dtype=str).drop_duplicates()
emergencias["fecha"] = pd.to_datetime(emergencias["fecha"])
print(f"{len(emergencias):,} reportes, del {emergencias['fecha'].min():%Y-%m-%d} al {emergencias['fecha'].max():%Y-%m-%d}")
```

```text
6,506 reportes, del 2025-01-01 al 2025-12-31
```

Ahora cuente los reportes de cada mes y guarde la tabla y la figura:

```python
mensual = emergencias.groupby(emergencias["fecha"].dt.month).size().rename_axis("mes").rename("reportes")

ax = mensual.plot.bar(figsize=(8, 4), xlabel="Mes de 2025", ylabel="Reportes de emergencia", rot=0)
ax.figure.savefig(SALIDA / "reportes_por_mes.png", dpi=150, bbox_inches="tight")
mensual.to_csv(SALIDA / "reportes_por_mes.csv")
```

El mes con más reportes es febrero, con 809, y el de menos es diciembre, con 263. Son cifras consultadas el 27 de diciembre de 2026: si la UNGRD corrige la tabla, usted obtendrá otras. Para limpiar estos datos con cuidado, vea [Limpieza de datos](../fundamentos/06-limpieza-datos.ipynb).

## Paso 4. Activar una GPU o una TPU

Elija el acelerador en **Settings → Accelerator**. La sesión se reinicia, así que hágalo antes de cargar los datos.

| Recurso | Qué ofrece | Tiempo por sesión | Cuota semanal |
| --- | --- | --- | --- |
| CPU | 4 núcleos y 30 GB de RAM | 12 horas | No se publica un límite |
| GPU T4 ×2 | 2 GPU con 16 GB de memoria cada una, 4 núcleos y 29 GB de RAM | 12 horas | 30 horas, a veces más según la demanda |
| TPU | 96 núcleos y 330 GB de RAM | 9 horas | 20 horas |

Fuentes: [Kaggle, s. f.-a](https://www.kaggle.com/docs/notebooks), [s. f.-b](https://www.kaggle.com/docs/efficient-gpu-usage), [s. f.-c](https://www.kaggle.com/docs/tpu) y [2026a](https://www.kaggle.com/discussions/product-announcements/735239). Para usar una TPU, Kaggle exige además verificar la identidad con un servicio externo, Persona ([Kaggle, 2025](https://www.kaggle.com/discussions/product-announcements/670573)).

:::{note} La GPU P100 ya no existe en Kaggle
Kaggle la retiró el **15 de septiembre de 2026** y pasa a T4 ×2 los cuadernos que la pedían ([Kaggle, 2026a](https://www.kaggle.com/discussions/product-announcements/735239)). Muchos tutoriales, e incluso partes de la documentación oficial, todavía la mencionan.
:::

Compruebe qué recibió:

```python
import torch

print("GPU disponibles:", torch.cuda.device_count())
for i in range(torch.cuda.device_count()):
    print(i, torch.cuda.get_device_name(i))
```

Tener dos GPU no hace que el código use ambas. PyTorch trabaja con una sola, salvo que usted reparta el cálculo, y pandas y scikit-learn no se aceleran con solo activarla.

:::{tip} Para no gastar la cuota
Escriba y pruebe el código con CPU y active la GPU solo para entrenar. Al terminar, detenga la sesión en vez de cerrar la pestaña: mientras siga activa, consume cuota.
:::

## Paso 5. Guardar una versión

Pulse **Save Version** y elija una de las dos opciones:

- **Quick Save** guarda el cuaderno como está, sin ejecutarlo. Sirve para registrar avances.
- **Save & Run All** abre una sesión limpia y ejecuta todo de arriba abajo. Sirve para compartir un resultado, porque prueba que el cuaderno no depende de celdas ejecutadas en desorden.

**Save & Run All** corre en una sesión aparte, así que puede cerrar el navegador mientras trabaja. Es la opción adecuada para un entrenamiento largo, siempre que termine dentro del límite de 12 horas (9 con TPU). La sesión interactiva, en cambio, se cierra por inactividad: la [documentación general](https://www.kaggle.com/docs/notebooks) dice que a los 20 minutos y la [página sobre GPU](https://www.kaggle.com/docs/efficient-gpu-usage), que a los 60. Cuente con el plazo más corto.

Para publicar el cuaderno, use **Share**. Mientras no lo haga público, solo lo ven usted y sus colaboradores.

### Que se pueda repetir

Kaggle actualiza su imagen de Docker cada dos semanas, aproximadamente. En **Session options → Environment** puede conservar el entorno original del cuaderno o usar siempre el más reciente. Para un análisis terminado, conserve el original. Las demás prácticas están en [Proyecto reproducible](../python/13-proyecto-reproducible.ipynb).

### Programar la ejecución

Un cuaderno puede ejecutarse solo cada día, semana o mes, o cuando cambie alguno de sus datasets. Es una forma sencilla de mantener al día una tabla o una figura. Para flujos con más pasos, vea [Pipelines ETL y ELT](../fundamentos/08-pipelines-etl-elt.ipynb).

## Guardar claves sin exponerlas

No escriba claves de API en una celda: quedan en todas las versiones del cuaderno. Guárdelas en **Add-ons → Secrets** y léalas así ([Kaggle, 2026b](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md)):

```python
from kaggle_secrets import UserSecretsClient

clave = UserSecretsClient().get_secret("MI_CLAVE")
```

`kaggle_secrets` solo funciona dentro de Kaggle. En Colab el equivalente es `google.colab.userdata`.

## Combinar Kaggle con Colab y VS Code

### Usar datos de Kaggle fuera de Kaggle

La biblioteca `kagglehub` descarga datasets y modelos desde cualquier entorno de Python ([Kaggle, 2026c](https://github.com/Kaggle/kagglehub)):

```python
# !pip install kagglehub
import kagglehub

kagglehub.login()    # pide el token; dentro de Kaggle no hace falta
ruta = kagglehub.dataset_download("uciml/iris")
print(ruta)
```

El token se crea en [kaggle.com/settings/api](https://www.kaggle.com/settings/api). En Colab, guárdelo como secreto con el nombre `KAGGLE_API_TOKEN` y `kagglehub` lo encontrará.

### Editar en Colab y ejecutar en Kaggle

Esta función es experimental. Con una sesión activa, abra **Run → Kaggle Jupyter Server** en el editor de Kaggle:

- **Open in Colab** copia el cuaderno a Colab y lo conecta con su sesión de Kaggle.
- **VS Code Compatible URL** da la dirección para conectar VS Code como servidor de Jupyter existente.

El cuaderno de Colab es una **copia**: los cambios no vuelven a Kaggle y no se guardan solos. Use **File → Save a copy in Drive**. Tampoco comparta esas direcciones, porque dan acceso a su sesión.

### Trabajar desde la terminal

La herramienta oficial `kaggle` permite enviar un cuaderno local para que se ejecute en Kaggle, sin abrir una sesión interactiva. Requiere Python 3.11 o superior:

```bash
pip install kaggle
kaggle auth login                                  # abre el navegador para autorizar
kaggle kernels init -p mi-cuaderno                 # crea kernel-metadata.json
kaggle kernels push -p mi-cuaderno                 # sube el cuaderno y lo ejecuta
kaggle kernels status usuario/mi-cuaderno          # consulta el estado
kaggle kernels output usuario/mi-cuaderno -p salida   # descarga los resultados
```

En los comandos, *kernel* es el nombre antiguo de los cuadernos de Kaggle. Antes de `push`, copie el `.ipynb` a la carpeta y complete `kernel-metadata.json`:

```json
{
  "id": "usuario/mi-cuaderno",
  "title": "Mi cuaderno",
  "code_file": "mi-cuaderno.ipynb",
  "language": "python",
  "kernel_type": "notebook",
  "is_private": true,
  "enable_gpu": false,
  "enable_internet": true,
  "dataset_sources": [],
  "competition_sources": [],
  "kernel_sources": [],
  "model_sources": []
}
```

Si omite `enable_internet`, el cuaderno se ejecuta **sin internet** y el ejemplo del paso 3 falla. Así puede tener el cuaderno en Git y usar Kaggle solo para el cálculo.

## Problemas frecuentes

| Problema | Causa probable | Qué hacer |
| --- | --- | --- |
| No aparece la GPU o no se puede activar internet | Falta verificar el teléfono | Verifíquelo en la configuración de la cuenta |
| `pip install` o `read_csv` con una URL fallan | Internet está desactivado | Actívelo en **Session options** |
| `FileNotFoundError` al leer un dataset | La ruta no es la que supone | Liste `/kaggle/input` como en el paso 2 |
| `Read-only file system` al guardar | Está escribiendo en `/kaggle/input` | Guarde en `/kaggle/working` |
| Funciona en el editor y falla en **Save & Run All** | Depende de celdas borradas o ejecutadas en desorden | Reinicie la sesión y ejecute todo en orden |

## Práctica

1. Cree un cuaderno con el ejemplo del paso 3 y guárdelo con **Save & Run All**. Compruebe que `reportes_por_mes.csv` y `reportes_por_mes.png` aparezcan en la salida de la versión.
2. Cambie el análisis para contar los reportes por tipo de evento (columna `evento`) y grafique los diez más frecuentes. ¿Hay nombres distintos para un mismo evento?
3. Cree un segundo cuaderno, agregue como entrada la salida del primero y lea desde allí `reportes_por_mes.csv`.

## Fuentes

Consultadas el 27 de diciembre de 2026.

- Kaggle. (s. f.-a). *Notebooks* [documentación]. <https://www.kaggle.com/docs/notebooks>
- Kaggle. (s. f.-b). *Efficient GPU Usage Tips* [documentación]. <https://www.kaggle.com/docs/efficient-gpu-usage>
- Kaggle. (s. f.-c). *Tensor Processing Units (TPUs)* [documentación]. <https://www.kaggle.com/docs/tpu>
- Kaggle. (2025). *Identity Verification for TPU access*. <https://www.kaggle.com/discussions/product-announcements/670573>
- Kaggle. (2026a). *Sunsetting the NVIDIA Tesla P100 GPU on September 15, 2026*. <https://www.kaggle.com/discussions/product-announcements/735239>
- Kaggle. (2026b). *kaggle-cli* [repositorio]. GitHub. <https://github.com/Kaggle/kaggle-cli>
- Kaggle. (2026c). *kagglehub* [repositorio]. GitHub. <https://github.com/Kaggle/kagglehub>
- fast.ai. (s. f.). *Kaggle* [guía del curso]. <https://course.fast.ai/Resources/kaggle.html>
- UNGRD. (2026). *Emergencias UNGRD V2* [conjunto de datos `2343-nuqp`]. <https://www.datos.gov.co/resource/2343-nuqp>
