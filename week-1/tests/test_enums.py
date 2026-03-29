"""Tests for enumerations."""

import pytest
from src.models.enums import (
    Difficulty, QuestionType, Role, AnswerRating, SessionStatus,
)


class TestDifficulty:
    def test_values(self):
        assert Difficulty.EASY.value == "easy"
        assert Difficulty.MEDIUM.value == "medium"
        assert Difficulty.HARD.value == "hard"
        assert Difficulty.EXPERT.value == "expert"

    def test_from_string(self):
        assert Difficulty("easy") == Difficulty.EASY
        assert Difficulty("hard") == Difficulty.HARD

    def test_all_members(self):
        assert len(Difficulty) == 4


class TestQuestionType:
    def test_values(self):
        assert QuestionType.BEHAVIORAL.value == "behavioral"
        assert QuestionType.TECHNICAL.value == "technical"
        assert QuestionType.SYSTEM_DESIGN.value == "system_design"
        assert QuestionType.CODING.value == "coding"
        assert QuestionType.SITUATIONAL.value == "situational"

    def test_all_members(self):
        assert len(QuestionType) == 5


class TestRole:
    def test_values(self):
        assert Role.SOFTWARE_ENGINEER.value == "software_engineer"
        assert Role.ML_ENGINEER.value == "ml_engineer"
        assert Role.PRODUCT_MANAGER.value == "product_manager"

    def test_all_members(self):
        assert len(Role) == 8


class TestAnswerRating:
    def test_from_score_excellent(self):
        assert AnswerRating.from_score(9.5) == AnswerRating.EXCELLENT
        assert AnswerRating.from_score(9.0) == AnswerRating.EXCELLENT

    def test_from_score_good(self):
        assert AnswerRating.from_score(8.0) == AnswerRating.GOOD
        assert AnswerRating.from_score(7.0) == AnswerRating.GOOD

    def test_from_score_satisfactory(self):
        assert AnswerRating.from_score(6.0) == AnswerRating.SATISFACTORY
        assert AnswerRating.from_score(5.0) == AnswerRating.SATISFACTORY

    def test_from_score_needs_improvement(self):
        assert AnswerRating.from_score(4.0) == AnswerRating.NEEDS_IMPROVEMENT
        assert AnswerRating.from_score(3.0) == AnswerRating.NEEDS_IMPROVEMENT

    def test_from_score_poor(self):
        assert AnswerRating.from_score(2.0) == AnswerRating.POOR
        assert AnswerRating.from_score(0.0) == AnswerRating.POOR

    def test_boundaries(self):
        assert AnswerRating.from_score(8.9) == AnswerRating.GOOD
        assert AnswerRating.from_score(6.9) == AnswerRating.SATISFACTORY
        assert AnswerRating.from_score(4.9) == AnswerRating.NEEDS_IMPROVEMENT
        assert AnswerRating.from_score(2.9) == AnswerRating.POOR


class TestSessionStatus:
    def test_values(self):
        assert SessionStatus.NOT_STARTED.value == "not_started"
        assert SessionStatus.IN_PROGRESS.value == "in_progress"
        assert SessionStatus.COMPLETED.value == "completed"
        assert SessionStatus.ABANDONED.value == "abandoned"
