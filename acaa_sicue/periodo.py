from enum import Enum


class Periodo(Enum):
    ANUAL = 0
    PRIMER_SEMESTRE = 1
    SEGUNDO_SEMESTRE = 2

    def creditos_minimos(self) -> int:
        if self is Periodo.ANUAL:
            return 45
        return 24
