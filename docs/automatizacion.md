# Automatización: gestor de dependencias y gestor de tareas

Este documento elige, por separado, el gestor de dependencias y el gestor de
tareas de ACAA-SICUE.

La lógica de negocio se implementa con código propio, sin bibliotecas externas,
por lo que el proyecto todavía no tiene dependencias. Por eso, el tiempo de
creación del entorno virtual mide el coste fijo de cada herramienta.

Todas las medidas se han hecho en un Slimbook Excalibur (AMD Ryzen AI 9 365)
con SlimbookOS (Linux 7.0.0) y Python 3.14.4, con cada herramienta instalada en
el espacio del usuario. Las órdenes usadas y sus resultados están en
[`docs/img/`](img/).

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

- [uv](https://docs.astral.sh/uv/) 0.13.15
- [PDM](https://pdm-project.org/en/latest/) 2.29.8
- [Poetry](https://python-poetry.org/docs/) 2.5.3

### Resultados

#### **Tiempo de instalación**

Mediana de 10 repeticiones, en segundos, de la instalación de la herramienta
con su instalador oficial
([`o3-instalacion-dependencias.png`](img/o3-instalacion-dependencias.png)).

| | Instalación (s) |
| --- | --- |
| uv | 2,64 |
| PDM | 10,77 |
| Poetry | 12,25 |

#### **Tiempo de creación del entorno virtual**

Mediana de 10 repeticiones, en segundos, de la creación de un `.venv` nuevo a
partir del lockfile
([`o3-entorno-virtual.png`](img/o3-entorno-virtual.png)).

| | Entorno virtual (s) |
| --- | --- |
| uv | 0,01 |
| PDM | 0,53 |
| Poetry | 1,04 |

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
- [PDM](https://pdm-project.org/en/latest/usage/scripts/) 2.29.8
- [Hatch](https://hatch.pypa.io/latest/config/environment/overview/) 1.18.2

### Resultados

#### **Tiempo de instalación**

Mediana de 10 repeticiones, en segundos, de la instalación de la herramienta
([`o3-instalacion-tareas.png`](img/o3-instalacion-tareas.png)). Poe the Poet y
PDM se instalan con `uv tool install`, ya que uv es el gestor de dependencias
elegido; por eso PDM tarda menos aquí que en la tabla anterior.

| | Instalación (s) |
| --- | --- |
| Poe the Poet | 0,62 |
| PDM | 2,60 |
| Hatch | 8,25 |

#### **Tiempo de ejecución de la tarea `check`**

Mediana de 10 repeticiones, en milisegundos, de la tarea `check`
(`uv run --no-sync python -m compileall -q acaa_sicue`)
([`o3-check.png`](img/o3-check.png)).

| | `check` (ms) |
| --- | --- |
| Poe the Poet | 113 |
| PDM | 353 |
| Hatch | 159 |

### Elección: Poe the Poet

Poe the Poet es el más rápido en todas las operaciones medidas.
