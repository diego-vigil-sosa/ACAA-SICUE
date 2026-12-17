# Tests: biblioteca de aserciones y test runner

Este documento justifica la elección del test runner y de la biblioteca de
aserciones del proyecto. Primero se buscan candidatas con criterios fijados de
antemano. Después se verifican con criterios de aceptación que salen de lo que
necesitan los tests de #16, #17 y #18. Por último, una regla de decisión elige
entre las que pasan.

## Restricción sobre bibliotecas externas

JJ indica en los errores frecuentes del Objetivo 4 que «No se puede usar
ninguna biblioteca externa», en el apartado sobre el código. Interpreto que se
aplica al código del programa y no a los tests: `dependencies = []` describe lo
que el programa necesita para ejecutarse, y las herramientas de test van en un
grupo de dependencias de desarrollo, que no cambia esa lista.

## Criterios de búsqueda

Búsqueda hecha el 16 de diciembre de 2026.

### Fuentes

| Papel | Fuente | Resultados | Examinados |
| --- | --- | --- | --- |
| Ambos | Python 3.14, sección [Development Tools][dev-tools] | 6 módulos | todos |
| Test runner | [PyPI, clasificador `Testing :: Unit`][unit] | 230 | 20 primeros |
| Aserciones | [PyPI, «assert» con el clasificador `Testing`][pypi-assert] | 2977 | 20 primeros |

Los clasificadores completos son `Topic :: Software Development :: Testing ::
Unit` y `Topic :: Software Development :: Testing`.

En PyPI se examinó la primera página de resultados (20 paquetes) en el orden
por defecto. Es una muestra, no una revisión completa (ver
[Limitaciones](#limitaciones)).

### Condiciones de entrada

Un paquete es candidato si cumple las tres condiciones:

1. **Declara soporte para Python 3.14.** Cuenta como declaración estar en la
   documentación de Python 3.14 (biblioteca estándar), tener el clasificador
   `Programming Language :: Python :: 3.14` o tener un `requires-python` que
   incluya 3.14.
2. **Tiene una versión estable.** La versión más reciente no tiene segmento de
   prelanzamiento (`a`, `b`, `rc`) ni de desarrollo (`.dev`), según la PEP 440.
   Además, si el paquete tiene el clasificador `Development Status`, no puede
   ser Planning, Pre-Alpha, Alpha ni Beta. El número de versión se aplica a
   todos los paquetes, porque los clasificadores son opcionales; pero si el
   autor declara que el paquete es inestable, esa declaración prevalece.
3. **Es un test runner o una biblioteca de aserciones de uso general.** Un
   runner ejecuta tests por sí solo. Una biblioteca de aserciones comprueba
   valores dentro de un test. Quedan fuera plugins, bibliotecas de mocks,
   generadores de datos y herramientas de un dominio concreto (por ejemplo,
   LLM).

Las condiciones 1 y 2 se comprobaron con la API JSON de PyPI
(`https://pypi.org/pypi/<paquete>/json`): versión más reciente, clasificadores
y `requires-python`. Cada candidata entra como runner, como biblioteca de
aserciones o como ambas.

### Resultado de la búsqueda

Para cada paquete excluido se indica la primera condición que no cumple.

**Biblioteca estándar**

| Módulo | Resultado |
| --- | --- |
| `unittest` | candidata (runner y aserciones) |
| `doctest` | candidata (runner y aserciones) |
| `unittest.mock` | excluida (3): biblioteca de mocks |
| `test` | excluida (3): tests de regresión del propio Python |
| `typing`, `pydoc` | excluidas (3): no son de tests |

**PyPI, `Testing :: Unit`**

- Excluidos (1), no declaran versiones de Python: esp32-machine-emulator,
  fakemod, fiscal-printer-adapter, fixturepy, relmod.
- Excluidos (2), `Development Status` inestable: faker_sqlalchemy,
  agentops-ai, bquest, rogii-solo, save-thread-result.
- Excluidos (3), comprobadores de código: docstring-format-checker,
  flake8-assertive, flake8-pytest-style.
- Excluidos (3), mocks: emptylog, flexmock.
- Excluidos (3), utilidades para tests: fail-importing, fixturefilehandler.
- Excluido (3), *matcher*: anys. Da valores con los que comparar, pero la
  comprobación la hace `assert`.
- Excluido (3), no es de tests: bitmath.
- Candidata (runner y aserciones): selftest.

**PyPI, «assert»**

- Excluido (1), no declara versiones de Python: python-html-assert.
- Excluidos (2), `Development Status` inestable: assert-ai, assert-matcher,
  cot-assert, ml-assert, mcp-assert, prompt-assert, type-assert, hydo-assert,
  fakellm-assert, assert-one-assert-per-pytest, assert-one-assert-per-test,
  assert-no-comments, pytest-assert-type, pytest-assert-utils,
  pytest-semantic-assert, pytest-mcp-assert.
- Excluido (3), dominio específico (LLM): assert-llm-tools.
- Excluidos (3), plugins de pytest: pytest-cache-assert, pytest-soft-assert.

**Fuera de las búsquedas: pytest**

pytest no aparece en la búsqueda de runners porque no tiene el clasificador
`Testing :: Unit`, solo `Topic :: Software Development :: Testing`. Se añade
como candidata <!-- TODO: explicar por qué se añade pytest --> y se le aplican las mismas condiciones: versión 9.2.0,
clasificador `Python :: 3.14`; cumple 1, 2 y 3.

**Candidatas**

| Candidata | Papel |
| --- | --- |
| unittest | runner y aserciones |
| doctest | runner y aserciones |
| pytest | runner y aserciones |
| selftest | runner y aserciones |

### Limitaciones

- En PyPI solo se examinó la primera página de cada búsqueda: 20 de 230 y 20
  de 2977 resultados.
- El clasificador `Testing :: Unit` no incluye a pytest. La búsqueda por
  clasificador puede dejar fuera otros runners que solo declaran `Testing`.

## Criterios de aceptación

Todas las verificaciones se hacen con Python 3.14.

### Test runner

- **R1.** La declaración de soporte para Python 3.14 de la condición de entrada
  es cierta.
  *Verificación:* instalar la herramienta y ejecutar un test trivial con
  Python 3.14.
- **R2.** Funciona sin permiso de escritura en el directorio de los fuentes,
  por defecto o con configuración (Objetivo 5). Se cumple si todos los tests se
  ejecutan y se informa de su resultado. Un aviso es aceptable; un error que
  interrumpa la ejecución o cambie los resultados, no.
  *Verificación:* ejecutar los tests en una copia del proyecto de solo lectura,
  con un usuario sin privilegios de administrador (root ignora los permisos).
  Si falla, configurar la herramienta para que escriba fuera del proyecto y
  repetir.

### Biblioteca de aserciones

- **A1.** Compara dos valores (clasificación del periodo, booleano, suma de
  ECTS) y, cuando falla, muestra el valor esperado y el obtenido.
  *Verificación:* tests que fallan a propósito.
- **A2.** Comprueba que el código lanza una excepción de un tipo dado. Una
  subclase de ese tipo cuenta como el mismo tipo, igual que en un `except`.
  Falla si no se lanza ninguna excepción o si se lanza una de otro tipo.
  *Verificación:* cuatro tests: el tipo indicado pasa, una subclase pasa,
  ninguna excepción falla, otro tipo falla.
- **A3.** Cuando una aserción falla, el test runner elegido informa del test
  como fallido.
  *Verificación:* ejecutar los tests de A1 con el runner.

## Verificación

Python 3.14.4, pytest 9.2.0 y selftest 0.5.3, cada herramienta en su propio
entorno. Las cuatro candidatas se probaron con los mismos ocho casos: uno
trivial (R1), tres comparaciones que fallan a propósito, con una cadena, un
booleano y un `float` (A1), y los cuatro casos de excepciones (A2). Para R2 se
usó una copia del proyecto sin permiso de escritura y un usuario sin
privilegios.

| | unittest | doctest | pytest | selftest |
| --- | --- | --- | --- | --- |
| R1 | ✅ | ✅ | ✅ | ✅ (a) |
| R2 por defecto | ✅ | ✅ | ✅ (b) | ✅ |
| A1 | ✅ | ✅ | ✅ | ✅ |
| A2, el tipo indicado pasa | ✅ | ✅ | ✅ | ✅ |
| A2, una subclase pasa | ✅ | ❌ (c) | ✅ | ✅ |
| A2, ninguna excepción falla | ✅ | ✅ | ✅ | ✅ |
| A2, otro tipo falla | ✅ (d) | ✅ | ✅ | ✅ |
| A3 | ✅ | ✅ | ✅ | ✅ |

- (a) Con un `SyntaxWarning` de su propio código al importarlo.
- (b) Con 2 avisos `PytestCacheWarning: could not create cache path`; sin
  avisos con `-p no:cacheprovider`.
- (c) Compara el nombre de la excepción como texto.
- (d) Lo informa como ERROR, no como FAIL.

Salida de A1 con la cadena en cada herramienta:

- unittest: `'anual' != 'semestral'`
- doctest: `Expected:` / `Got:`
- pytest: `assert 'anual' == 'semestral'`
- selftest: `('eq', 'anual', 'semestral')`

doctest queda excluida por A2. unittest, pytest y selftest cumplen todos los
criterios.

## Decisión

Si más de una candidata cumple todos los criterios de aceptación, se aplican
estas reglas en orden hasta que quede una:

1. **Cumple R2 sin configuración.** Es una cosa menos que mantener, y el O5
   queda garantizado también para quien ejecute los tests sin conocer la
   configuración.
2. **La misma herramienta cumple los criterios del runner y de las
   aserciones.** Es una elección en lugar de dos, y A3 queda garantizado por la
   propia herramienta.

unittest, pytest y selftest empatan en las dos reglas (los avisos de pytest en
R2 están permitidos). Entonces se añadió un tercer criterio:

3. **Información que da cuando falla un test.** Varios tests de #16–#18
   comprueban un booleano, el resultado de una comparación con `≥`. Si uno
   falla, saber solo que se esperaba `True` y se obtuvo `False` no ayuda a
   encontrar el error: hace falta ver qué llamada produjo ese valor. También
   ahorra tiempo ver todos los fallos de una ejecución y no solo el primero.

Información que da cada herramienta cuando falla un test (salidas de la
verificación):

| | Llamada que produjo el valor | Todos los fallos de una ejecución | Total |
| --- | --- | --- | --- |
| pytest | ✅ en booleanos y números (`where True = cumple()`) | ✅ 5 de 5 | 2 |
| unittest | ❌ | ✅ 5 de 5 | 1 |
| selftest | ❌ | ❌ se detiene en el primero | 0 |

**Elección: pytest**, como test runner y como biblioteca de aserciones (el
`assert` del lenguaje y `pytest.raises`).

Para el Objetivo 5 se añadirá `-p no:cacheprovider` a la configuración de
pytest. Con esta opción, la verificación de R2 se ejecutó sin avisos.

## Principios F.I.R.S.T.

Los tests de `acaa_sicue/tests/` siguen los principios F.I.R.S.T. de esta
forma:

- **Fast.** Los 19 tests se ejecutan en unos 0,02 s. No usan ficheros, red ni
  bases de datos: solo crean objetos del modelo en memoria.
- **Independent.** Cada test crea sus propios planes con las funciones
  auxiliares `asignatura()` y `plan()`, y no depende del resultado ni del orden
  de otros tests. Lo que comparten, los periodos y las asignaturas, es
  inmutable.
- **Repeatable.** No hay valores aleatorios, fechas ni dependencias del
  entorno, así que dan el mismo resultado en cualquier máquina. También pasan
  en una copia del proyecto de solo lectura.
- **Self-validating.** Cada test termina en un `assert` o en `pytest.raises`:
  pytest decide si pasa o falla, sin revisar la salida a mano.
- **Timely.** Los tests de cada issue se escribieron junto con su código y
  entraron en el mismo commit (#16, #17 y #18). No se escribieron antes del
  código, así que no es TDD estricto.

Para comprobar que los tests detectan errores, se introdujeron dos a propósito:
`>` en lugar de `>=` en los créditos mínimos, e intercambiar destino y origen
en la comparación de créditos. En los dos casos fallaron los tests de límite y
de dirección.

[dev-tools]: https://docs.python.org/3.14/library/development.html
[unit]: https://pypi.org/search/?c=Topic+%3A%3A+Software+Development+%3A%3A+Testing+%3A%3A+Unit
[pypi-assert]: https://pypi.org/search/?q=assert&c=Topic+%3A%3A+Software+Development+%3A%3A+Testing
