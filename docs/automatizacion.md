# Automatización: gestor de dependencias y gestor de tareas

Este documento elige, por separado, el gestor de dependencias y el gestor de
tareas de ACAA-SICUE.

La lógica de negocio se implementa con código propio, sin bibliotecas externas,
por lo que el proyecto todavía no tiene dependencias. Por eso, el tiempo de
creación del entorno virtual mide el coste fijo de cada herramienta.

Todas las medidas se han hecho en un Slimbook Excalibur (AMD Ryzen AI 9 365)
con SlimbookOS (Linux 7.0.0) y Python 3.14.4, usando
[hyperfine](https://github.com/sharkdp/hyperfine) 1.19.0 con 10 repeticiones
precedidas de calentamiento. Cada herramienta se instala con el método recomendado en
su documentación. Las órdenes están en
[`objetivo-3/medidas.sh`](objetivo-3/medidas.sh), que ejecuta cada medida en un
entorno limpio, y los resultados en las capturas enlazadas en cada tabla.

## Gestor de dependencias

Instala las dependencias del proyecto y las fija en un lockfile para que todos
instalen las mismas versiones.

### Filtro de selección de candidatos

Solo se escogieron candidatos que:

- leen las tablas `[project]` y `[dependency-groups]` de `pyproject.toml`;
- generan un lockfile que incluye hashes y sirve para varias plataformas.

### Criterios

- Tiempo de instalación.
- Tiempo de crear el entorno virtual a partir del lockfile.

### Candidatos

- [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.13.15
- [PDM](https://pdm-project.org/en/latest/#installation) 2.29.8
- [Poetry](https://python-poetry.org/docs/#installation) 2.5.3

### Resultados

#### **Tiempo de instalación**

Instalación desde cero, sin caché
([`instalacion-dependencias.png`](objetivo-3/instalacion-dependencias.png)).

| | Media ± σ (s) | Mín … máx (s) |
| --- | --- | --- |
| uv | 3,48 ± 2,37 | 2,26 … 9,56 |
| PDM | 20,95 ± 5,82 | 14,96 … 29,31 |
| Poetry | 16,06 ± 4,75 | 11,72 … 24,60 |

#### **Tiempo de creación del entorno virtual**

Creación de un `.venv` nuevo a partir del lockfile, sin caché
([`entorno-virtual.png`](objetivo-3/entorno-virtual.png)).

| | Media ± σ (ms) | Mín … máx (ms) |
| --- | --- | --- |
| uv | 48,2 ± 5,4 | 41,0 … 59,4 |
| PDM | 991,4 ± 65,5 | 902,5 … 1126,5 |
| Poetry | 710,5 ± 9,9 | 695,8 … 725,0 |

### Elección: uv

uv es el más rápido en todas las operaciones medidas.

## Gestor de tareas

Automatiza las tareas del proyecto.

### Filtro de selección de candidatos

Solo se escogieron candidatos que definen las tareas en `pyproject.toml`.

### Criterios

- Tiempo de instalación.
- Tiempo que lleva ejecutar la tarea `check`.

### Candidatos

- [Poe the Poet](https://poethepoet.natn.io/) 0.49.0
  ([instalación](https://poethepoet.natn.io/installation.html))
- [PDM](https://pdm-project.org/en/latest/usage/scripts/) 2.29.8
  ([instalación](https://pdm-project.org/en/latest/#installation))
- [Hatch](https://hatch.pypa.io/latest/config/environment/overview/) 1.18.2
  ([instalación](https://hatch.pypa.io/latest/install/))

### Resultados

#### **Tiempo de instalación**

Instalación desde cero, sin caché
([`instalacion-tareas.png`](objetivo-3/instalacion-tareas.png)).

| | Media ± σ (s) | Mín … máx (s) |
| --- | --- | --- |
| Poe the Poet | 0,60 ± 0,07 | 0,54 … 0,77 |
| PDM | 16,53 ± 4,61 | 12,25 … 25,53 |
| Hatch | 8,63 ± 2,25 | 6,43 … 12,28 |

#### **Tiempo de ejecución de la tarea `check`**

La misma tarea `check` (`python3 -m compileall -q acaa_sicue`) definida en
cada herramienta ([`check.png`](objetivo-3/check.png)).

| | Media ± σ (ms) | Mín … máx (ms) |
| --- | --- | --- |
| Poe the Poet | 107,4 ± 5,7 | 99,5 … 116,7 |
| PDM | 326,6 ± 16,8 | 296,3 … 344,7 |
| Hatch | 144,0 ± 10,4 | 130,5 … 162,3 |

### Elección: Poe the Poet

Poe the Poet es el más rápido en todas las operaciones medidas.
