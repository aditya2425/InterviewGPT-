"""Evaluation criteria definitions."""

from __future__ import annotations

from src.models.enums import QuestionType
from src.models.answers import EvaluationCriterion


# ── Standard Criteria ────────────────────────────────────────

def relevance_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="relevance",
        max_score=10.0,
        weight=1.5,
        feedback="",
    )


def completeness_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="completeness",
        max_score=10.0,
        weight=1.5,
        feedback="",
    )


def clarity_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="clarity",
        max_score=10.0,
        weight=1.0,
        feedback="",
    )


def depth_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="depth",
        max_score=10.0,
        weight=1.0,
        feedback="",
    )


def structure_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="structure",
        max_score=10.0,
        weight=0.5,
        feedback="",
    )


def examples_criterion() -> EvaluationCriterion:
    return EvaluationCriterion(
        name="examples",
        max_score=10.0,
        weight=0.5,
        feedback="",
    )


# ── Per Question-Type Criteria Sets ──────────────────────────

def get_criteria_for_type(qtype: QuestionType) -> list[EvaluationCriterion]:
    """Get the appropriate evaluation criteria for a question type."""
    base = [relevance_criterion(), completeness_criterion(), clarity_criterion()]

    if qtype == QuestionType.BEHAVIORAL:
        base.append(EvaluationCriterion(
            name="star_format", max_score=10.0, weight=1.0,
            feedback="",
        ))
        base.append(examples_criterion())

    elif qtype == QuestionType.TECHNICAL:
        base.append(depth_criterion())
        base.append(EvaluationCriterion(
            name="accuracy", max_score=10.0, weight=1.5,
            feedback="",
        ))

    elif qtype == QuestionType.SYSTEM_DESIGN:
        base.append(EvaluationCriterion(
            name="scalability", max_score=10.0, weight=1.0,
            feedback="",
        ))
        base.append(EvaluationCriterion(
            name="tradeoffs", max_score=10.0, weight=1.0,
            feedback="",
        ))
        base.append(structure_criterion())

    elif qtype == QuestionType.CODING:
        base.append(EvaluationCriterion(
            name="correctness", max_score=10.0, weight=2.0,
            feedback="",
        ))
        base.append(EvaluationCriterion(
            name="complexity_analysis", max_score=10.0, weight=1.0,
            feedback="",
        ))

    elif qtype == QuestionType.SITUATIONAL:
        base.append(EvaluationCriterion(
            name="practicality", max_score=10.0, weight=1.0,
            feedback="",
        ))
        base.append(EvaluationCriterion(
            name="leadership", max_score=10.0, weight=0.5,
            feedback="",
        ))

    return base


def total_weight(criteria: list[EvaluationCriterion]) -> float:
    """Sum of all criteria weights."""
    return sum(c.weight for c in criteria)
