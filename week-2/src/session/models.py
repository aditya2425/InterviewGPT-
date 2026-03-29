"""Interview session data models."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.models.enums import Difficulty, Role, SessionStatus
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation


@dataclass
class InterviewTurn:
    """A single question-answer turn in an interview."""
    turn_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    turn_number: int = 0
    question: Question = field(default_factory=Question)
    answer: Answer | None = None
    evaluation: AnswerEvaluation | None = None
    follow_up_question: str = ""
    follow_up_answer: Answer | None = None
    follow_up_evaluation: AnswerEvaluation | None = None

    @property
    def is_answered(self) -> bool:
        return self.answer is not None and self.answer.text.strip() != ""

    @property
    def is_evaluated(self) -> bool:
        return self.evaluation is not None

    @property
    def score(self) -> float:
        if self.evaluation:
            return self.evaluation.overall_score
        return 0.0

    def to_dict(self) -> dict:
        d: dict = {
            "turn_id": self.turn_id,
            "turn_number": self.turn_number,
            "question": self.question.to_dict(),
        }
        if self.answer:
            d["answer"] = self.answer.to_dict()
        if self.evaluation:
            d["evaluation"] = self.evaluation.to_dict()
        if self.follow_up_question:
            d["follow_up_question"] = self.follow_up_question
        if self.follow_up_answer:
            d["follow_up_answer"] = self.follow_up_answer.to_dict()
        if self.follow_up_evaluation:
            d["follow_up_evaluation"] = self.follow_up_evaluation.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict) -> InterviewTurn:
        turn = cls(
            turn_id=data.get("turn_id", str(uuid.uuid4())),
            turn_number=data.get("turn_number", 0),
            question=Question.from_dict(data.get("question", {})),
            follow_up_question=data.get("follow_up_question", ""),
        )
        if "answer" in data:
            turn.answer = Answer.from_dict(data["answer"])
        if "evaluation" in data:
            turn.evaluation = AnswerEvaluation.from_dict(data["evaluation"])
        if "follow_up_answer" in data:
            turn.follow_up_answer = Answer.from_dict(data["follow_up_answer"])
        if "follow_up_evaluation" in data:
            turn.follow_up_evaluation = AnswerEvaluation.from_dict(data["follow_up_evaluation"])
        return turn


@dataclass
class InterviewSession:
    """A complete interview session."""
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    role: Role = Role.SOFTWARE_ENGINEER
    difficulty: Difficulty = Difficulty.MEDIUM
    status: SessionStatus = SessionStatus.NOT_STARTED
    turns: list[InterviewTurn] = field(default_factory=list)
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    completed_at: str = ""
    target_questions: int = 5

    @property
    def current_turn_number(self) -> int:
        return len(self.turns)

    @property
    def answered_count(self) -> int:
        return sum(1 for t in self.turns if t.is_answered)

    @property
    def is_complete(self) -> bool:
        return (self.status == SessionStatus.COMPLETED or
                self.answered_count >= self.target_questions)

    @property
    def average_score(self) -> float:
        scores = [t.score for t in self.turns if t.is_evaluated]
        return sum(scores) / len(scores) if scores else 0.0

    @property
    def total_duration(self) -> float:
        total = 0.0
        for t in self.turns:
            if t.answer:
                total += t.answer.duration_seconds
            if t.follow_up_answer:
                total += t.follow_up_answer.duration_seconds
        return total

    def add_turn(self, question: Question) -> InterviewTurn:
        turn = InterviewTurn(
            turn_number=len(self.turns) + 1,
            question=question,
        )
        self.turns.append(turn)
        if self.status == SessionStatus.NOT_STARTED:
            self.status = SessionStatus.IN_PROGRESS
        return turn

    def get_current_turn(self) -> InterviewTurn | None:
        unanswered = [t for t in self.turns if not t.is_answered]
        return unanswered[0] if unanswered else None

    def complete(self) -> None:
        self.status = SessionStatus.COMPLETED
        self.completed_at = datetime.now(timezone.utc).isoformat()

    def abandon(self) -> None:
        self.status = SessionStatus.ABANDONED
        self.completed_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "role": self.role.value,
            "difficulty": self.difficulty.value,
            "status": self.status.value,
            "turns": [t.to_dict() for t in self.turns],
            "created_at": self.created_at,
            "completed_at": self.completed_at,
            "target_questions": self.target_questions,
        }

    @classmethod
    def from_dict(cls, data: dict) -> InterviewSession:
        return cls(
            session_id=data.get("session_id", str(uuid.uuid4())),
            role=Role(data.get("role", "software_engineer")),
            difficulty=Difficulty(data.get("difficulty", "medium")),
            status=SessionStatus(data.get("status", "not_started")),
            turns=[InterviewTurn.from_dict(t) for t in data.get("turns", [])],
            created_at=data.get("created_at", ""),
            completed_at=data.get("completed_at", ""),
            target_questions=data.get("target_questions", 5),
        )
