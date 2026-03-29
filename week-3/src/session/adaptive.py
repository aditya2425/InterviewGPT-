"""Adaptive difficulty and question selection."""

from __future__ import annotations

from src.models.enums import Difficulty, QuestionType
from src.session.models import InterviewSession


class AdaptiveEngine:
    """Adjust interview difficulty and topic focus based on performance."""

    # Difficulty progression thresholds
    PROMOTE_THRESHOLD = 7.5   # Average score to increase difficulty
    DEMOTE_THRESHOLD = 4.0    # Average score to decrease difficulty

    DIFFICULTY_ORDER = [Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD, Difficulty.EXPERT]

    def suggest_difficulty(self, session: InterviewSession) -> Difficulty:
        """Suggest next difficulty based on session performance."""
        if not session.turns or session.average_score == 0:
            return session.difficulty

        avg = session.average_score
        current_idx = self.DIFFICULTY_ORDER.index(session.difficulty)

        if avg >= self.PROMOTE_THRESHOLD and current_idx < len(self.DIFFICULTY_ORDER) - 1:
            return self.DIFFICULTY_ORDER[current_idx + 1]
        elif avg <= self.DEMOTE_THRESHOLD and current_idx > 0:
            return self.DIFFICULTY_ORDER[current_idx - 1]
        return session.difficulty

    def suggest_topics(self, session: InterviewSession) -> list[str]:
        """Suggest topics to focus on based on weak areas."""
        topic_scores: dict[str, list[float]] = {}

        for turn in session.turns:
            if turn.is_evaluated and turn.question.topic:
                topic = turn.question.topic
                topic_scores.setdefault(topic, []).append(turn.score)

        if not topic_scores:
            return []

        # Return topics with lowest average scores
        topic_avgs = {
            topic: sum(scores) / len(scores)
            for topic, scores in topic_scores.items()
        }
        sorted_topics = sorted(topic_avgs.items(), key=lambda x: x[1])
        return [topic for topic, _ in sorted_topics if topic_avgs[topic] < 7.0]

    def suggest_question_types(self, session: InterviewSession) -> list[QuestionType]:
        """Suggest question types to focus on based on weak performance."""
        type_scores: dict[QuestionType, list[float]] = {}

        for turn in session.turns:
            if turn.is_evaluated:
                qtype = turn.question.question_type
                type_scores.setdefault(qtype, []).append(turn.score)

        if not type_scores:
            return list(QuestionType)

        # Return types with below-average performance
        overall_avg = session.average_score
        weak_types = [
            qtype for qtype, scores in type_scores.items()
            if sum(scores) / len(scores) < overall_avg
        ]
        return weak_types if weak_types else list(QuestionType)

    def should_add_follow_up(self, score: float) -> bool:
        """Determine if a follow-up question should be asked."""
        # Follow-up for moderate scores (not too good, not too bad)
        return 3.0 <= score <= 8.0

    def performance_trend(self, session: InterviewSession) -> str:
        """Analyze performance trend across the session."""
        scores = [t.score for t in session.turns if t.is_evaluated]
        if len(scores) < 2:
            return "insufficient_data"

        first_half = scores[:len(scores) // 2]
        second_half = scores[len(scores) // 2:]

        first_avg = sum(first_half) / len(first_half)
        second_avg = sum(second_half) / len(second_half)

        diff = second_avg - first_avg
        if diff > 1.0:
            return "improving"
        elif diff < -1.0:
            return "declining"
        return "stable"

    def session_difficulty_summary(self, session: InterviewSession) -> dict:
        """Summary of adaptive difficulty analysis."""
        return {
            "current_difficulty": session.difficulty.value,
            "suggested_difficulty": self.suggest_difficulty(session).value,
            "weak_topics": self.suggest_topics(session),
            "weak_question_types": [qt.value for qt in self.suggest_question_types(session)],
            "performance_trend": self.performance_trend(session),
            "average_score": round(session.average_score, 2),
        }
