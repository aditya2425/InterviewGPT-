"""Question data models."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from src.models.enums import Difficulty, QuestionType, Role


@dataclass
class Question:
    """A single interview question."""
    question_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    text: str = ""
    question_type: QuestionType = QuestionType.TECHNICAL
    difficulty: Difficulty = Difficulty.MEDIUM
    role: Role = Role.SOFTWARE_ENGINEER
    topic: str = ""
    subtopic: str = ""
    expected_points: list[str] = field(default_factory=list)
    follow_up_prompts: list[str] = field(default_factory=list)
    time_limit_seconds: int = 300
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "text": self.text,
            "question_type": self.question_type.value,
            "difficulty": self.difficulty.value,
            "role": self.role.value,
            "topic": self.topic,
            "subtopic": self.subtopic,
            "expected_points": self.expected_points,
            "follow_up_prompts": self.follow_up_prompts,
            "time_limit_seconds": self.time_limit_seconds,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Question:
        return cls(
            question_id=data.get("question_id", str(uuid.uuid4())),
            text=data.get("text", ""),
            question_type=QuestionType(data.get("question_type", "technical")),
            difficulty=Difficulty(data.get("difficulty", "medium")),
            role=Role(data.get("role", "software_engineer")),
            topic=data.get("topic", ""),
            subtopic=data.get("subtopic", ""),
            expected_points=data.get("expected_points", []),
            follow_up_prompts=data.get("follow_up_prompts", []),
            time_limit_seconds=data.get("time_limit_seconds", 300),
            metadata=data.get("metadata", {}),
        )


@dataclass
class QuestionBank:
    """Collection of interview questions."""
    questions: list[Question] = field(default_factory=list)

    def add(self, question: Question) -> None:
        self.questions.append(question)

    def get_by_id(self, question_id: str) -> Question | None:
        for q in self.questions:
            if q.question_id == question_id:
                return q
        return None

    def filter(
        self,
        question_type: QuestionType | None = None,
        difficulty: Difficulty | None = None,
        role: Role | None = None,
        topic: str = "",
    ) -> list[Question]:
        """Filter questions by criteria."""
        results = self.questions[:]
        if question_type:
            results = [q for q in results if q.question_type == question_type]
        if difficulty:
            results = [q for q in results if q.difficulty == difficulty]
        if role:
            results = [q for q in results if q.role == role]
        if topic:
            results = [q for q in results if q.topic.lower() == topic.lower()]
        return results

    def count(self) -> int:
        return len(self.questions)

    def topics(self) -> list[str]:
        """Get unique topics."""
        return sorted(set(q.topic for q in self.questions if q.topic))

    def to_dict(self) -> dict:
        return {"questions": [q.to_dict() for q in self.questions]}

    @classmethod
    def from_dict(cls, data: dict) -> QuestionBank:
        return cls(
            questions=[Question.from_dict(q) for q in data.get("questions", [])]
        )
