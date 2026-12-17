# Automatización: gestor de dependencias y gestor de tareas

Este documento elige, por separado, el gestor de dependencias y el gestor de
tareas de ACAA-SICUE con criterios que se pueden medir o comprobar, y explica
cómo están definidas las tareas en `pyproject.toml`.

La lógica de negocio se implementa con código propio, sin bibliotecas externas,
por lo que el proyecto todavía no tiene dependencias. Las medidas se han hecho
con pytest como única dependencia de desarrollo.

Todas las medidas se han hecho en un Slimbook Excalibur con SlimbookOS (AMD
Ryzen AI 9 365, Linux 7.0.0) y Python 3.14.4, con cada herramienta instalada en
su propio entorno virtual en el espacio del usuario. Se da la mediana.

## Gestor de dependencias

Instala las dependencias del proyecto y las fija en un lockfile para que todos
instalen las mismas versiones.

### Criterios

- **Estándares:** si lee la tabla `[project]` (PEP 621) y los grupos de
  dependencias (PEP 735), si el lockfile incluye hashes y sirve para varias
  plataformas, y si puede exportar al formato estándar `pylock.toml` (PEP 751).
- **Instalación en workflows:** si tiene una action oficial, mantenida por el
  propio proyecto, para instalarlo en GitHub Actions (objetivos 5 y 6).
- **Rendimiento:** tiempo de resolver las dependencias (lock) y de instalarlas
  desde el lockfile con la caché vacía y con la caché llena.

### Candidatos

uv 0.13.15, PDM 2.29.8 y Poetry 2.5.3.

Se han descartado sin medirlos:

- **pip-tools:** genera un lockfile distinto para cada sistema operativo y
  versión de Python ([README][pip-tools]).
- **Pipenv:** declara las dependencias en `Pipfile`, no en la tabla
  `[project]` de `pyproject.toml` ([documentación][pipfile]).
- **pip + venv:** pip instala paquetes y venv crea el entorno, pero ninguno
  gestiona las dependencias del proyecto.
- **Hatch:** no genera el lockfile por sí mismo; lo genera `pip lock` o, con
  uv como instalador, `uv pip compile` ([documentación][hatch-lock]).

[hatch-lock]: https://hatch.pypa.io/latest/how-to/environment/lockfiles/
[pip-tools]: https://github.com/pypa/pip-tools
[pipfile]: https://pipenv.pypa.io/en/latest/pipfile.html

### Resultados

**Estándares.** uv, PDM y Poetry leen la tabla `[project]` y los grupos de
dependencias, y sus lockfiles incluyen hashes y sirven para varias plataformas.
Solo se diferencian en la exportación a `pylock.toml`: uv y PDM la tienen;
Poetry no tiene la orden `export` de serie.

![Exportación a pylock.toml](img/o3-pylock.png)

**Instalación en workflows.**

| | Action oficial |
| --- | --- |
| uv | [`astral-sh/setup-uv`][setup-uv] |
| PDM | [`pdm-project/setup-pdm`][setup-pdm] |
| Poetry | No tiene; su [documentación][poetry-ci] indica instalarlo con pipx, con su instalador o con pip |

[setup-uv]: https://github.com/astral-sh/setup-uv
[setup-pdm]: https://github.com/pdm-project/setup-pdm
[poetry-ci]: https://python-poetry.org/docs/#ci-recommendations

**Rendimiento.** Mediana de 5 repeticiones, en segundos. «Lock» es resolver con
la caché vacía; «instalar» es instalar desde el lockfile en un `.venv` nuevo,
con la caché vacía o llena. Poetry se ha medido con
`PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring`.

| | Lock | Instalar (vacía) | Instalar (llena) |
| --- | --- | --- | --- |
| uv | 0,31 | 0,96 | 0,02 |
| Poetry | 0,93 | 1,33 | 0,82 |
| PDM | 0,98 | 2,95 | 1,55 |

![Tiempos de lock e instalación](img/o3-tempos.png)

### Elección: uv

uv y PDM cumplen los estándares y tienen action oficial; Poetry no cumple
ninguno de los dos. Entre uv y PDM, uv es el más rápido en todas las
operaciones medidas.

## Gestor de tareas

Lanza cada tarea del proyecto (instalar las dependencias, comprobar la
sintaxis) con una sola orden.

### Criterios

- **Tiempo que añade a cada tarea:** diferencia entre ejecutar la tarea `check`
  con el gestor y ejecutar la misma orden sin él.

### Candidatos

Poe the Poet 0.49.0 y las tareas integradas de PDM 2.29.8 y de Hatch 1.18.2.

### Resultados

Mediana de 10 repeticiones, en milisegundos, de la tarea `check`
(`python -m compileall -q acaa_sicue`). La referencia es ejecutar esa orden sin
gestor; «añade» es la diferencia con ella.

| | Total (ms) | Añade (ms) |
| --- | --- | --- |
| Sin gestor | 39 | — |
| Poe the Poet | 106 | 67 |
| Hatch | 148 | 109 |
| PDM | 302 | 263 |

![Tiempo que añade cada gestor de tareas](img/o3-tarefas.png)

### Elección: Poe the Poet

Es el que menos tiempo añade a cada tarea.

## Tareas

Las tareas están en `pyproject.toml`:

```toml
[tool.poe]
executor = { type = "simple" }

[tool.poe.tasks]
install = "uv sync --locked"
check = "uv run --no-sync python -m compileall -q acaa_sicue"
```

**Por qué el executor `simple`.** Por defecto, Poe the Poet detecta que el
proyecto usa uv (porque existe `uv.lock`) y ejecuta cada tarea dentro de
`uv run`. `uv run` actualiza `uv.lock` si no está al día con `pyproject.toml`
y sincroniza el entorno antes de ejecutar la orden. Con eso, `poe install` se
convertiría en `uv run uv sync --locked`: el `uv run` de fuera actualizaría
`uv.lock` y la comprobación de `--locked` ya no fallaría nunca. Con el executor
`simple`, Poe the Poet ejecuta cada orden tal como está escrita, y lo que hace
uv se ve en la propia tarea.

**Qué hace cada tarea.**

- `poe install`: `uv sync --locked` crea `.venv` e instala las dependencias
  tal como están fijadas en `uv.lock`. Con `--locked`, falla si `uv.lock` no
  está al día con `pyproject.toml`, en lugar de actualizarlo.
- `poe check`: `uv run --no-sync python -m compileall -q acaa_sicue` comprueba
  la sintaxis de `acaa_sicue/` con la versión de Python que exige el proyecto,
  porque la sintaxis válida depende de esa versión. Con `--no-sync` no instala
  ninguna dependencia, que no hacen falta para comprobar la sintaxis.
