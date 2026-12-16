from dataclasses import dataclass

from .periodo import Periodo
from .tipo_asignatura import TipoAsignatura


@dataclass(frozen=True)
class Asignatura:
    codigo: str
    nombre: str
    ects: float
    tipo: TipoAsignatura
    periodo: Periodo
    competencias: tuple[str, ...]
    temario: tuple[str, ...]
