"""Tests for performance statistics."""

import pytest
from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.session.models import InterviewSession, InterviewTurn
from src.analytics.stats import PerformanceStats


def _make_turn(score, topic="general", qtype=QuestionType.TECHNICAL,
               difficulty=Difficulty.MEDIUM, duration=30.0):
    return InterviewTurn(
        question=Question(topic=topic, question_type=qtype, difficulty=difficulty),
        answer=Answer(text="answer", duration_seconds=duration),
        evaluation=AnswerEvaluation(
            overall_score=score, rating=AnswerRating.from_score(score),
        ),
    )


def _make_session(scores, topics=None, qtypes=None, difficulty=Difficulty.MEDIUM):
    session = InterviewSession(difficulty=difficulty)
    for i, score in enumerate(scores):
        topic = topics[i] if topics else "general"
        qtype = qtypes[i] if qtypes else QuestionType.TECHNICAL
        session.turns.append(_make_turn(score, topic, qtype, difficulty))
    return session


class TestBasicStats:
    def test_empty(self):
        stats = PerformanceStats()
        assert stats.total_sessions() == 0
        assert stats.total_questions_answered() == 0
        assert stats.overall_average_score() == 0.0

    def test_single_session(self):
        stats = PerformanceStats([_make_session([7.0, 8.0, 6.0])])
        assert stats.total_sessions() == 1
        assert stats.total_questions_answered() == 3
        assert stats.overall_average_score() == pytest.approx(7.0)

    def test_multiple_sessions(self):
        stats = PerformanceStats([
            _make_session([8.0, 8.0]),
            _make_session([6.0, 6.0]),
        ])
        assert stats.total_sessions() == 2
        assert stats.total_questions_answered() == 4
        assert stats.overall_average_score() == pytest.approx(7.0)

    def test_add_session(self):
        stats = PerformanceStats()
        stats.add_session(_make_session([5.0]))
        assert stats.total_sessions() == 1


class TestScoreStdDev:
    def test_no_variance(self):
        stats = PerformanceStats([_make_session([5.0, 5.0, 5.0])])
        assert stats.score_std_dev() == 0.0

    def test_with_variance(self):
        stats = PerformanceStats([_make_session([4.0, 6.0, 8.0])])
        assert stats.score_std_dev() > 0

    def test_single_score(self):
        stats = PerformanceStats([_make_session([5.0])])
        assert stats.score_std_dev() == 0.0

    def test_empty(self):
        assert PerformanceStats().score_std_dev() == 0.0


class TestPassingRate:
    def test_all_passing(self):
        stats = PerformanceStats([_make_session([7.0, 8.0, 9.0])])
        assert stats.passing_rate() == 1.0

    def test_partial_passing(self):
        stats = PerformanceStats([_make_session([3.0, 4.0, 7.0])])
        assert stats.passing_rate() == pytest.approx(1 / 3)

    def test_custom_threshold(self):
        stats = PerformanceStats([_make_session([7.0, 8.0])])
        assert stats.passing_rate(threshold=8.0) == 0.5

    def test_empty(self):
        assert PerformanceStats().passing_rate() == 0.0


class TestScoreBreakdowns:
    def test_by_difficulty(self):
        stats = PerformanceStats([
            _make_session([8.0, 8.0], difficulty=Difficulty.EASY),
            _make_session([5.0, 5.0], difficulty=Difficulty.HARD),
        ])
        by_diff = stats.score_by_difficulty()
        assert by_diff["easy"] == 8.0
        assert by_diff["hard"] == 5.0

    def test_by_question_type(self):
        stats = PerformanceStats([_make_session(
            [8.0, 5.0],
            qtypes=[QuestionType.TECHNICAL, QuestionType.BEHAVIORAL],
        )])
        by_type = stats.score_by_question_type()
        assert by_type["technical"] == 8.0
        assert by_type["behavioral"] == 5.0

    def test_by_topic(self):
        stats = PerformanceStats([_make_session(
            [9.0, 4.0], topics=["algorithms", "databases"],
        )])
        by_topic = stats.score_by_topic()
        assert by_topic["algorithms"] == 9.0
        assert by_topic["databases"] == 4.0


class TestRatingDistribution:
    def test_distribution(self):
        stats = PerformanceStats([_make_session([9.0, 7.0, 4.0])])
        dist = stats.rating_distribution()
        assert dist.get("excellent", 0) == 1
        assert dist.get("good", 0) == 1
        assert dist.get("needs_improvement", 0) == 1

    def test_empty(self):
        assert PerformanceStats().rating_distribution() == {}


class TestTopicRanking:
    def test_strongest(self):
        stats = PerformanceStats([_make_session(
            [9.0, 5.0, 7.0], topics=["a", "b", "c"],
        )])
        strongest = stats.strongest_topics(2)
        assert strongest[0][0] == "a"
        assert len(strongest) == 2

    def test_weakest(self):
        stats = PerformanceStats([_make_session(
            [9.0, 3.0, 7.0], topics=["a", "b", "c"],
        )])
        weakest = stats.weakest_topics(1)
        assert weakest[0][0] == "b"


class TestTiming:
    def test_total_time(self):
        stats = PerformanceStats([_make_session([5.0, 5.0])])  # 30s each
        assert stats.total_time_seconds() == 60.0

    def test_avg_time(self):
        stats = PerformanceStats([_make_session([5.0, 5.0])])
        assert stats.avg_time_per_question() == 30.0

    def test_empty_time(self):
        assert PerformanceStats().avg_time_per_question() == 0.0


class TestToDict:
    def test_keys(self):
        stats = PerformanceStats([_make_session([7.0])])
        d = stats.to_dict()
        assert "total_sessions" in d
        assert "overall_average" in d
        assert "passing_rate" in d
        assert "by_difficulty" in d
        assert "strongest_topics" in d
