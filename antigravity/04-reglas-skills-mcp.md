---
title: Reglas, skills y MCP
short_title: 4. Reglas, skills y MCP
subtitle: Enseñarle al agente sus convenciones y darle herramientas nuevas
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Objetivos
Al terminar esta página podrá:

- escribir reglas permanentes en `AGENTS.md` y en `.agents/rules/`;
- crear una skill propia;
- conectar servidores MCP, como el de Colab, para que el agente use herramientas externas.
:::

Las tres herramientas responden a preguntas distintas:

| Herramienta | Qué le dice al agente | Ejemplo |
| --- | --- | --- |
| **Regla** | *Cómo* trabajar siempre en este proyecto | «Nunca modifiques `datos/crudos/`.» |
| **Skill** | *Cómo* hacer una tarea concreta, cuando se necesite | «Así se hace un informe de calidad de datos.» |
| **Servidor MCP** | *Con qué* herramientas externas cuenta | Ejecutar celdas en Colab o consultar una base de datos. |

## Reglas

### Dónde van

Según la página de [reglas](https://antigravity.google/docs/rules):

| Alcance | Archivos |
| --- | --- |
| **Proyecto** (se leen en cada nivel hasta la raíz del repositorio) | `AGENTS.md`, `GEMINI.md`, `.agents/AGENTS.md`, `.agents/GEMINI.md` y `.agents/rules/*.md` |
| **Globales** (para todos sus proyectos) | `~/.gemini/AGENTS.md`, `~/.gemini/GEMINI.md` y `~/.gemini/config/rules/*.md` |

`AGENTS.md` es un formato abierto que también leen otros agentes. Si su proyecto lo tiene, sirve igual en Antigravity, Codex, Claude Code (mediante su `CLAUDE.md`) y otros.

### Ejemplo de `AGENTS.md` para un proyecto de análisis

```markdown
# Proyecto: emergencias UNGRD 2025

## Datos
- `datos/crudos/` es de solo lectura. Las versiones limpias van en `datos/procesados/`.
- Fuente: https://www.datos.gov.co/d/2343-nuqp (Emergencias UNGRD V2).
- Las columnas de dinero vienen como texto ("$ 0.00"): conviértelas antes de sumar.

## Código
- Python con pandas, matplotlib y seaborn. No instales otros paquetes sin preguntar.
- Cada cuaderno debe correr de principio a fin con
  `jupyter nbconvert --to notebook --execute --inplace`.
- Textos, títulos de gráficos y comentarios en español.

## Verificación
- Al terminar, informa el número de filas usadas y compara los totales con la fuente.
```

### Reglas con activación

Los archivos de `.agents/rules/` llevan un encabezado YAML con el campo **`trigger`**, que dice cuándo se aplica la regla:

| `trigger` | La regla se aplica… | Campo adicional |
| --- | --- | --- |
| `always_on` | siempre | — |
| `model_decision` | cuando el agente juzga que es pertinente | `description` (obligatorio) |
| `glob` | cuando se trabaja con archivos que cumplen un patrón | `globs` (obligatorio) |
| `manual` | solo cuando usted la menciona | — |

```markdown
---
trigger: glob
globs: "**/*.ipynb"
---
- La primera celda de cada cuaderno es Markdown con título, objetivo, fuente de datos y fecha.
- Fija la semilla aleatoria (`random_state=42`) en todo muestreo o modelo.
- Todos los gráficos llevan título, ejes con unidades y fuente de los datos.
```

:::{warning} Límites
Un archivo de reglas no puede pasar de 24 000 bytes. Las reglas activas siempre y las globales comparten un presupuesto de 20 000 tokens. Si un archivo tiene un `trigger` ausente o inválido, **se ignora sin aviso**.
:::

Las reglas se gestionan en la App en **Customizations → Installed → Skills & Rules**, y en el IDE en el menú **…** del panel del agente → **Customizations → Rules**.

## Skills

Una **skill** es una carpeta con un archivo `SKILL.md`: instrucciones para una tarea concreta, que pueden ir acompañadas de scripts, ejemplos y plantillas. El agente solo ve la **descripción** de cada skill y carga el contenido completo cuando la tarea lo requiere ([skills](https://antigravity.google/docs/skills/)).

Ubicación:

- Del proyecto: `.agents/skills/<nombre>/`
- Globales: `~/.gemini/config/skills/<nombre>/`

```text
informe-calidad-datos/
├── SKILL.md          ← obligatorio
├── scripts/          ← opcional: código que la skill ejecuta
├── examples/         ← opcional: ejemplos de resultado
└── resources/        ← opcional: plantillas o esquemas
```

```markdown
---
name: informe-calidad-datos
description: Revisa la calidad de un conjunto de datos tabular (faltantes, duplicados,
  tipos, rangos, categorías raras) y escribe un informe en Markdown. Úsala cuando el
  usuario pida revisar, auditar o perfilar datos antes de analizarlos.
---

# Informe de calidad de datos

1. Carga el archivo con pandas y registra filas y columnas.
2. Para cada columna informa: tipo, % de faltantes, valores únicos y, si es numérica,
   mínimo, máximo y valores atípicos (regla de 1,5 × RIC).
3. Busca filas duplicadas y fechas fuera de rango.
4. Escribe `salidas/calidad_datos.md` con una tabla por columna y una lista de
   problemas ordenada por gravedad. No corrijas los datos: solo informa.
```

La descripción es lo más importante: debe decir **qué hace** la skill y **cuándo usarla**. En la CLI, cada skill se vuelve un comando (`/informe-calidad-datos`); después de crear una, ejecute `/skills reload`.

## Servidores MCP

El [Protocolo de Contexto de Modelo](https://modelcontextprotocol.io/) (MCP) conecta al agente con herramientas externas: bases de datos, GitHub, Colab o la documentación de Google ([MCP](https://antigravity.google/docs/mcp)).

### Agregar un servidor desde la App

1. Abra **Customizations → Installed → MCP Servers**.
2. Pulse **Add MCP Server** (**+**), busque el servidor y pulse **Add**.
3. Si el servidor pide autorización, pulse **Authenticate**.
4. Cada servidor tiene un menú (⋮) para reiniciarlo (**Restart**), desactivarlo (**Disable**) o borrarlo (**Delete**).

### Agregarlo con un archivo de configuración

La configuración se guarda en `~/.gemini/config/mcp_config.json` (global) o en `.agents/mcp_config.json` (del proyecto). Ejemplo con el **servidor MCP de Colab**:

```json
{
  "mcpServers": {
    "colab-mcp": {
      "command": "uvx",
      "args": ["git+https://github.com/googlecolab/colab-mcp"],
      "timeout": 30000
    }
  }
}
```

Requiere tener [`uv`](https://docs.astral.sh/uv/) instalado (`pip install uv`).

:::{note}
Antigravity usa `timeoutSeconds` en lugar de `timeout`: la segunda clave viene del ejemplo del repositorio de Colab, escrito para otros agentes. Si el servidor tarda en conectar, use `"timeoutSeconds": 60`. Los valores por defecto de Antigravity son 300 segundos para conectar y 180 por llamada a una herramienta.
:::

### Plugins: skill y servidor en un solo paso

Un **plugin** empaqueta skills y servidores MCP. Dos ejemplos útiles:

```bash
# Colab: skill colab-operator + servidor MCP de Colab
agy plugin install https://github.com/googlecolab/google-colab-cli

# Documentación de Google para desarrolladores (sin clave de API)
agy plugin install google-developer-knowledge
```

:::{warning} Instale solo lo que conoce
Un servidor MCP o un plugin ejecuta código en su computador y le da poderes nuevos al agente. Instale solo los de fuentes oficiales o que haya revisado, y mantenga el preajuste **Request Review** para las llamadas MCP.
:::

## Fuentes

- Google. (2026). *Rules*. <https://antigravity.google/docs/rules>
- Google. (2026). *Skills*. <https://antigravity.google/docs/skills/>
- Google. (2026). *MCP*. <https://antigravity.google/docs/mcp>
- Google Colab. (2026). *colab-mcp* [repositorio]. <https://github.com/googlecolab/colab-mcp>
