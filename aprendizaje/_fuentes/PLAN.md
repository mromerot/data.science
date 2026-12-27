# Plan de la sección «Aprendizaje automático e IA»

Última actualización: 2026-12-27. Origen: comparación del libro con el temario del MIT *Applied AI and Data
Science Program* (15 semanas). Esta carpeta (`_fuentes/`) está
excluida de la compilación de MyST, así que este archivo no se publica.

## Estado

| # | Cuaderno | Temario MIT | Estado |
| --- | --- | --- | --- |
| 01 | Aprendizaje supervisado y evaluación | sem. 2 y 4 | Desplegado 2026-12-15 (269a297) |
| 02 | Clasificación | sem. 4 | Desplegado 2026-12-15 (9b24266) |
| 03 | Árboles y ensambles | sem. 6 | Desplegado 2026-12-16 (4a99cc9) |
| 04 | Aprendizaje no supervisado | sem. 3 | Terminado 2026-12-19 |
| 05 | Redes y grafos | sem. 3 | Terminado 2026-12-19 |
| 06 | Series de tiempo (AR, ARMA, ARIMA) | sem. 6 | Terminado 2026-12-19 |
| 07 | Redes neuronales y visión | sem. 7 | Terminado 2026-12-19 |
| 08 | Sistemas de recomendación | sem. 8 | Terminado 2026-12-19 |
| 09 | Agentes y RAG | sem. 11–12 | Terminado 2026-12-19 |
| 10 | Ética e IA responsable | módulo autónomo | Terminado 2026-12-19 |
| 11 | Claude y la API de Anthropic | módulo autónomo | Terminado 2026-12-27 (llamadas apagadas) |
| 12 | Llevar un modelo a producción | — | Terminado 2026-12-27 |

El teorema del límite central y los intervalos de confianza están en Python 07.1 (2026-12-27).

## Plan original de los cuadernos 04 a 10

Se conserva como registro. Los casos finales: 04 perfiles de municipios; 05 vecindad y coincidencias entre
departamentos; 06 reportes mensuales; 07 EuroSAT; 08 municipio × tipo de emergencia; 09 Ley 1523 de 2012;
10 auditoría del modelo del 02 y simulaciones. El 07 necesita torch y torchvision; el 09, sentence-transformers.

### 04 Aprendizaje no supervisado
- Temario: PCA, MDS, t-SNE; k-medias, mezclas gaussianas, jerárquico, DBSCAN.
- Caso propuesto: **perfiles de municipios** según su historia de emergencias 2019–2025. Una fila por municipio
  (1 122) y como variables la proporción de reportes de cada tipo de evento, la estacionalidad (fracción por mes o
  por temporada), la frecuencia, las personas afectadas por reporte y la sensibilidad al ONI.
- Ideas: escalar antes de PCA; varianza explicada y cargas; t-SNE solo para visualizar (las distancias entre
  grupos no significan nada); elegir k con silueta y codo; comparar k-medias con mezclas gaussianas (BIC);
  dendrograma; DBSCAN con coordenadas para encontrar núcleos espaciales; mapa de los grupos.
- Evaluación honesta: estabilidad de los grupos con *bootstrap* o con semillas distintas (índice de Rand ajustado).

### 05 Redes y grafos
- Temario: matriz de adyacencia, densidad, distribución de grados; centralidad de grado, de vector propio, de
  cercanía y de intermediación; Louvain y modularidad.
- Caso propuesto (por decidir): red de municipios que comparten un mismo evento (misma fecha y tipo, o
  municipios vecinos afectados juntos), o la red vial y de adyacencia municipal (vecindad de polígonos del MGN, ya
  disponibles con `ungrd.cargar_municipios()`). La adyacencia es más limpia; la coocurrencia es más interesante.
- Librería: networkx (revisar que esté en el venv del libro).

### 06 Series de tiempo
- Temario: estacionariedad, transformaciones, autocorrelación (ACF y PACF), AR y ARMA, pronóstico.
- Caso: serie nacional mensual de emergencias o de incendios, y una de lluvia (copia de Open-Meteo en
  `python/datos/`). Comparar con las líneas base y con el modelo del 01; validación de origen móvil.
- Ojo: 2024 es atípico (casi 7 800 incendios contra 3 300 en 2023). statsmodels: ARIMA, SARIMAX, prueba ADF y KPSS.

### 07 Redes neuronales y visión
- Temario: neuronas, activación, entropía cruzada, descenso de gradiente, SGD y mini-lotes; CNN; transferencia de
  aprendizaje, aumento de datos, aprendizaje contrastivo; convoluciones sobre grafos.
- Caso propuesto: un perceptrón multicapa escrito en NumPy para entender el gradiente y luego PyTorch; una CNN
  con transferencia de aprendizaje para clasificar imágenes satelitales (por ejemplo, Sen1Floods11 o EuroSAT, que
  tienen licencia abierta).
- Ojo: el venv del libro no tiene PyTorch; en local se ejecuta en CPU, así que la base de datos y el modelo deben
  ser pequeños (o dejar celdas que solo corren en Colab con GPU).

### 08 Sistemas de recomendación
- Temario: métricas, dispersión, datos que cambian en el tiempo; por contenido, filtrado colaborativo,
  estimación de matrices (umbral de valores singulares), enfoques neuronales.
- Es el tema que menos encaja con la gestión del riesgo. Ideas: recomendar documentos o fuentes del índice
  RAG-GRD, o recomendar a cada municipio las medidas o capacidades que tienen municipios parecidos.

### 09 Agentes y RAG
- Temario: de LLM reactivos a agentes; memoria, planificación y herramientas; sistemas multiagente con
  enrutamiento; RAG adaptativo; evaluación con precisión de herramientas, ROUGE, BERTScore y LLM como juez.
- Caso propuesto: un agente que consulta documentos de gestión del riesgo, apoyado en la experiencia de
  RAG-GRD (índice FTS5 local, consulta bilingüe). Construirlo con código, no con una herramienta como
  Antigravity, y evaluarlo con un conjunto de preguntas con respuesta conocida.
- Ojo: usar los modelos Claude vigentes (cargar la skill `claude-api` antes de escribir código) y cuidar que el
  cuaderno corra en Colab sin exponer claves.

### 10 Ética e IA responsable
- Temario: ética en el ciclo de vida, sesgos y su mitigación, causalidad, privacidad, interdependencias, valores.
- Material propio que sirve de ejemplo: el subregistro de emergencias (municipios con menos capacidad de
  reporte), la fuga de información de Fundamentos 07, el umbral por costos del 02 y el ONI que memoriza
  meses del 03.

## Convenciones (aplicar en cada cuaderno)

- Generador `aprendizaje/_fuentes/aNN_<tema>.py` con `Cuaderno` (de `python/_fuentes/nb.py`); `comun.py` carga
  `CARGAR_UNGRD` de `fundamentos/_fuentes/comun.py` por ruta (los dos módulos se llaman `comun`).
- Ejecutar con el venv del libro, nunca con el kernel de Anaconda:
  `V=~/.local/share/venvs/data-science-book; PATH=$V/bin:$PATH JUPYTER_PATH=$V/jupyter-path bash aprendizaje/_fuentes/construir.sh aNN_<tema>`
- Estructura del cuaderno: bloque `{important}` de objetivos, «usted», secciones numeradas, ejercicios con
  `nb.ejercicio()` y `nb.solucion()`, tabla de resumen, enlace al siguiente cuaderno y sección «Fuentes».
- Datos: `ungrd.cargar_emergencias()`, `cargar_divipola()`, `cargar_oni()`, `cargar_municipios()`. Prueba honesta
  = 2025; entrenamiento hasta 2024; validación cruzada temporal de origen móvil; comparar siempre con una
  línea base.
- Trampas ya vistas: el k-fold al azar y el OOB son optimistas con datos agrupados en el tiempo; el ONI mensual
  identifica meses concretos; 2024 tiene casi el doble de incendios; `rmse(...)` devuelve `float`.

## Lista de pasos de cada cuaderno

1. Prototipo en el *scratchpad* para conocer las cifras antes de escribir el texto.
2. Escribir el generador, ejecutarlo y leer **todas** las salidas: corregir cada frase que no coincida.
3. Mirar todas las figuras (extraer los PNG del `.ipynb`).
4. Para cambiar solo texto después de ejecutar: reemplazar en el generador **y** en el `.ipynb` a la vez.
5. Registrar el cuaderno en `myst.yml`, en la tabla de `aprendizaje/00-aprendizaje-automatico-e-ia.md`
   («Disponible» y enlace) y en la tarjeta de `README.md` (contador y descripción).
6. `myst build --html` sin avisos nuevos (los de identificadores de celda duplicados son conocidos).
7. Desplegar solo con orden del usuario: `gh auth switch --user mromerot && gh auth setup-git` **en un comando
   aparte** (el *hook* revisa la cuenta antes de ejecutar), `git fetch`, commit, push, esperar Actions y abrir
   la página publicada.
