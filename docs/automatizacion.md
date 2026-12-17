# Automatización: gestor de dependencias y gestor de tareas

Este documento compara gestores de dependencias y gestores de tareas para
ACAA-SICUE con criterios objetivos medidos sobre el propio proyecto, y justifica
la elección.

## Punto de partida

La lógica de negocio se implementa con código propio, sin bibliotecas externas,
por lo que el proyecto no tiene dependencias de ejecución. La única dependencia
es de desarrollo: **pytest**, para los tests. Con tan pocas dependencias, lo
que tarda cada herramienta en instalarlas en el equipo de desarrollo pesa poco.
Pesan más:

- que siga los estándares de Python;
- que no aumente la deuda técnica: que sea estable y no dependa de funciones
  experimentales;
- lo que cuesta instalarla y usarla desde cero en un contenedor y en la
  integración continua (objetivos 5 y 6).

## Criterios

Se han usado criterios que se pueden medir o comprobar:

- **Estándares:** si lee la tabla `[project]` (PEP 621) y los grupos de
  dependencias (PEP 735), si el lockfile incluye hashes y sirve para varias
  plataformas, y si puede exportar al formato estándar `pylock.toml` (PEP 751).
- **Instalación desde cero:** tiempo de instalar la herramienta y las
  dependencias y de ejecutar `check` en un contenedor limpio.
- **Rendimiento en el equipo de desarrollo:** tiempo de resolver las
  dependencias (lock) y de instalarlas desde el lockfile con la caché vacía y
  con la caché llena.
- **Coste del gestor de tareas:** tiempo que añade a cada tarea y tiempo de
  instalarlo en un contenedor limpio.

## Candidatos

- **Gestores de dependencias:** pip + venv (referencia sin gestor dedicado),
  uv, PDM, Poetry y Hatch.
- **Gestores de tareas:** Poe the Poet y las tareas integradas de PDM y Hatch.

La guía de la PyPA nombra también pip-tools y Pipenv como herramientas para
generar lockfiles ([Tool recommendations][pypa-tools]). Se han descartado sin
medirlas por el criterio de estándares:

- **pip-tools** genera un lockfile distinto para cada sistema operativo y
  versión de Python ([README][pip-tools]).
- **Pipenv** declara las dependencias en su propio formato, `Pipfile`, en lugar
  de la tabla `[project]` de `pyproject.toml` ([documentación][pipfile]).

[pypa-tools]: https://packaging.python.org/en/latest/guides/tool-recommendations/
[pip-tools]: https://github.com/pypa/pip-tools
[pipfile]: https://pipenv.pypa.io/en/latest/pipfile.html

## Cómo se ha medido

- **Equipo:** Slimbook Excalibur con SlimbookOS (AMD Ryzen AI 9 365, Linux
  7.0.0), Python 3.14.4.
- **Versiones:** pip 26.3.1, uv 0.13.15, PDM 2.29.8, Poetry 2.5.3, Hatch 1.18.2
  y Poe the Poet 0.49.0, cada una instalada en su propio entorno virtual en el
  espacio del usuario.
- **Repeticiones:** el lock y la instalación se han repetido 5 veces, y la
  tarea `check` 10 veces. Se da la mediana.
- **Contenedor:** imagen `python:3.14-slim` (Python 3.14.11), 5 repeticiones,
  cada una en un contenedor nuevo y sin caché. Cada herramienta se instala con
  pip, porque la imagen no trae `curl` para los instaladores oficiales, y las
  dependencias se instalan desde el lockfile, sin el propio proyecto. Para pip
  se usa la variante más rápida: un venv sin pip propio
  (`python -m venv --without-pip`) en el que instala el pip de la imagen.

Hatch se ha medido con una configuración distinta de la que trae por defecto,
`locked = true` e `installer = "uv"`. Sin ella no genera un lockfile o no lo
puede aplicar, y sin lockfile no se puede comparar con las demás.

## Resultados

### Rendimiento

Mediana en segundos. «Lock» es resolver con la caché vacía; «instalar» es
instalar desde el lockfile en un `.venv` nuevo, con la caché vacía o llena.

| | Lock | Instalar (vacía) | Instalar (llena) |
| --- | --- | --- | --- |
| pip + venv | 0,73 | 3,24 | 1,79 |
| uv | 0,30 | 0,71 | 0,01 |
| Hatch | 0,43 | 1,78 | 0,64 |
| Poetry | 0,88 | 1,21 | 0,70 |
| PDM | 0,88 | 2,43 | 1,21 |

![Tiempos de lock e instalación](img/o3-tempos.png)

### Coste del gestor de tareas

Mediana en milisegundos de la misma tarea, `python -m compileall -q acaa_sicue`.
La fila «tarea `check` del proyecto» es la configuración de ACAA-SICUE, en la
que Poe the Poet lanza la orden con `uv run --no-sync`.

| | ms |
| --- | --- |
| Sin gestor | 31 |
| Poe the Poet | 106 |
| Poe the Poet, tarea `check` del proyecto | 105 |
| `uv run` + Poe the Poet | 109 |
| Hatch | 130 |
| PDM | 276 |

![Coste de cada gestor de tareas](img/o3-tarefas.png)

### Estándares: lockfiles

Todas las herramientas leyeron el mismo `pyproject.toml` (PEP 621 y PEP 735) y
generaron lockfiles con hashes SHA-256.

Para saber si un lockfile sirve para varias plataformas se ha usado colorama:
pytest solo depende de él en Windows, así que solo aparece en el lockfile si
este no se limita a la plataforma en la que se generó.

- **uv, PDM y Poetry** incluyen colorama: sus lockfiles sirven para varias
  plataformas.
- **pip y Hatch** no lo incluyen: sus lockfiles solo sirven para la plataforma
  en la que se generan.

![Hashes y plataformas de cada lockfile](img/o3-lockfiles.png)

### Estándares: `pylock.toml`

- **uv y PDM** exportan su lockfile a `pylock.toml`.
- **pip y Hatch** escriben `pylock.toml` directamente. En pip lo hace
  [`pip lock`][pip-lock], que está marcado como experimental.
- **Poetry** no tiene la orden `export` de serie.

![Exportación a pylock.toml](img/o3-pylock.png)

[pip-lock]: https://pip.pypa.io/en/stable/cli/pip_lock/

### Instalación desde cero en un contenedor

Mediana en segundos en un contenedor `python:3.14-slim` limpio: instalar la
herramienta, instalar las dependencias desde el lockfile y ejecutar `check`.
pip ya viene en la imagen. Al instalar desde `pylock.toml`, pip avisa de que es
una función experimental.

| | Herramienta | Dependencias | `check` | Total |
| --- | --- | --- | --- | --- |
| pip + venv | 0 | 2,19 | 0,03 | 2,23 |
| uv | 5,30 | 0,56 | 0,08 | 5,92 |
| PDM | 8,63 | 1,65 | 0,30 | 10,49 |
| Poetry | 17,20 | 1,40 | 0,31 | 18,93 |

![Instalación desde cero en un contenedor](img/o3-contenedor.png)

### Instalar el gestor de tareas en un contenedor

Mediana en segundos de instalar cada gestor de tareas en un contenedor
`python:3.14-slim` limpio.

| | s |
| --- | --- |
| Poe the Poet (`pip install`) | 1,58 |
| Poe the Poet (`uv tool install`) | 0,61 |

![Instalar el gestor de tareas en un contenedor](img/o3-contenedor-tareas.png)

## Fuentes consultadas

No es un criterio, sino contexto. Las dos guías encontradas que recomiendan un
gestor de dependencias para un proyecto como este recomiendan uv
([Niels Cautaerts][cautaerts] y [Python Resources][pyresources]), y el
[Python Developer Tooling Handbook][pydevtools-poe] explica cómo usar Poe the
Poet con uv. La [guía de la PyPA][pypa-tools] no recomienda ninguna
herramienta.

[cautaerts]: https://nielscautaerts.xyz/python-dependency-management-is-a-dumpster-fire.html
[pyresources]: https://pythonresources.com/guides/python-package-managers-compared/
[pydevtools-poe]: https://pydevtools.com/handbook/how-to/how-to-use-poe-the-poet-as-a-task-runner-with-uv/

## Decisión

### Gestor de dependencias: uv

uv es el único candidato que queda primero o segundo en todos los criterios
que pesan más (ver «Punto de partida»):

- **Estándares:** junto con PDM, es el único que cumple todos: usa PEP 621 y
  PEP 735, su lockfile incluye hashes y sirve para varias plataformas, y
  exporta a `pylock.toml`.
- **Instalación desde cero:** segundo, con 5,92 s, por detrás de pip + venv
  (2,23 s). Casi todo ese tiempo es instalar el propio uv (5,30 s); las
  dependencias las instala en 0,56 s.

En el equipo de desarrollo, además, es el más rápido en todas las operaciones
medidas.

### Por qué no los demás gestores de dependencias

- **pip + venv:** es el más rápido desde cero (2,23 s), porque viene con
  Python. Pero su lockfile depende de una función experimental, como
  avisa el propio pip, y solo sirve para la plataforma en la que se genera. Es
  deuda técnica justo en la pieza que garantiza que todos instalan lo mismo.
- **PDM:** cumple los estándares y está en una versión estable, pero tarda
  10,49 s desde cero, casi el doble que uv.
- **Poetry:** es el más lento desde cero (18,93 s) y no puede exportar a
  `pylock.toml`.
- **Hatch:** necesita configuración adicional para el lockfile, este solo
  sirve para una plataforma y depende igualmente de uv.

### Gestor de tareas: Poe the Poet

- **Rápido:** ejecuta la tarea `check` en 105 ms, menos que Hatch (130 ms) y
  PDM (276 ms).
- **Muy rápido de instalar en un contenedor:** 0,61 s con
  `uv tool install`.

### Por qué no los demás gestores de tareas

- **Tareas de PDM y Hatch:** obligarían a usar PDM o Hatch como gestor de
  dependencias, y ambos se han descartado.

### Por qué dos herramientas y no una

Una sola herramienta para dependencias y tareas evitaría una dependencia más.
Pero uv no tiene gestor de tareas, y los candidatos que hacen las dos cosas,
PDM y Hatch, se han descartado como gestores de dependencias. Poe the Poet
se instala como herramienta del usuario, no como dependencia del proyecto.

## Riesgos

- **uv puede romper la compatibilidad entre versiones menores:** su
  [política de versiones][uv-versioning] dice que «the minor version number is
  bumped for breaking changes», y publica muchas versiones. Por eso
  `pyproject.toml` fija la versión con `required-version = "~=0.13.15"`, y
  habrá que revisarla al actualizar uv.
- **Instalar uv es la mayor parte del tiempo desde cero (5,30 s).** En el
  objetivo 5 habrá que buscar la forma más rápida de tenerlo en el contenedor.
- **Poe the Poet sigue en la versión 0.x** (0.49.0).
- **La versión de Poe the Poet no queda en `uv.lock`:** se instala como
  herramienta del usuario, así que solo queda fijada en el README
  (`poethepoet==0.49.0`).

[uv-versioning]: https://docs.astral.sh/uv/reference/policies/versioning/

## Tareas

Las tareas están en la tabla `[tool.poe.tasks]` de `pyproject.toml`:

- `poe install`: instala las dependencias tal como están fijadas en `uv.lock`
  (`uv sync --locked`). Falla si `uv.lock` no está al día con `pyproject.toml`.
- `poe test`: ejecuta los tests con pytest (`uv run --locked pytest`).
- `poe check`: comprueba solo la sintaxis de `acaa_sicue/`
  (`uv run --no-sync python -m compileall -q acaa_sicue`). Usa `uv run` para
  comprobarla con la versión de Python que exige el proyecto, porque la
  sintaxis válida depende de esa versión. Si no existe, crea un `.venv` vacío,
  pero no instala ninguna dependencia.
