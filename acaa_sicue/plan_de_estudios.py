from dataclasses import dataclass

from .asignatura import Asignatura


@dataclass(eq=False)
class PlanDeEstudios:
    universidad: str
    titulacion: str
    asignaturas: tuple[Asignatura, ...]
