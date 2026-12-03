from dataclasses import dataclass
from .tipo_asignatura import TipoAsignatura


@dataclass(frozen=True)
class Asignatura:
    codigo: str
    nombre: str
    ects: float
    tipo: TipoAsignatura
    semestre: int
    competencias: tuple[str, ...]
    temario: tuple[str, ...]


@dataclass(eq=False)
class PlanDeEstudios:
    universidad: str
    titulacion: str
    asignaturas: tuple[Asignatura, ...]
