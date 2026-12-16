import pytest

from acaa_sicue.asignatura import Asignatura
from acaa_sicue.periodo import Periodo
from acaa_sicue.plan_de_estudios import PlanDeEstudios, PlanSinAsignaturas
from acaa_sicue.tipo_asignatura import TipoAsignatura

PRIMERO = Periodo.PRIMER_SEMESTRE
SEGUNDO = Periodo.SEGUNDO_SEMESTRE
ANUAL = Periodo.ANUAL


def asignatura(periodo, ects=6):
    return Asignatura(
        codigo="0",
        nombre="Asignatura",
        ects=ects,
        tipo=TipoAsignatura.OPTATIVA,
        periodo=periodo,
        competencias=(),
        temario=(),
    )


def plan(*asignaturas):
    return PlanDeEstudios(
        universidad="UPM",
        titulacion="Grado",
        asignaturas=asignaturas,
    )


def test_solo_primer_semestre_es_primer_semestre():
    assert plan(asignatura(PRIMERO), asignatura(PRIMERO)).periodo() == PRIMERO


def test_solo_segundo_semestre_es_segundo_semestre():
    assert plan(asignatura(SEGUNDO)).periodo() == SEGUNDO


def test_ambos_semestres_es_anual():
    assert plan(asignatura(PRIMERO), asignatura(SEGUNDO)).periodo() == ANUAL


def test_una_asignatura_anual_hace_el_plan_anual():
    assert plan(asignatura(PRIMERO), asignatura(ANUAL)).periodo() == ANUAL


def test_plan_sin_asignaturas_no_tiene_periodo():
    with pytest.raises(PlanSinAsignaturas):
        plan().periodo()


def test_creditos_suma_los_ects_de_las_asignaturas():
    assert plan(asignatura(PRIMERO, ects=6), asignatura(PRIMERO, ects=4.5)).creditos() == 10.5


def test_semestral_con_24_ects_cumple_el_minimo():
    semestral = plan(*[asignatura(PRIMERO, ects=6)] * 4)
    assert semestral.cumple_creditos_minimos()


def test_semestral_con_22_5_ects_no_cumple_el_minimo():
    semestral = plan(*[asignatura(PRIMERO, ects=6)] * 3, asignatura(PRIMERO, ects=4.5))
    assert not semestral.cumple_creditos_minimos()


def test_anual_con_45_ects_cumple_el_minimo():
    anual = plan(*[asignatura(PRIMERO, ects=7.5)] * 3, *[asignatura(SEGUNDO, ects=7.5)] * 3)
    assert anual.cumple_creditos_minimos()


def test_anual_con_42_ects_no_cumple_el_minimo():
    anual = plan(*[asignatura(PRIMERO, ects=6)] * 3, *[asignatura(SEGUNDO, ects=6)] * 4)
    assert not anual.cumple_creditos_minimos()
