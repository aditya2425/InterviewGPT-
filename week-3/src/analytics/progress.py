"""Progress tracking across sessions."""

from __future__ import annotations

from datetime import datetime
from src.models.enums import Difficulty, QuestionType
from src.session.models import InterviewSession


class ProgressTracker:
    """Track improvement over time across multiple sessions."""

    def __init__(self, sessions: list[InterviewSession] | None = None):
        self.sessions = sorted(
            sessions or [],
            key=lambda s: s.created_at,
        )

    def add_session(self, session: InterviewSession) -> None:
        self.sessions.append(session)
        self.sessions.sort(key=lambda s: s.created_at)

    def score_timeline(self) -> list[tuple[str, float]]:
        """Return (timestamp, average_score) pairs in chronological order."""
        timeline = []
        for session in self.sessions:
            if session.average_score > 0:
                timeline.append((session.created_at, round(session.average_score, 2)))
        return timeline

    def improvement_rate(self) -> float:
        """Score improvement from first to last session (percentage)."""
        timeline = self.score_timeline()
        if len(timeline) < 2:
            return 0.0
        first = timeline[0][1]
        last = timeline[-1][1]
        if first == 0:
            return 0.0
        return round(((last - first) / first) * 100, 2)

    def moving_average(self, window: int = 3) -> list[float]:
        """Calculate moving average of session scores."""
        scores = [s.average_score for s in self.sessions if s.average_score > 0]
        if len(scores) < window:
            return scores[:]
        result = []
        for i in range(len(scores) - window + 1):
            avg = sum(scores[i:i + window]) / window
            result.append(round(avg, 2))
        return result

    def difficulty_progression(self) -> list[tuple[str, str]]:
        """Track difficulty changes over sessions."""
        progression = []
        for session in self.sessions:
            progression.append((session.created_at, session.difficulty.value))
        return progression

    def topic_mastery(self) -> dict[str, str]:
        """Classify each topic as mastered/improving/struggling."""
        topic_scores: dict[str, list[float]] = {}
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_evaluated and turn.question.topic:
                    topic = turn.question.topic
                    topic_scores.setdefault(topic, []).append(turn.score)

        mastery = {}
        for topic, scores in topic_scores.items():
            avg = sum(scores) / len(scores)
            if avg >= 7.5:
                mastery[topic] = "mastered"
            elif avg >= 5.0:
                mastery[topic] = "improving"
            else:
                mastery[topic] = "struggling"
        return mastery

    def questions_by_type_count(self) -> dict[str, int]:
        """Count questions answered per type."""
        counts: dict[str, int] = {}
        for session in self.sessions:
            for turn in session.turns:
                if turn.is_answered:
                    qt = turn.question.question_type.value
                    counts[qt] = counts.get(qt, 0) + 1
        return counts

    def streak(self) -> int:
        """Count consecutive sessions with average score >= 6.0."""
        count = 0
        for session in reversed(self.sessions):
            if session.average_score >= 6.0:
                count += 1
            else:
                break
        return count

    def to_dict(self) -> dict:
        return {
            "session_count": len(self.sessions),
            "score_timeline": self.score_timeline(),
            "improvement_rate": self.improvement_rate(),
            "moving_average": self.moving_average(),
            "difficulty_progression": self.difficulty_progression(),
            "topic_mastery": self.topic_mastery(),
            "questions_by_type": self.questions_by_type_count(),
            "current_streak": self.streak(),
        }
