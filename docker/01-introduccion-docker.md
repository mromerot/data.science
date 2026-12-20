---
title: Introducción a Docker
short_title: 1. Qué es Docker
subtitle: Qué es, qué problema resuelve, sus conceptos clave y para qué se usa
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Objetivos
Al terminar esta página podrá explicar qué es Docker, qué problema resuelve frente al clásico «en mi máquina sí funciona», cuáles son sus piezas fundamentales (`Dockerfile`, imagen, contenedor y registro) y en qué escenarios se utiliza. También podrá instalarlo y ejecutar su primer contenedor.
:::

## ¿Qué es Docker?

**[Docker](https://www.docker.com/)** es una plataforma abierta para desarrollar, empaquetar y ejecutar aplicaciones dentro de unidades ligeras y portables llamadas **contenedores**. Un contenedor agrupa el código de un programa junto con todas sus dependencias (intérprete, bibliotecas, herramientas del sistema y archivos de configuración) para que se comporte de la misma manera en cualquier computador o servidor.

El problema que resuelve es muy común: un proyecto funciona en el portátil de quien lo escribió, pero falla en el computador de un colega o en el servidor de producción porque cambian la versión de Python, una biblioteca del sistema o el sistema operativo. Docker reduce esa fricción porque entrega **el entorno completo junto con el código**.

:::{iframe} https://www.youtube.com/embed/Gjnup-PuquQ
:width: 100%
Docker in 100 Seconds (canal Fireship, agosto de 2020, en inglés). Resumen de qué es Docker, cómo funciona y cuáles son sus conceptos base.
:::

## Conceptos fundamentales

Para trabajar con Docker conviene distinguir cinco piezas:

| Concepto | Qué es | Analogía |
| --- | --- | --- |
| **Dockerfile** | Archivo de texto con instrucciones paso a paso para construir un entorno (sistema base, paquetes, archivos y comando inicial). | La **receta** escrita |
| **Imagen** (*image*) | Plantilla de solo lectura generada a partir de un `Dockerfile`. Contiene el sistema de archivos y las dependencias listas. | El **molde** |
| **Contenedor** (*container*) | Instancia de una imagen. Se puede iniciar, detener, reiniciar y eliminar sin alterar la imagen original. | Un **pastel** hecho con ese molde |
| **Registro** (*registry*) | Servicio donde se almacenan y comparten imágenes. El predeterminado es [Docker Hub](https://hub.docker.com/); otros son [Quay.io](https://quay.io/) y GitHub Container Registry. | Una **biblioteca** de moldes listos |
| **Docker Engine / Desktop** | *Docker Engine* es el motor que construye imágenes y ejecuta contenedores en Linux. *Docker Desktop* lo incluye, con interfaz gráfica, para macOS, Windows y Linux. | La **cocina** donde se hornea |

### Flujo de trabajo típico

```{mermaid}
flowchart LR
    A["Dockerfile (receta)"] -->|"docker build"| B["Imagen (plantilla de solo lectura)"]
    B -->|"docker run"| C["Contenedor (proceso aislado)"]
    B -->|"docker push"| D["Registro (Docker Hub, Quay.io)"]
    D -->|"docker pull"| B
```

1. **Escribir o elegir una base:** usted redacta un `Dockerfile` o descarga una imagen ya construida desde un registro (por ejemplo, `python:3.14-slim` de Docker Hub o `quay.io/jupyter/datascience-notebook` de Quay.io).
2. **Construir la imagen:** `docker build` ejecuta las instrucciones del `Dockerfile` por capas y guarda el resultado localmente.
3. **Ejecutar el contenedor:** `docker run` crea una instancia aislada a partir de la imagen. Puede lanzar varios contenedores independientes desde la misma imagen.
4. **Compartir:** `docker push` sube la imagen a un registro para que otras personas la descarguen con `docker pull` y obtengan el mismo entorno.

## ¿Para qué se usa Docker?

Docker nació en la ingeniería de software, pero hoy se utiliza en muchos flujos técnicos que requieren entornos consistentes:

- **Estandarización de equipos de trabajo:** todo el equipo programa y prueba con las mismas versiones del lenguaje, las bibliotecas y las herramientas, sin configurar cada computador a mano.
- **Aislamiento de proyectos:** permite tener en la misma máquina un proyecto que exige Python 3.9 con dependencias antiguas y otro con Python 3.14, sin conflictos entre ellos ni cambios en el sistema operativo.
- **Despliegue portable (del portátil a la nube):** la imagen que prueba en su computador se puede desplegar en servidores propios o en la nube (AWS, Google Cloud, Azure), siempre que la arquitectura del procesador coincida (vea la nota al final de esta página).
- **Arquitecturas con múltiples servicios:** mediante **Docker Compose**, un solo archivo YAML levanta a la vez una aplicación web, una base de datos (como PostgreSQL) y un servicio de caché o tablero analítico.
- **Integración y entrega continua (CI/CD):** plataformas como GitHub Actions permiten ejecutar las pruebas dentro de un contenedor limpio con cada cambio del repositorio.

## Primeros pasos: instalación y verificación

Descargue **Docker Desktop** desde <https://www.docker.com/products/docker-desktop/> o, en Linux, instale **Docker Engine** con el [gestor de paquetes de su distribución](https://docs.docker.com/engine/install/):

| Sistema | Opción recomendada | Notas |
| --- | --- | --- |
| **macOS** | Docker Desktop (`.dmg`, Apple Silicon o Intel) | Funciona en la versión actual de macOS y las dos anteriores. Ejecuta los contenedores en una máquina virtual Linux ligera, que administra por usted. |
| **Windows** | Docker Desktop (`.exe` con backend **WSL 2**) | Requiere Windows 10 (22H2) u 11 de 64 bits y el Subsistema de Windows para Linux (WSL 2) habilitado. |
| **Linux** | Docker Engine (paquete nativo) o Docker Desktop | Con Docker Engine, los contenedores usan directamente el kernel del sistema. Docker Desktop usa una máquina virtual también en Linux. |

:::{warning} Licencia de Docker Desktop
Docker Desktop es gratuito para uso personal, educación, proyectos de código abierto no comerciales y empresas pequeñas (menos de 250 empleados **y** menos de 10 millones de dólares de ingresos anuales). Las **entidades de gobierno** y las organizaciones más grandes necesitan una suscripción de pago ([condiciones](https://docs.docker.com/subscription/desktop-license/)). Docker Engine, en Linux, es de código abierto y no tiene esa restricción.
:::

Una vez instalado, abra Docker Desktop (en macOS y Windows, el motor solo funciona con la aplicación abierta). Luego abra una terminal y compruebe que todo funciona ejecutando el contenedor de prueba oficial:

```bash
docker --version
docker run --rm hello-world
```

Si ve el mensaje `Hello from Docker!`, la instalación funciona. La opción `--rm` elimina el contenedor apenas termina, para que no se acumulen contenedores detenidos.

### Comandos esenciales

| Comando | Qué hace |
| --- | --- |
| `docker pull python:3.14-slim` | Descarga una imagen. |
| `docker images` | Lista las imágenes guardadas en su computador. |
| `docker ps` | Lista los contenedores en ejecución (`docker ps -a` incluye los detenidos). |
| `docker logs <contenedor>` | Muestra lo que imprimió un contenedor. |
| `docker exec -it <contenedor> bash` | Abre una terminal dentro de un contenedor en ejecución. |
| `docker stop <contenedor>` | Detiene un contenedor. |
| `docker rmi <imagen>` | Elimina una imagen. |
| `docker system df` | Muestra cuánto disco ocupa Docker. |

:::{note} Arquitectura del procesador
Las imágenes se construyen para una arquitectura: `arm64` en los Mac con Apple Silicon, `amd64` en la mayoría de los PC y servidores. Las imágenes oficiales suelen publicarse para ambas. Si construye una imagen en un Mac con Apple Silicon para un servidor `amd64`, indíquelo con `docker build --platform linux/amd64`.
:::

## Ruta de esta sección

| Página | Qué aprenderá |
| --- | --- |
| [2. Docker frente a máquinas virtuales](02-docker-vs-maquinas-virtuales.md) | En qué se diferencian, cuántos recursos consumen y cuándo conviene cada una. |
| [3. Docker en ciencia de datos](03-docker-en-ciencia-de-datos.md) | Abrir Jupyter en un contenedor y escribir el `Dockerfile` de un proyecto de análisis. |

## Fuentes

- Docker. (2026). *What is a container?* <https://docs.docker.com/learn/content/what-is-a-container/>
- Docker. (2026). *Install Docker Desktop on Mac*. <https://docs.docker.com/desktop/setup/install/mac-install/>
- Docker. (2026). *Install Docker Desktop on Windows*. <https://docs.docker.com/desktop/setup/install/windows-install/>
- Docker. (2026). *Docker Desktop license agreement*. <https://docs.docker.com/subscription/desktop-license/>
