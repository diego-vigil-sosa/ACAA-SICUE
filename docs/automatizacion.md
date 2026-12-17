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
- **Tiempo que añade el gestor de tareas:** diferencia entre ejecutar la tarea
  `check` con el gestor y ejecutar la misma orden sin él, y tiempo de instalar
  el gestor en un contenedor limpio.

## Candidatos

- **Gestores de dependencias:** uv, PDM y Poetry.
- **Gestores de tareas:** Poe the Poet y las tareas integradas de PDM y Hatch.

La guía de la PyPA nombra también pip-tools y Pipenv como herramientas para
generar lockfiles ([Tool recommendations][pypa-tools]). Se han descartado sin
medirlas por el criterio de estándares:

- **pip-tools** genera un lockfile distinto para cada sistema operativo y
  versión de Python ([README][pip-tools]).
- **Pipenv** declara las dependencias en su propio formato, `Pipfile`, en lugar
  de la tabla `[project]` de `pyproject.toml` ([documentación][pipfile]).

pip + venv no se ha considerado porque no es un gestor de dependencias: pip
instala paquetes y venv crea el entorno, pero ninguno de los dos gestiona las
dependencias del proyecto.

Hatch también se ha descartado sin medirlo como gestor de dependencias, porque
no genera el lockfile por sí mismo. Con `locked = true` escribe un
`pylock.toml` (PEP 751), pero quien lo genera es `pip lock`, que es
experimental, o `uv pip compile` si el instalador es uv
([documentación][hatch-lock]). Medirlo sería medir pip o uv.

[pypa-tools]: https://packaging.python.org/en/latest/guides/tool-recommendations/
[hatch-lock]: https://hatch.pypa.io/latest/how-to/environment/lockfiles/
[pip-tools]: https://github.com/pypa/pip-tools
[pipfile]: https://pipenv.pypa.io/en/latest/pipfile.html

## Cómo se ha medido

- **Equipo:** Slimbook Excalibur con SlimbookOS (AMD Ryzen AI 9 365, Linux
  7.0.0), Python 3.14.4.
- **Versiones:** uv 0.13.15, PDM 2.29.8, Poetry 2.5.3, Hatch 1.18.2
  y Poe the Poet 0.49.0, cada una instalada en su propio entorno virtual en el
  espacio del usuario.
- **Repeticiones:** el lock y la instalación se han repetido 5 veces, y la
  tarea `check` 10 veces. Se da la mediana.
- **Contenedor:** imagen `python:3.14-slim` (Python 3.14.11), 5 repeticiones,
  cada una en un contenedor nuevo y sin caché, como usuario sin privilegios.
  Cada herramienta se instala con `pip install --user`, porque la imagen no
  trae `curl` para los instaladores oficiales, y las
  dependencias se instalan desde el lockfile, sin el propio proyecto.

## Resultados

### Rendimiento

Mediana en segundos. «Lock» es resolver con la caché vacía; «instalar» es
instalar desde el lockfile en un `.venv` nuevo, con la caché vacía o llena.

| | Lock | Instalar (vacía) | Instalar (llena) |
| --- | --- | --- | --- |
| uv | 0,31 | 0,96 | 0,02 |
| Poetry | 0,93 | 1,33 | 0,82 |
| PDM | 0,98 | 2,95 | 1,55 |

![Tiempos de lock e instalación](img/o3-tempos.png)

### Tiempo que añade el gestor de tareas

Mediana en milisegundos de la tarea `check`
(`python -m compileall -q acaa_sicue`). La referencia es ejecutar esa orden sin
gestor; «añade» es la diferencia con ella.

| | Total (ms) | Añade (ms) |
| --- | --- | --- |
| Sin gestor | 39 | — |
| Poe the Poet | 106 | 67 |
| Hatch | 148 | 109 |
| PDM | 302 | 263 |

![Tiempo que añade cada gestor de tareas](img/o3-tarefas.png)

### Estándares

uv, PDM y Poetry leen la tabla `[project]` y los grupos de dependencias, y sus
lockfiles incluyen hashes y sirven para varias plataformas. Solo se diferencian
en la exportación a `pylock.toml`:

- **uv y PDM** exportan su lockfile a `pylock.toml`.
- **Poetry** no tiene la orden `export` de serie.

![Exportación a pylock.toml](img/o3-pylock.png)

### Instalación desde cero en un contenedor

Mediana en segundos en un contenedor `python:3.14-slim` limpio: instalar la
herramienta, instalar las dependencias desde el lockfile y ejecutar `check`.

| | Herramienta | Dependencias | `check` | Total |
| --- | --- | --- | --- | --- |
| uv | 3,54 | 0,56 | 0,38 | 4,63 |
| PDM | 7,86 | 2,92 | 0,94 | 11,96 |
| Poetry | 10,51 | 1,80 | 0,89 | 13,19 |

![Instalación desde cero en un contenedor](img/o3-contenedor.png)

### Instalar el gestor de tareas en un contenedor

Mediana en segundos de instalar cada gestor de tareas en un contenedor
`python:3.14-slim` limpio.

| | s |
| --- | --- |
| Poe the Poet (`pip install --user`) | 1,59 |
| Poe the Poet (`uv tool install`, con uv ya instalado) | 1,20 |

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
- **Instalación desde cero:** el más rápido, con 4,63 s. Casi todo ese tiempo
  es instalar el propio uv (3,54 s); las dependencias las instala en 0,56 s.

En el equipo de desarrollo, además, es el más rápido en todas las operaciones
medidas.

### Por qué no los demás gestores de dependencias

- **PDM:** cumple los estándares y está en una versión estable, pero tarda
  11,96 s desde cero, más del doble que uv.
- **Poetry:** es el más lento desde cero (13,19 s) y no puede exportar a
  `pylock.toml`.

### Gestor de tareas: Poe the Poet

- **Rápido:** añade 67 ms a la tarea `check`, menos que Hatch (109 ms) y PDM
  (263 ms).
- **Muy rápido de instalar en un contenedor:** 1,20 s con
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
- **Instalar uv es la mayor parte del tiempo desde cero (3,54 s).** En el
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
