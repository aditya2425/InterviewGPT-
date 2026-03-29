"""Answer and evaluation data models."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.models.enums import AnswerRating


@dataclass
class Answer:
    """A candidate's answer to a question."""
    answer_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    question_id: str = ""
    text: str = ""
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    duration_seconds: float = 0.0
    is_follow_up: bool = False
    parent_answer_id: str = ""

    def word_count(self) -> int:
        return len(self.text.split())

    def to_dict(self) -> dict:
        return {
            "answer_id": self.answer_id,
            "question_id": self.question_id,
            "text": self.text,
            "timestamp": self.timestamp,
            "duration_seconds": self.duration_seconds,
            "is_follow_up": self.is_follow_up,
            "parent_answer_id": self.parent_answer_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Answer:
        return cls(
            answer_id=data.get("answer_id", str(uuid.uuid4())),
            question_id=data.get("question_id", ""),
            text=data.get("text", ""),
            timestamp=data.get("timestamp", ""),
            duration_seconds=data.get("duration_seconds", 0.0),
            is_follow_up=data.get("is_follow_up", False),
            parent_answer_id=data.get("parent_answer_id", ""),
        )


@dataclass
class EvaluationCriterion:
    """A single evaluation criterion with score and feedback."""
    name: str = ""
    score: float = 0.0
    max_score: float = 10.0
    feedback: str = ""
    weight: float = 1.0

    def weighted_score(self) -> float:
        return self.score * self.weight

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "score": self.score,
            "max_score": self.max_score,
            "feedback": self.feedback,
            "weight": self.weight,
        }

    @classmethod
    def from_dict(cls, data: dict) -> EvaluationCriterion:
        return cls(
            name=data.get("name", ""),
            score=data.get("score", 0.0),
            max_score=data.get("max_score", 10.0),
            feedback=data.get("feedback", ""),
            weight=data.get("weight", 1.0),
        )


@dataclass
class AnswerEvaluation:
    """Complete evaluation of an answer."""
    evaluation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    answer_id: str = ""
    question_id: str = ""
    overall_score: float = 0.0
    rating: AnswerRating = AnswerRating.POOR
    criteria: list[EvaluationCriterion] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    improvements: list[str] = field(default_factory=list)
    sample_answer: str = ""
    expected_points_covered: list[str] = field(default_factory=list)
    expected_points_missed: list[str] = field(default_factory=list)

    def passing(self, threshold: float = 6.0) -> bool:
        return self.overall_score >= threshold

    def criteria_avg(self) -> float:
        if not self.criteria:
            return 0.0
        total_weight = sum(c.weight for c in self.criteria)
        if total_weight == 0:
            return 0.0
        return sum(c.weighted_score() for c in self.criteria) / total_weight

    def to_dict(self) -> dict:
        return {
            "evaluation_id": self.evaluation_id,
            "answer_id": self.answer_id,
            "question_id": self.question_id,
            "overall_score": self.overall_score,
            "rating": self.rating.value,
            "criteria": [c.to_dict() for c in self.criteria],
            "strengths": self.strengths,
            "improvements": self.improvements,
            "sample_answer": self.sample_answer,
            "expected_points_covered": self.expected_points_covered,
            "expected_points_missed": self.expected_points_missed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> AnswerEvaluation:
        return cls(
            evaluation_id=data.get("evaluation_id", str(uuid.uuid4())),
            answer_id=data.get("answer_id", ""),
            question_id=data.get("question_id", ""),
            overall_score=data.get("overall_score", 0.0),
            rating=AnswerRating(data.get("rating", "poor")),
            criteria=[EvaluationCriterion.from_dict(c) for c in data.get("criteria", [])],
            strengths=data.get("strengths", []),
            improvements=data.get("improvements", []),
            sample_answer=data.get("sample_answer", ""),
            expected_points_covered=data.get("expected_points_covered", []),
            expected_points_missed=data.get("expected_points_missed", []),
        )
