"""Funções puras responsáveis pelo cálculo de preços dos cursos."""

from __future__ import annotations

import re
from typing import Iterable, List, Sequence, Tuple


def _normalize_markup(markup: float) -> float:
    """Converte markups informados como porcentagem inteira em fração.

    - Valores maiores que 1 são interpretados como percentuais (ex.: ``15`` → ``0.15``).
    - Valores entre 0 e 1 são considerados já em forma fracionária.

    Args:
        markup: Valor do markup informado.

    Returns:
        Valor do markup convertido para fração decimal.
    """

    if markup < 0:
        raise ValueError("Markups não podem ser negativos.")
    return markup / 100 if markup > 1 else markup


def calculate_course_price(
    alunos_previstos: int,
    carga_horaria: float,
    custo_instrutor_por_hora: float,
    encargos_por_hora: float,
    material_didatico_por_aluno: float,
    material_consumo_por_turma: float,
    markups: Sequence[float] | None,
    multiplicador_regional: float,
) -> Tuple[float, float]:
    """Calcula o preço final proposto por aluno e por turma.

    Args:
        alunos_previstos: Quantidade estimada de alunos na turma.
        carga_horaria: Carga horária total do curso, em horas.
        custo_instrutor_por_hora: Valor/hora do instrutor.
        encargos_por_hora: Encargos adicionais por hora de instrutor.
        material_didatico_por_aluno: Custo de material didático por aluno.
        material_consumo_por_turma: Custos de material de consumo por turma.
        markups: Sequência de markups aplicados (em fração ou percentual inteiro).
        multiplicador_regional: Multiplicador regional aplicado ao preço final.

    Returns:
        Uma tupla ``(preco_por_aluno, preco_por_turma)``.

    Raises:
        ValueError: Se algum parâmetro essencial for inválido.
    """

    if alunos_previstos <= 0:
        raise ValueError("O número de alunos previstos deve ser positivo.")
    if carga_horaria <= 0:
        raise ValueError("A carga horária deve ser positiva.")
    if multiplicador_regional <= 0:
        raise ValueError("O multiplicador regional deve ser positivo.")

    custo_instrutor = carga_horaria * (custo_instrutor_por_hora + encargos_por_hora)
    custo_materiais = (
        material_consumo_por_turma + alunos_previstos * material_didatico_por_aluno
    )
    custo_base = custo_instrutor + custo_materiais

    markups = markups or []
    markup_multiplier = 1.0
    for markup in markups:
        markup_multiplier *= 1 + _normalize_markup(float(markup))

    preco_turma = custo_base * markup_multiplier * multiplicador_regional
    preco_aluno = preco_turma / alunos_previstos

    return preco_aluno, preco_turma


def parse_markups(markups_raw: str | Iterable[float]) -> List[float]:
    """Normaliza um input de markups em uma lista de números.

    Aceita sequências numéricas ou strings separadas por vírgula, ponto e vírgula ou
    espaço. Valores vazios são ignorados.
    """

    if isinstance(markups_raw, str):
        if not markups_raw.strip():
            return []
        cleaned = markups_raw.replace("%", "")
        tokens = re.split(r"[;,\s]+", cleaned)
        values: List[float] = []
        for token in tokens:
            if not token.strip():
                continue
            values.append(float(token.strip()))
        return values

    return [float(value) for value in markups_raw]


__all__ = ["calculate_course_price", "parse_markups"]

