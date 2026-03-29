"""Interview performance statistics."""

from __future__ import annotations

import math
from collections import Counter

from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.session.models import InterviewSession


class PerformanceStats:
    """Compute statistics across interview sessions."""

    def __init__(self, sessions: list[InterviewSession] | None = None):
        self.sessions = sessions or []

    def add_session(self, session: InterviewSession) -> None:
        self.sessions.append(session)

    def total_sessions(self) -> int:
        return len(self.sessions)

    def total_questions_answered(self) -> int:
        return sum(s.answered_count for s in self.sessions)

    def overall_average_score(self) -> float:
        all_scores = self._all_scores()
        return sum(all_scores) / len(all_scores) if all_scores else 0.0

    def score_std_dev(self) -> float:
        scores = self._all_scores()
        if len(scores) < 2:
            return 0.0
        avg = sum(scores) / len(scores)
        variance = sum((s - avg) ** 2 for s in scores) / (len(scores) - 1)
        return math.sqrt(variance)

    def passing_rate(self, threshold: float = 6.0) -> float:
        scores = self._all_scores()
        if not scores:
            return 0.0
        passing = sum(1 for s in scores if s >= threshold)
        return passing / len(scores)

    def score_by_difficulty(self) -> dict[str, float]:
        difficulty_scores: dict[str, list[float]] = {}
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated:
                    d = turn.question.difficulty.value
                    difficulty_scores.setdefault(d, []).append(turn.score)
        return {
            d: sum(scores) / len(scores)
            for d, scores in difficulty_scores.items()
            if scores
        }

    def score_by_question_type(self) -> dict[str, float]:
        type_scores: dict[str, list[float]] = {}
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated:
                    qt = turn.question.question_type.value
                    type_scores.setdefault(qt, []).append(turn.score)
        return {
            qt: sum(scores) / len(scores)
            for qt, scores in type_scores.items()
            if scores
        }

    def score_by_topic(self) -> dict[str, float]:
        topic_scores: dict[str, list[float]] = {}
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated and turn.question.topic:
                    topic = turn.question.topic
                    topic_scores.setdefault(topic, []).append(turn.score)
        return {
            t: sum(scores) / len(scores)
            for t, scores in topic_scores.items()
            if scores
        }

    def rating_distribution(self) -> dict[str, int]:
        ratings: list[str] = []
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated:
                    ratings.append(turn.evaluation.rating.value)
        return dict(Counter(ratings))

    def strongest_topics(self, n: int = 3) -> list[tuple[str, float]]:
        by_topic = self.score_by_topic()
        sorted_topics = sorted(by_topic.items(), key=lambda x: -x[1])
        return sorted_topics[:n]

    def weakest_topics(self, n: int = 3) -> list[tuple[str, float]]:
        by_topic = self.score_by_topic()
        sorted_topics = sorted(by_topic.items(), key=lambda x: x[1])
        return sorted_topics[:n]

    def total_time_seconds(self) -> float:
        return sum(s.total_duration for s in self.sessions)

    def avg_time_per_question(self) -> float:
        total_time = self.total_time_seconds()
        total_q = self.total_questions_answered()
        return total_time / total_q if total_q else 0.0

    def to_dict(self) -> dict:
        return {
            "total_sessions": self.total_sessions(),
            "total_questions": self.total_questions_answered(),
            "overall_average": round(self.overall_average_score(), 2),
            "score_std_dev": round(self.score_std_dev(), 2),
            "passing_rate": round(self.passing_rate(), 2),
            "by_difficulty": self.score_by_difficulty(),
            "by_question_type": self.score_by_question_type(),
            "by_topic": self.score_by_topic(),
            "rating_distribution": self.rating_distribution(),
            "strongest_topics": self.strongest_topics(),
            "weakest_topics": self.weakest_topics(),
            "total_time_seconds": round(self.total_time_seconds(), 1),
            "avg_time_per_question": round(self.avg_time_per_question(), 1),
        }

    def _all_scores(self) -> list[float]:
        scores = []
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated:
                    scores.append(turn.score)
        return scores
