"""Question generation and selection."""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass

from src.models.enums import Difficulty, QuestionType, Role
from src.models.questions import Question, QuestionBank
from src.questions.templates import build_question_bank


@dataclass
class GenerationConfig:
    """Configuration for question generation."""
    role: Role = Role.SOFTWARE_ENGINEER
    difficulty: Difficulty | None = None
    question_types: list[QuestionType] | None = None
    topics: list[str] | None = None
    count: int = 5
    seed: int | None = None


class QuestionGenerator:
    """Generate and select interview questions."""

    def __init__(self, bank: QuestionBank | None = None):
        self.bank = bank or QuestionBank()

    def load_defaults(self, role: Role = Role.SOFTWARE_ENGINEER) -> None:
        """Load default question templates into the bank."""
        questions = build_question_bank(role)
        for q in questions:
            self.bank.add(q)

    def select(self, config: GenerationConfig) -> list[Question]:
        """Select questions from the bank matching the config."""
        candidates = self.bank.questions[:]

        # Filter by difficulty
        if config.difficulty:
            candidates = [q for q in candidates if q.difficulty == config.difficulty]

        # Filter by question types
        if config.question_types:
            candidates = [q for q in candidates
                         if q.question_type in config.question_types]

        # Filter by topics
        if config.topics:
            lower_topics = [t.lower() for t in config.topics]
            candidates = [q for q in candidates if q.topic.lower() in lower_topics]

        # Filter by role
        candidates = [q for q in candidates if q.role == config.role]

        if not candidates:
            return []

        # Deterministic shuffle if seed given
        if config.seed is not None:
            rng = random.Random(config.seed)
            rng.shuffle(candidates)
        else:
            random.shuffle(candidates)

        return candidates[:config.count]

    def generate_custom(
        self,
        text: str,
        question_type: QuestionType = QuestionType.TECHNICAL,
        difficulty: Difficulty = Difficulty.MEDIUM,
        role: Role = Role.SOFTWARE_ENGINEER,
        topic: str = "general",
        expected_points: list[str] | None = None,
    ) -> Question:
        """Create a custom question (not from templates)."""
        return Question(
            text=text,
            question_type=question_type,
            difficulty=difficulty,
            role=role,
            topic=topic,
            expected_points=expected_points or [],
        )

    def get_follow_up(self, question: Question, answer_text: str) -> str:
        """Get a follow-up prompt based on the question and answer."""
        if question.follow_up_prompts:
            # Pick based on answer hash for determinism
            idx = int(hashlib.md5(answer_text.encode()).hexdigest(), 16)
            return question.follow_up_prompts[idx % len(question.follow_up_prompts)]
        return self._generate_generic_follow_up(question)

    def _generate_generic_follow_up(self, question: Question) -> str:
        """Generate a generic follow-up when no templates available."""
        follow_ups = {
            QuestionType.BEHAVIORAL: "Can you give another example of a similar situation?",
            QuestionType.TECHNICAL: "Can you explain the tradeoffs of your approach?",
            QuestionType.SYSTEM_DESIGN: "How would you scale this to 10x the traffic?",
            QuestionType.CODING: "What is the time and space complexity of your solution?",
            QuestionType.SITUATIONAL: "What would you do differently in hindsight?",
        }
        return follow_ups.get(question.question_type,
                              "Can you elaborate on your answer?")

    def question_count(self) -> int:
        return self.bank.count()

    def available_topics(self) -> list[str]:
        return self.bank.topics()
