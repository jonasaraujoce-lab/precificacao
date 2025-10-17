import math
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pricing import calculate_course_price, parse_markups


def test_calculate_course_price_basic():
    preco_aluno, preco_turma = calculate_course_price(
        alunos_previstos=20,
        carga_horaria=40,
        custo_instrutor_por_hora=80,
        encargos_por_hora=20,
        material_didatico_por_aluno=50,
        material_consumo_por_turma=400,
        markups=[0.1, 0.05],
        multiplicador_regional=1.2,
    )

    assert math.isclose(preco_turma, 7484.4, rel_tol=1e-6)
    assert math.isclose(preco_aluno, 374.22, rel_tol=1e-6)


def test_calculate_course_price_accepts_percent_markups():
    preco_aluno, preco_turma = calculate_course_price(
        alunos_previstos=10,
        carga_horaria=20,
        custo_instrutor_por_hora=60,
        encargos_por_hora=10,
        material_didatico_por_aluno=30,
        material_consumo_por_turma=200,
        markups=[15, 5],
        multiplicador_regional=1.0,
    )

    custo_base = 20 * (60 + 10) + (200 + 10 * 30)
    esperado = custo_base * 1.15 * 1.05

    assert math.isclose(preco_turma, esperado, rel_tol=1e-6)
    assert math.isclose(preco_aluno, esperado / 10, rel_tol=1e-6)


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("", []),
        ("10", [10.0]),
        ("10,5", [10.0, 5.0]),
        ("12; 3; 1.5", [12.0, 3.0, 1.5]),
        ("15 % , 5%", [15.0, 5.0]),
    ],
)
def test_parse_markups(texto, esperado):
    assert parse_markups(texto) == esperado

