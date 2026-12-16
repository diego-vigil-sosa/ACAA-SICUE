import pytest

from acaa_sicue.asignatura import Asignatura
from acaa_sicue.periodo import Periodo
from acaa_sicue.plan_de_estudios import PlanDeEstudios, PlanSinAsignaturas
from acaa_sicue.tipo_asignatura import TipoAsignatura


def asignatura(periodo):
    return Asignatura(
        codigo="0",
        nombre="Asignatura",
        ects=6,
        tipo=TipoAsignatura.OPTATIVA,
        periodo=periodo,
        competencias=(),
        temario=(),
    )


def plan(*periodos):
    return PlanDeEstudios(
        universidad="UPM",
        titulacion="Grado",
        asignaturas=tuple(asignatura(periodo) for periodo in periodos),
    )


def test_solo_primer_semestre_es_primer_semestre():
    periodo = plan(Periodo.PRIMER_SEMESTRE, Periodo.PRIMER_SEMESTRE).periodo()
    assert periodo == Periodo.PRIMER_SEMESTRE


def test_solo_segundo_semestre_es_segundo_semestre():
    assert plan(Periodo.SEGUNDO_SEMESTRE).periodo() == Periodo.SEGUNDO_SEMESTRE


def test_ambos_semestres_es_anual():
    assert plan(Periodo.PRIMER_SEMESTRE, Periodo.SEGUNDO_SEMESTRE).periodo() == Periodo.ANUAL


def test_una_asignatura_anual_hace_el_plan_anual():
    assert plan(Periodo.PRIMER_SEMESTRE, Periodo.ANUAL).periodo() == Periodo.ANUAL


def test_plan_sin_asignaturas_no_tiene_periodo():
    with pytest.raises(PlanSinAsignaturas):
        plan().periodo()
