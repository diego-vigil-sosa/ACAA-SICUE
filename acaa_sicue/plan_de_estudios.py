from dataclasses import dataclass

from .asignatura import Asignatura
from .periodo import Periodo


class PlanSinAsignaturas(ValueError):
    pass


class PeriodosDistintos(ValueError):
    pass


@dataclass(eq=False)
class PlanDeEstudios:
    universidad: str
    titulacion: str
    asignaturas: tuple[Asignatura, ...]

    def periodo(self) -> Periodo:
        if not self.asignaturas:
            raise PlanSinAsignaturas("El plan no tiene asignaturas")
        periodos = {asignatura.periodo for asignatura in self.asignaturas}
        if len(periodos) == 1:
            return periodos.pop()
        return Periodo.ANUAL

    def creditos(self) -> float:
        return sum(asignatura.ects for asignatura in self.asignaturas)

    def cumple_creditos_minimos(self) -> bool:
        return self.creditos() >= self.periodo().creditos_minimos()

    def cumple_periodo_y_creditos(self, origen: "PlanDeEstudios") -> bool:
        if self.periodo() != origen.periodo():
            raise PeriodosDistintos("Los planes no son del mismo periodo")
        return self.creditos() >= origen.creditos()
