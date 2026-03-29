"""Tests for progress tracking."""

import pytest
from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.session.models import InterviewSession, InterviewTurn
from src.analytics.progress import ProgressTracker


def _make_session(scores, difficulty=Difficulty.MEDIUM, topics=None,
                  qtypes=None, created_at="2026-01-01T00:00:00"):
    session = InterviewSession(difficulty=difficulty, created_at=created_at)
    for i, score in enumerate(scores):
        topic = topics[i] if topics else "general"
        qtype = qtypes[i] if qtypes else QuestionType.TECHNICAL
        turn = InterviewTurn(
            question=Question(topic=topic, question_type=qtype, difficulty=difficulty),
            answer=Answer(text="answer"),
            evaluation=AnswerEvaluation(overall_score=score, rating=AnswerRating.from_score(score)),
        )
        session.turns.append(turn)
    return session


class TestScoreTimeline:
    def test_chronological(self):
        tracker = ProgressTracker([
            _make_session([5.0], created_at="2026-01-01"),
            _make_session([7.0], created_at="2026-01-02"),
            _make_session([8.0], created_at="2026-01-03"),
        ])
        timeline = tracker.score_timeline()
        assert len(timeline) == 3
        assert timeline[0][1] == 5.0
        assert timeline[2][1] == 8.0

    def test_empty(self):
        assert ProgressTracker().score_timeline() == []

    def test_skips_zero_score(self):
        tracker = ProgressTracker([
            _make_session([7.0], created_at="2026-01-01"),
            InterviewSession(created_at="2026-01-02"),  # no answers
        ])
        assert len(tracker.score_timeline()) == 1


class TestImprovementRate:
    def test_improvement(self):
        tracker = ProgressTracker([
            _make_session([5.0], created_at="2026-01-01"),
            _make_session([7.5], created_at="2026-01-02"),
        ])
        rate = tracker.improvement_rate()
        assert rate == 50.0  # (7.5 - 5.0) / 5.0 * 100

    def test_decline(self):
        tracker = ProgressTracker([
            _make_session([8.0], created_at="2026-01-01"),
            _make_session([4.0], created_at="2026-01-02"),
        ])
        assert tracker.improvement_rate() == -50.0

    def test_no_change(self):
        tracker = ProgressTracker([
            _make_session([6.0], created_at="2026-01-01"),
            _make_session([6.0], created_at="2026-01-02"),
        ])
        assert tracker.improvement_rate() == 0.0

    def test_single_session(self):
        tracker = ProgressTracker([_make_session([7.0])])
        assert tracker.improvement_rate() == 0.0

    def test_empty(self):
        assert ProgressTracker().improvement_rate() == 0.0


class TestMovingAverage:
    def test_window_3(self):
        tracker = ProgressTracker([
            _make_session([4.0], created_at="2026-01-01"),
            _make_session([6.0], created_at="2026-01-02"),
            _make_session([8.0], created_at="2026-01-03"),
            _make_session([7.0], created_at="2026-01-04"),
        ])
        ma = tracker.moving_average(window=3)
        assert len(ma) == 2
        assert ma[0] == 6.0  # (4+6+8)/3
        assert ma[1] == 7.0  # (6+8+7)/3

    def test_window_larger_than_data(self):
        tracker = ProgressTracker([_make_session([5.0], created_at="2026-01-01")])
        ma = tracker.moving_average(window=3)
        assert ma == [5.0]

    def test_empty(self):
        assert ProgressTracker().moving_average() == []


class TestDifficultyProgression:
    def test_tracks_difficulty(self):
        tracker = ProgressTracker([
            _make_session([5.0], Difficulty.EASY, created_at="2026-01-01"),
            _make_session([7.0], Difficulty.MEDIUM, created_at="2026-01-02"),
            _make_session([8.0], Difficulty.HARD, created_at="2026-01-03"),
        ])
        prog = tracker.difficulty_progression()
        assert len(prog) == 3
        assert prog[0][1] == "easy"
        assert prog[2][1] == "hard"


class TestTopicMastery:
    def test_mastered(self):
        tracker = ProgressTracker([_make_session([8.0, 9.0], topics=["algo", "algo"])])
        mastery = tracker.topic_mastery()
        assert mastery["algo"] == "mastered"

    def test_improving(self):
        tracker = ProgressTracker([_make_session([5.5, 6.0], topics=["db", "db"])])
        mastery = tracker.topic_mastery()
        assert mastery["db"] == "improving"

    def test_struggling(self):
        tracker = ProgressTracker([_make_session([3.0, 4.0], topics=["os", "os"])])
        mastery = tracker.topic_mastery()
        assert mastery["os"] == "struggling"

    def test_empty(self):
        assert ProgressTracker().topic_mastery() == {}


class TestQuestionsByType:
    def test_counts(self):
        tracker = ProgressTracker([_make_session(
            [5.0, 6.0, 7.0],
            qtypes=[QuestionType.TECHNICAL, QuestionType.BEHAVIORAL, QuestionType.TECHNICAL],
        )])
        counts = tracker.questions_by_type_count()
        assert counts["technical"] == 2
        assert counts["behavioral"] == 1


class TestStreak:
    def test_all_passing(self):
        tracker = ProgressTracker([
            _make_session([7.0], created_at="2026-01-01"),
            _make_session([8.0], created_at="2026-01-02"),
            _make_session([6.0], created_at="2026-01-03"),
        ])
        assert tracker.streak() == 3

    def test_broken_streak(self):
        tracker = ProgressTracker([
            _make_session([7.0], created_at="2026-01-01"),
            _make_session([3.0], created_at="2026-01-02"),
            _make_session([8.0], created_at="2026-01-03"),
        ])
        assert tracker.streak() == 1

    def test_no_streak(self):
        tracker = ProgressTracker([_make_session([3.0])])
        assert tracker.streak() == 0

    def test_empty(self):
        assert ProgressTracker().streak() == 0


class TestToDict:
    def test_keys(self):
        tracker = ProgressTracker([_make_session([7.0])])
        d = tracker.to_dict()
        assert "session_count" in d
        assert "score_timeline" in d
        assert "improvement_rate" in d
        assert "moving_average" in d
        assert "topic_mastery" in d
        assert "current_streak" in d
