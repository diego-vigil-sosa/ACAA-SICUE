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

- que siga los estándares y las buenas prácticas de Python;
- que no aumente la deuda técnica: que esté mantenida, sea estable y no dependa
  de funciones experimentales;
- lo que cuesta instalarla y usarla desde cero en un contenedor y en la
  integración continua (objetivos 5 y 6).

## Criterios

Se han usado criterios que se pueden medir o comprobar:

- **Estándares:** si lee la tabla `[project]` (PEP 621) y los grupos de
  dependencias (PEP 735), si el lockfile incluye hashes y sirve para varias
  plataformas, y si puede exportar al formato estándar `pylock.toml` (PEP 751).
- **Buenas prácticas:** recomendaciones explícitas de una herramienta para
  proyectos como este, con enlace a la fuente.
- **Mantenimiento:** versiones publicadas en PyPI en los últimos 12 meses, días
  desde la última y personas que han hecho commits en los últimos 12 meses (sin
  contar bots).
- **Fiabilidad con la configuración por defecto:** si genera e instala el
  lockfile sin configuración adicional en el equipo de desarrollo.
- **Instalación desde cero:** tiempo de instalar la herramienta y las
  dependencias y de ejecutar `check` en un contenedor limpio.
- **Peso:** paquetes que instala la propia herramienta y espacio extra respecto
  a un entorno virtual vacío. Cada paquete es una dependencia más que mantener.
- **Rendimiento en el equipo de desarrollo:** tiempo de resolver las
  dependencias (lock) y de instalarlas desde el lockfile con la caché vacía y
  con la caché llena.
- **Coste del gestor de tareas:** tiempo que añade a cada tarea y tiempo de
  instalarlo en un contenedor limpio.

## Candidatos

- **Gestores de dependencias:** pip + venv (referencia sin gestor dedicado),
  uv, PDM, Poetry y Hatch.
- **Gestores de tareas:** make, Poe the Poet y las tareas integradas de PDM y
  Hatch.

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
- **Fecha:** 15/12/2026.
- **Versiones:** pip 26.3.1, uv 0.13.15, PDM 2.29.8, Poetry 2.5.3, Hatch 1.18.2
  y Poe the Poet 0.49.0, cada una instalada en su propio entorno virtual en el
  espacio del usuario.
- **Proyecto de prueba:** el mismo `pyproject.toml` para todas, con el paquete
  `acaa_sicue/` y pytest en el grupo `dev`.
- **Repeticiones:** el lock y la instalación se han repetido 5 veces, y la
  tarea `check` 10 veces. Se da la mediana.
- **Mantenimiento:** datos de la API JSON de PyPI y de la API de GitHub
  (commits desde el 15/12/2025).
- **Contenedor:** imagen `python:3.14-slim` (Python 3.14.11), 5 repeticiones,
  cada una en un contenedor nuevo y sin caché. Cada herramienta se instala con
  pip, porque la imagen no trae `curl` para los instaladores oficiales, y las
  dependencias se instalan desde el lockfile, sin el propio proyecto. Para pip
  se usa la variante más rápida: un venv sin pip propio
  (`python -m venv --without-pip`) en el que instala el pip de la imagen.

Dos herramientas se han medido con una configuración distinta de la que traen
por defecto:

- **Hatch**, con `locked = true` e `installer = "uv"`. Sin ellas no genera un
  lockfile o no lo puede aplicar, y sin lockfile no se puede comparar con las
  demás.
- **Poetry**, con el keyring desactivado
  (`PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`), para que los
  tiempos no incluyan las consultas al keyring del sistema. Que funciona con la
  configuración por defecto se comprueba en «Fiabilidad».

## Resultados

### Peso

Paquetes que instala la propia herramienta y MB extra respecto a un entorno
virtual vacío. pip ya viene con Python: su fila solo mide la actualización a la
última versión.

| | Paquetes | MB |
| --- | --- | --- |
| pip | 0 | 2 |
| uv | 1 | 40 |
| PDM | 37 | 46 |
| Hatch | 43 (incluye uv) | 100 |
| Poetry | 46 | 79 |
| Poe the Poet | 2 | 5 |

![Peso de cada herramienta](img/o3-peso.png)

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
| make | 33 |
| make + `uv run --no-sync` | 40 |
| Poe the Poet | 106 |
| Poe the Poet, tarea `check` del proyecto | 105 |
| `uv run` + Poe the Poet | 109 |
| Hatch | 130 |
| PDM | 276 |

![Coste de cada gestor de tareas](img/o3-tarefas.png)

### Mantenimiento: versiones

| | Versiones en 12 meses | Días desde la última |
| --- | --- | --- |
| pip | 10 | 5 |
| uv | 101 | 3 |
| Poetry | 13 | 6 |
| PDM | 20 | 15 |
| Hatch | 8 | 48 |
| Poe the Poet | 13 | 61 |

![Versiones publicadas en PyPI](img/o3-manutencao.png)

### Mantenimiento: personas

Personas con commits desde el 15/12/2025, sin contar bots. Es un mínimo, porque
no se cuentan los commits hechos con un correo que no está asociado a ninguna
cuenta de GitHub.

| | Personas |
| --- | --- |
| pip | 58 |
| uv | 166 |
| Poetry | 89 |
| PDM | 82 |
| Hatch | 36 |
| Poe the Poet | 9 |

![Personas con commits en los últimos 12 meses](img/o3-contribuidores.png)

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

### Fiabilidad

- **uv, PDM y pip** generaron e instalaron el lockfile con la configuración por
  defecto.
- **Poetry**, con la configuración por defecto, consulta el keyring del
  sistema. Aun así, `poetry sync` terminó sin errores.
- **Hatch** necesitó la configuración adicional descrita en «Cómo se ha medido».

![Poetry con la configuración por defecto](img/o3-keyring.png)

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
`python:3.14-slim` limpio, que no trae make.

| | s |
| --- | --- |
| make (`apt-get`) | 3,44 |
| Poe the Poet (`pip install`) | 1,58 |
| Poe the Poet (`uv tool install`) | 0,61 |

![Instalar el gestor de tareas en un contenedor](img/o3-contenedor-tareas.png)

## Buenas prácticas

- **PyPA, [Tool recommendations][pypa-tools]:** es neutral a propósito («this
  document does not seek to steer the reader towards a particular tool»).
  Señala pip como instalador estándar y venv como herramienta estándar de
  entornos virtuales, nombra pip-tools y Pipenv para generar lockfiles y no
  menciona uv.
- **PyPA, [Managing Application Dependencies][pypa-tutorial]:** usa Pipenv y
  enumera como alternativas, en orden alfabético y sin recomendar ninguna,
  Hatch, micropipenv, PDM, pip-tools, Poetry y uv.
- **Niels Cautaerts, [guía de gestión de dependencias][cautaerts]**, publicada
  en noviembre de 2024 y [discutida en r/Python][reddit]: para proyectos que
  solo dependen de paquetes de Python, como este, dice «For 95% of these types
  of projects I would recommend uv as an all in one tool». De PDM dice que es
  «Mostly the same as Poetry». Es anterior a `pip lock` y a la PEP 751, así
  que su afirmación de que pip no genera lockfiles ya no es exacta.
- **Python Resources, [Python Package Managers Compared][pyresources]**,
  publicada en julio de 2026 y actualizada en noviembre de 2026: «The best
  Python package manager for a new project in 2026 is uv», porque es «fast,
  actively developed, and the tool most current tutorials point to by
  default». Recuerda que uv todavía no ha llegado a la versión 1.0. No trata
  los gestores de tareas.
- **Adam Hill, [Python package manager comparison][hill]**, de noviembre de
  2023: compara Poetry, Hatch, PDM y Rye, y no menciona uv porque es anterior.
  En un comentario de agosto de 2025, el autor dice «I have switched all of my
  new Python projects to `uv`». En el artículo cuenta que usa Poe the Poet
  (`poethepoet`) para definir las tareas de sus proyectos.
- **Tim Hopper, [Python Developer Tooling Handbook][pydevtools-poe]**,
  actualizado en septiembre de 2026 y comprobado con uv 0.13: explica cómo usar
  Poe the Poet como gestor de tareas en proyectos con uv, al que describe como
  «a flexible task runner that works seamlessly with uv projects». Propone
  instalarlo como herramienta global (`uv tool install poethepoet`) o como
  dependencia de desarrollo, en cuyo caso hay que lanzarlo con `uv run poe`. No
  lo compara con otros gestores de tareas.

Las guías de Niels Cautaerts y de Python Resources son las recomendaciones
explícitas de un gestor de dependencias encontradas para un caso como este, y
las dos recomiendan uv. La guía de la PyPA no recomienda ninguna herramienta.

He encontrado varias personas en Reddit y GitHub que recomiendan el uso de uv
para proyectos Python (por ejemplo, en
[este hilo de r/learnpython][learnpython]), y también mucha gente recomienda el
uso de Poe the Poet para acompañar a uv como el gestor de tareas que le hace
falta. No son artículos ni tutoriales muy fundamentados, pero que quede aquí
la nota.

[pydevtools-poe]: https://pydevtools.com/handbook/how-to/how-to-use-poe-the-poet-as-a-task-runner-with-uv/
[pyresources]: https://pythonresources.com/guides/python-package-managers-compared/
[hill]: https://dev.to/adamghill/python-package-manager-comparison-1g98
[learnpython]: https://www.reddit.com/r/learnpython/comments/1j1d89l/which_dependency_manager_to_use/
[pypa-tutorial]: https://packaging.python.org/en/latest/tutorials/managing-dependencies/
[cautaerts]: https://nielscautaerts.xyz/python-dependency-management-is-a-dumpster-fire.html
[reddit]: https://www.reddit.com/r/Python/comments/1gphzn2/a_completeish_guide_to_dependency_management_in/

## Decisión

### Gestor de dependencias: uv

uv es el único candidato que queda primero o segundo en todos los criterios
que pesan más (ver «Punto de partida»):

- **Estándares:** junto con PDM, es el único que cumple todos: usa PEP 621 y
  PEP 735, su lockfile incluye hashes y sirve para varias plataformas, y
  exporta a `pylock.toml`.
- **Buenas prácticas:** es la herramienta que recomienda la única fuente que
  hace una recomendación explícita para proyectos como este.
- **Mantenimiento:** 101 versiones en el último año y 166 personas con
  commits, el máximo entre los candidatos.
- **Instalación desde cero:** segundo, con 5,92 s, por detrás de pip + venv
  (2,23 s) y por delante de PDM (10,49 s) y Poetry (18,93 s). Casi todo ese
  tiempo es instalar el propio uv (5,30 s); las dependencias las instala en
  0,56 s, frente a 2,19 s de pip.
- **Fiabilidad:** funcionó con la configuración por defecto.

En el equipo de desarrollo, además, es el más rápido en todas las operaciones
medidas, aunque con las dependencias actuales la diferencia es de segundos.

### Por qué no los demás gestores de dependencias

- **pip + venv:** es el más rápido desde cero (2,23 s) y el más ligero, porque
  viene con Python. Pero su lockfile depende de una función experimental, como
  avisa el propio pip, y solo sirve para la plataforma en la que se genera. Es
  deuda técnica justo en la pieza que garantiza que todos instalan lo mismo.
- **PDM:** cumple los estándares y está en una versión estable, pero tarda
  10,49 s desde cero, casi el doble que uv, e instala 37 paquetes. Ninguna de
  las fuentes consultadas lo recomienda.
- **Poetry:** es el más lento desde cero (18,93 s), el que más paquetes
  instala (46) y no puede exportar a `pylock.toml`.
- **Hatch:** necesita configuración adicional para el lockfile, este solo
  sirve para una plataforma, depende igualmente de uv e instala 43 paquetes. Es
  además el gestor con menos mantenimiento: 8 versiones y 36 personas con
  commits en el último año.

### Gestor de tareas: make

- **Estable:** existe desde hace décadas y está definido en el estándar
  [POSIX][posix-make], así que no hay riesgo de que cambie su comportamiento ni
  de que deje de mantenerse.
- **No añade dependencias de Python:** no va en el lockfile y ya estaba
  instalado en el equipo de desarrollo.
- **Es el que menos tiempo añade a cada tarea:** 8 ms sobre la orden sin gestor
  (35 ms frente a 27 ms), frente a los 69–235 ms de Poe the Poet, Hatch y PDM.
- Las tareas del proyecto son órdenes cortas (`uv sync`, `uv run pytest` y
  `compileall`), así que no aprovecharían nada más avanzado.

Su inconveniente es que la imagen `python:3.14-slim` no lo trae, e instalarlo
cuesta 3,84 s (ver «Riesgos»).

[posix-make]: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/make.html

### Por qué no los demás gestores de tareas

- **Poe the Poet:** es el más barato de instalar en un contenedor (0,56 s con
  uv) y quedaría fijado en el lockfile. Pero está en la versión 0.x, solo 9
  personas han hecho commits en el último año y su última versión es de hace
  61 días: es el candidato con más riesgo de deuda técnica.
- **Tareas de PDM y Hatch:** obligarían a usar PDM o Hatch como gestor de
  dependencias, y ambos se han descartado.

### Por qué dos herramientas y no una

Una sola herramienta para dependencias y tareas evitaría una dependencia más.
Pero uv no tiene gestor de tareas, y los candidatos que hacen las dos cosas,
PDM y Hatch, se han descartado como gestores de dependencias. make no añade
ningún paquete de Python al proyecto, así que la segunda herramienta solo
cuesta instalarla en el contenedor.

## Riesgos y cómo se mitigan

- **uv puede romper la compatibilidad entre versiones menores:** su
  [política de versiones][uv-versioning] dice que «the minor version number is
  bumped for breaking changes», y publica muchas versiones. Por eso
  `pyproject.toml` fija la versión con `required-version = "~=0.13.15"`, y
  habrá que revisarla al actualizar uv.
- **Instalar uv es la mayor parte del tiempo desde cero (5,30 s).** En el
  objetivo 5 habrá que buscar la forma más rápida de tenerlo en el contenedor.
- **make no viene en las imágenes `python:*-slim`** e instalarlo cuesta 3,84 s.
  Habrá que tenerlo en cuenta al elegir la imagen base en el objetivo 5.

[uv-versioning]: https://docs.astral.sh/uv/reference/policies/versioning/

## Tareas

- `make install`: instala las dependencias tal como están fijadas en `uv.lock`
  (`uv sync --locked`). Falla si `uv.lock` no está al día con `pyproject.toml`.
- `make test`: ejecuta los tests con pytest (`uv run --locked pytest`).
- `make check`: comprueba solo la sintaxis de `acaa_sicue/`
  (`uv run --no-sync python -m compileall -q acaa_sicue`). Usa `uv run` para
  comprobarla con la versión de Python que exige el proyecto, porque la
  sintaxis válida depende de esa versión. Si no existe, crea un `.venv` vacío,
  pero no instala ninguna dependencia. Usar uv añade 4 ms a la tarea (39 ms
  frente a 35 ms).
