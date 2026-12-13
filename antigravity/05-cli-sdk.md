---
title: Antigravity desde la terminal y desde Python
short_title: 5. CLI y SDK
subtitle: El agente en la terminal (agy) y agentes propios con el SDK de Python
authors:
  - name: Mauricio Romero T.
date: 2026-12-12
---

:::{important} Objetivos
Al terminar esta página podrá:

- instalar la CLI `agy` y trabajar con ella en modo interactivo y no interactivo;
- revisar los cambios desde la terminal;
- escribir un agente mínimo en Python con el SDK.
:::

## La CLI: `agy`

### Instalación

| Sistema | Comando |
| --- | --- |
| macOS y Linux | `curl -fsSL https://antigravity.google/cli/install.sh \| bash` |
| Windows (PowerShell) | `irm https://antigravity.google/cli/install.ps1 \| iex` |

El binario queda en `~/.local/bin/agy`. Compruebe la instalación con `agy --version`. En el primer arranque, la CLI pregunta el esquema de color, el modo de pantalla (**Alt-Screen** o **Inline**) y si confía en la carpeta de trabajo ([guía de inicio](https://antigravity.google/docs)).

:::{tip} Lea antes de ejecutar
Un comando `curl … | bash` ejecuta un script descargado de internet. Este es el instalador oficial, pero conviene abrir primero la URL en el navegador y leerlo.
:::

### Primera sesión

```bash
mkdir agy-demo && cd agy-demo
agy
```

Dentro de la sesión, escriba por ejemplo:

```text
Escribe un script de Python que descargue
https://www.datos.gov.co/resource/2343-nuqp.csv?$limit=200 y muestre las 5
emergencias con más familias afectadas.
```

- El agente pide permiso para crear archivos o ejecutar comandos: {kbd}`y` acepta, {kbd}`n` rechaza.
- `/diff` abre el visor de diferencias, con las vistas **All Changes**, **Per Turn** y **Commit Tree**.
- {kbd}`Ctrl+R` abre la revisión de artefactos.
- {kbd}`Ctrl+D` o `/exit` cierra la sesión.

### Modos de uso

| Comando | Qué hace |
| --- | --- |
| `agy` | Sesión interactiva en la carpeta actual |
| `agy -i "instrucción"` | Sesión interactiva que empieza con una instrucción |
| `agy -p "instrucción"` | **Modo no interactivo**: ejecuta, imprime la respuesta y termina. Con `--output-format json` la salida es JSON. |
| `agy models` | Lista los modelos disponibles para su cuenta |
| `agy usage` | Muestra el consumo de cuota |
| `agy mcp add/list/remove` | Administra servidores MCP |
| `agy plugin install <origen>` | Instala un plugin |

### Comandos y teclas dentro de la sesión

| Comando o tecla | Qué hace |
| --- | --- |
| `/model` | Cambia el modelo |
| `/effort` | Cambia el nivel de razonamiento |
| `/permissions` | Muestra y edita las reglas de permisos |
| `/mcp` | Abre el administrador de servidores MCP |
| `/usage` | Muestra el consumo de cuota |
| `/agents` | Muestra los agentes |
| {kbd}`Shift+Tab` | Cambia el modo de ejecución (por ejemplo, *auto* o *accept-edits*) |
| {kbd}`Ctrl+C` | Interrumpe al agente |

Fuente: [referencia de la CLI](https://antigravity.google/docs/cli/reference/).

### Ejemplo: un informe automático

El modo `-p` permite incluir al agente en un script o en una tarea programada:

```bash
agy -p "Lee datos/crudos/emergencias_2025.csv y escribe en salidas/resumen.md \
un resumen de 10 líneas: totales, eventos más frecuentes y departamentos más \
afectados. No modifiques ningún otro archivo."
```

:::{warning}
En modo no interactivo nadie aprueba las acciones del agente en el momento. Use permisos estrictos (página 2) y **no** use la opción que omite todas las confirmaciones fuera de una carpeta desechable.
:::

## El SDK de Python

El SDK (`google-antigravity`, en vista previa desde mayo de 2026) permite crear agentes propios con el mismo motor de Antigravity: un agente que revise cada semana un conjunto de datos, uno que prepare borradores de informes, etc. ([SDK quickstart](https://antigravity.google/docs/sdk/quickstart/)).

### Instalación

Requiere Python 3.10 o posterior y una clave de la API de Gemini, que se crea en [Google AI Studio](https://aistudio.google.com/app/apikey):

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install google-antigravity

export GEMINI_API_KEY="su_clave"   # Windows PowerShell: $env:GEMINI_API_KEY = "su_clave"
```

### Su primer agente

Guarde este código como `agente_resumen.py`. Es el ejemplo oficial, con las instrucciones traducidas al español:

```python
import asyncio
from google.antigravity import Agent, LocalAgentConfig


async def main() -> None:
    config = LocalAgentConfig(
        system_instructions="Eres un asistente conciso de análisis de datos. Responde en español.",
    )
    async with Agent(config) as agent:
        response = await agent.chat("Resume el archivo README.md en tres viñetas.")
        print(await response.text())


if __name__ == "__main__":
    asyncio.run(main())
```

```bash
python agente_resumen.py
```

- **Modelo.** El SDK usa por defecto `gemini-4-hydrogen`.
- **Opciones de `LocalAgentConfig`.** Acepta carpetas de trabajo (`workspaces=[...]`), variables de entorno (`env={...}`) y políticas de seguridad. Por ejemplo, `policies=policy.confirm_run_command()` pide confirmación antes de ejecutar comandos.
- **Flujos de varios agentes.** El SDK tiene una API beta de *workflows* para coordinar varios agentes en paralelo o en cadena ([Workflows](https://antigravity.google/docs/sdk/workflows/)).

:::{note} ¿SDK o CLI?
Si solo necesita correr una instrucción desde un script, `agy -p` es más simple. El SDK conviene cuando el agente es **parte de un programa**: usted controla la conversación, lee las respuestas y decide qué hacer con ellas.
:::

## Fuentes

- Google. (2026). *Get started: Antigravity CLI*. <https://antigravity.google/docs>
- Google. (2026). *CLI reference*. <https://antigravity.google/docs/cli/reference/>
- Google. (2026). *SDK quickstart*. <https://antigravity.google/docs/sdk/quickstart/>
- Google. (2026). *SDK workflows*. <https://antigravity.google/docs/sdk/workflows/>
