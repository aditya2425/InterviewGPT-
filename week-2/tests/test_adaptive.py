"""Tests for adaptive difficulty engine."""

import pytest
from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.session.models import InterviewSession, InterviewTurn
from src.session.adaptive import AdaptiveEngine


def _make_session_with_scores(
    scores: list[float],
    difficulty: Difficulty = Difficulty.MEDIUM,
    topics: list[str] | None = None,
    qtypes: list[QuestionType] | None = None,
) -> InterviewSession:
    session = InterviewSession(difficulty=difficulty)
    for i, score in enumerate(scores):
        topic = topics[i] if topics and i < len(topics) else "general"
        qtype = qtypes[i] if qtypes and i < len(qtypes) else QuestionType.TECHNICAL
        turn = InterviewTurn(
            turn_number=i + 1,
            question=Question(text=f"Q{i+1}", topic=topic, question_type=qtype),
            answer=Answer(text=f"A{i+1}"),
            evaluation=AnswerEvaluation(
                overall_score=score,
                rating=AnswerRating.from_score(score),
            ),
        )
        session.turns.append(turn)
    return session


class TestSuggestDifficulty:
    def test_promote_on_high_scores(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([8.0, 8.0, 9.0], Difficulty.MEDIUM)
        assert engine.suggest_difficulty(session) == Difficulty.HARD

    def test_demote_on_low_scores(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([2.0, 3.0, 3.0], Difficulty.MEDIUM)
        assert engine.suggest_difficulty(session) == Difficulty.EASY

    def test_stay_on_moderate_scores(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([5.0, 6.0, 7.0], Difficulty.MEDIUM)
        assert engine.suggest_difficulty(session) == Difficulty.MEDIUM

    def test_no_promote_at_expert(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([9.0, 9.0], Difficulty.EXPERT)
        assert engine.suggest_difficulty(session) == Difficulty.EXPERT

    def test_no_demote_at_easy(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([2.0, 2.0], Difficulty.EASY)
        assert engine.suggest_difficulty(session) == Difficulty.EASY

    def test_empty_session(self):
        engine = AdaptiveEngine()
        session = InterviewSession(difficulty=Difficulty.MEDIUM)
        assert engine.suggest_difficulty(session) == Difficulty.MEDIUM


class TestSuggestTopics:
    def test_weak_topics(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores(
            [3.0, 8.0, 4.0],
            topics=["algorithms", "databases", "algorithms"],
        )
        weak = engine.suggest_topics(session)
        assert "algorithms" in weak
        assert "databases" not in weak

    def test_no_weak_topics(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([8.0, 9.0], topics=["a", "b"])
        assert engine.suggest_topics(session) == []

    def test_empty_session(self):
        engine = AdaptiveEngine()
        session = InterviewSession()
        assert engine.suggest_topics(session) == []


class TestSuggestQuestionTypes:
    def test_weak_types(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores(
            [3.0, 8.0, 4.0],
            qtypes=[QuestionType.CODING, QuestionType.BEHAVIORAL, QuestionType.CODING],
        )
        weak = engine.suggest_question_types(session)
        assert QuestionType.CODING in weak

    def test_empty_returns_all(self):
        engine = AdaptiveEngine()
        session = InterviewSession()
        types = engine.suggest_question_types(session)
        assert len(types) == len(QuestionType)


class TestShouldAddFollowUp:
    def test_moderate_score(self):
        engine = AdaptiveEngine()
        assert engine.should_add_follow_up(5.0) is True
        assert engine.should_add_follow_up(7.0) is True

    def test_high_score_no_follow_up(self):
        engine = AdaptiveEngine()
        assert engine.should_add_follow_up(9.0) is False

    def test_low_score_no_follow_up(self):
        engine = AdaptiveEngine()
        assert engine.should_add_follow_up(2.0) is False

    def test_boundary_values(self):
        engine = AdaptiveEngine()
        assert engine.should_add_follow_up(3.0) is True
        assert engine.should_add_follow_up(8.0) is True
        assert engine.should_add_follow_up(2.9) is False
        assert engine.should_add_follow_up(8.1) is False


class TestPerformanceTrend:
    def test_improving(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([3.0, 4.0, 7.0, 8.0])
        assert engine.performance_trend(session) == "improving"

    def test_declining(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([8.0, 7.0, 4.0, 3.0])
        assert engine.performance_trend(session) == "declining"

    def test_stable(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([6.0, 6.0, 6.0, 6.0])
        assert engine.performance_trend(session) == "stable"

    def test_insufficient_data(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([5.0])
        assert engine.performance_trend(session) == "insufficient_data"

    def test_empty(self):
        engine = AdaptiveEngine()
        assert engine.performance_trend(InterviewSession()) == "insufficient_data"


class TestDifficultySummary:
    def test_summary_keys(self):
        engine = AdaptiveEngine()
        session = _make_session_with_scores([5.0, 6.0])
        summary = engine.session_difficulty_summary(session)
        assert "current_difficulty" in summary
        assert "suggested_difficulty" in summary
        assert "weak_topics" in summary
        assert "performance_trend" in summary
        assert "average_score" in summary
