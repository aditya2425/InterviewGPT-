"""Enumerations for InterviewGPT."""

from __future__ import annotations

from enum import Enum


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class QuestionType(str, Enum):
    BEHAVIORAL = "behavioral"
    TECHNICAL = "technical"
    SYSTEM_DESIGN = "system_design"
    CODING = "coding"
    SITUATIONAL = "situational"


class Role(str, Enum):
    SOFTWARE_ENGINEER = "software_engineer"
    FRONTEND_ENGINEER = "frontend_engineer"
    BACKEND_ENGINEER = "backend_engineer"
    DATA_ENGINEER = "data_engineer"
    ML_ENGINEER = "ml_engineer"
    DEVOPS_ENGINEER = "devops_engineer"
    PRODUCT_MANAGER = "product_manager"
    DATA_SCIENTIST = "data_scientist"


class AnswerRating(str, Enum):
    EXCELLENT = "excellent"      # 9-10
    GOOD = "good"                # 7-8
    SATISFACTORY = "satisfactory"  # 5-6
    NEEDS_IMPROVEMENT = "needs_improvement"  # 3-4
    POOR = "poor"                # 1-2

    @classmethod
    def from_score(cls, score: float) -> AnswerRating:
        if score >= 9.0:
            return cls.EXCELLENT
        elif score >= 7.0:
            return cls.GOOD
        elif score >= 5.0:
            return cls.SATISFACTORY
        elif score >= 3.0:
            return cls.NEEDS_IMPROVEMENT
        return cls.POOR


class SessionStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ABANDONED = "abandoned"
