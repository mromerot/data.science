---
title: Docker frente a máquinas virtuales
short_title: 2. Docker vs. VMs
subtitle: Diferencias de arquitectura, rendimiento, aislamiento y cuándo conviene cada una
authors:
  - name: Mauricio Romero T.
date: 2026-12-19
---

:::{important} Objetivos
Al terminar esta página podrá distinguir la arquitectura de un contenedor Docker frente a la de una máquina virtual tradicional, comparar su consumo de recursos y decidir cuándo conviene usar cada tecnología (o combinarlas).
:::

## Dos formas distintas de aislar entornos

Tanto las **máquinas virtuales (VM)** como los **contenedores Docker** buscan aislar aplicaciones y sus dependencias del resto del computador. La diferencia está en **qué capa virtualizan**:

- Una **máquina virtual** virtualiza el **hardware**. Un **hipervisor** (como VirtualBox, VMware o KVM) le presenta a cada VM su propia CPU, memoria, disco y red virtuales. Puede funcionar sobre el sistema operativo anfitrión, como VirtualBox, o directamente sobre el hardware, como VMware ESXi. Dentro de cada VM debe instalarse un **sistema operativo invitado completo** con su propio núcleo (*kernel*).
- Un **contenedor Docker** realiza **virtualización a nivel de sistema operativo**. No virtualiza hardware ni arranca un segundo sistema operativo: todos los contenedores **comparten el kernel** del anfitrión Linux. El mismo kernel los aísla con dos mecanismos: los *namespaces* separan procesos, red y archivos, y los *cgroups* limitan CPU y memoria.

```{mermaid}
flowchart TB
    subgraph VM["Máquina virtual (VM)"]
        direction TB
        V1["App + dependencias"] --> V2["SO invitado completo, con su kernel"]
        V2 --> V3["Hipervisor (VirtualBox, KVM, VMware)"]
        V3 --> V4["SO anfitrión + hardware"]
    end
    subgraph DC["Contenedor Docker"]
        direction TB
        D1["App + dependencias"] --> D2["Docker Engine"]
        D2 --> D3["SO anfitrión (kernel compartido) + hardware"]
    end
```

:::{iframe} https://www.youtube.com/embed/BUYRuiC-yEA
:width: 100%
¿Docker o máquina virtual? Diferencia y cuál usar (canal Cultura DevOps, agosto de 2026). Comparación breve en español sobre cuándo elegir contenedores y cuándo máquinas virtuales.
:::

## Explicación visual de la arquitectura

El siguiente video muestra cómo interactúan el hipervisor, el kernel y los contenedores, y por qué compartir el kernel reduce el peso y el tiempo de arranque:

:::{iframe} https://www.youtube.com/embed/mFi4OU4W2J8
:width: 100%
Docker vs Virtual Machines, Explained Simply (canal Learn Time, diciembre de 2026, en inglés). Explicación visual de hipervisores, kernels y contenedores.
:::

## Comparación directa

| Criterio | Máquina virtual (VM) | Contenedor Docker |
| --- | --- | --- |
| **Nivel de virtualización** | Hardware completo + sistema operativo propio | Sistema operativo (comparte el kernel del anfitrión) |
| **Tamaño típico** | Varios **gigabytes (GB)** por imagen de disco | Desde decenas de **megabytes (MB)**; las imágenes de ciencia de datos pueden llegar a varios GB |
| **Tiempo de arranque** | De decenas de segundos a **minutos** (inicia todo el SO invitado) | **Segundos** o menos (inicia solo el proceso de la app) |
| **Consumo de RAM y CPU** | Mayor: cada SO invitado consume recursos propios y suele tener memoria asignada | Menor: consume lo que usan sus procesos |
| **Densidad** | Pocas VM simultáneas en un mismo computador | Muchos contenedores en la misma máquina, según lo que ejecute cada uno |
| **Aislamiento y seguridad** | Más fuerte (cada VM tiene su kernel) | Más débil (una falla del kernel compartido puede afectar a todos los contenedores) |
| **Sistemas operativos** | Puede correr Windows dentro de Linux o viceversa | Contenedores Linux sobre un kernel Linux (en macOS y Windows, dentro de una VM ligera). También hay contenedores Windows, que solo corren en Windows |
| **Portabilidad** | Pesada; depende del formato del hipervisor | Alta; la misma imagen corre en portátil, servidor o nube si coincide la arquitectura del procesador |

## ¿Son rivales o se complementan?

En la práctica **se complementan**. De hecho, si usa Docker Desktop en macOS o Windows ya está combinando ambas: sus contenedores corren dentro de una máquina virtual Linux.

- **Cuándo usar Docker:** cuando quiere empaquetar código, notebooks, modelos o servicios con sus dependencias exactas, compartir entornos reproducibles o ejecutar varios proyectos en paralelo con poco consumo de memoria.
- **Cuándo usar una máquina virtual:** cuando necesita otro sistema operativo (por ejemplo, software exclusivo de Windows desde macOS o Linux), un aislamiento estricto a nivel de kernel (por ejemplo, para ejecutar código en el que no confía) o servidores completos.
- **Cómo se combinan en la nube:** en plataformas como AWS, Google Cloud o Azure es habitual alquilar una **máquina virtual** (por ejemplo, una instancia con GPU) y, dentro de ella, ejecutar **contenedores Docker** para cada experimento o servicio. Así se suma el aislamiento de la VM a la reproducibilidad de Docker.

En la [página 3](03-docker-en-ciencia-de-datos.md) aplicará estas ideas a un proyecto de análisis.

## Fuentes

- Docker. (2026). *What is a container?* <https://docs.docker.com/learn/content/what-is-a-container/>
- Docker. (2026). *Docker Engine security*. <https://docs.docker.com/engine/security/>
