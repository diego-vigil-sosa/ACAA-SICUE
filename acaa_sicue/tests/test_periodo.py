from acaa_sicue.periodo import Periodo


def test_anual_exige_45_ects():
    assert Periodo.ANUAL.creditos_minimos() == 45


def test_primer_semestre_exige_24_ects():
    assert Periodo.PRIMER_SEMESTRE.creditos_minimos() == 24


def test_segundo_semestre_exige_24_ects():
    assert Periodo.SEGUNDO_SEMESTRE.creditos_minimos() == 24
