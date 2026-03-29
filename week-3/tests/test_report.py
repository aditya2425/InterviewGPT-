"""Tests for report generation."""

import pytest
from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.session.models import InterviewSession, InterviewTurn
from src.analytics.report import ReportGenerator


def _make_session(scores, topics=None, difficulty=Difficulty.MEDIUM):
    session = InterviewSession(difficulty=difficulty, target_questions=len(scores))
    for i, score in enumerate(scores):
        topic = topics[i] if topics else "general"
        turn = InterviewTurn(
            turn_number=i + 1,
            question=Question(text=f"Question {i+1}?", topic=topic,
                            question_type=QuestionType.TECHNICAL, difficulty=difficulty),
            answer=Answer(text=f"Answer to question {i+1}."),
            evaluation=AnswerEvaluation(
                overall_score=score,
                rating=AnswerRating.from_score(score),
                strengths=["Good depth"] if score >= 7 else [],
                improvements=["Need more detail"] if score < 5 else [],
            ),
        )
        session.turns.append(turn)
    return session


class TestSummaryReport:
    def test_contains_overview(self):
        gen = ReportGenerator([_make_session([7.0, 8.0, 6.0])])
        report = gen.generate_summary_report()
        assert "Performance Report" in report
        assert "Sessions completed:" in report
        assert "Average score:" in report
        assert "Passing rate:" in report

    def test_contains_difficulty_breakdown(self):
        gen = ReportGenerator([_make_session([7.0], difficulty=Difficulty.EASY)])
        report = gen.generate_summary_report()
        assert "SCORES BY DIFFICULTY" in report

    def test_contains_topic_mastery(self):
        gen = ReportGenerator([_make_session([8.0, 4.0], topics=["algo", "db"])])
        report = gen.generate_summary_report()
        assert "TOPIC MASTERY" in report

    def test_empty_sessions(self):
        gen = ReportGenerator([])
        report = gen.generate_summary_report()
        assert "Performance Report" in report
        assert "Sessions completed:    0" in report

    def test_multiple_sessions(self):
        gen = ReportGenerator([
            _make_session([8.0, 7.0]),
            _make_session([5.0, 6.0]),
        ])
        report = gen.generate_summary_report()
        assert "Sessions completed:    2" in report


class TestSessionReport:
    def test_contains_session_info(self):
        session = _make_session([7.0, 5.0])
        gen = ReportGenerator([session])
        report = gen.generate_session_report(session)
        assert "Session:" in report
        assert "Role:" in report
        assert "Average Score:" in report

    def test_contains_questions(self):
        session = _make_session([7.0])
        gen = ReportGenerator([session])
        report = gen.generate_session_report(session)
        assert "Q1:" in report
        assert "Score:" in report

    def test_contains_strengths(self):
        session = _make_session([8.0])
        gen = ReportGenerator([session])
        report = gen.generate_session_report(session)
        assert "Strengths:" in report

    def test_contains_improvements(self):
        session = _make_session([3.0])
        gen = ReportGenerator([session])
        report = gen.generate_session_report(session)
        assert "Improve:" in report

    def test_with_follow_up(self):
        session = _make_session([7.0])
        session.turns[0].follow_up_question = "Can you elaborate?"
        session.turns[0].follow_up_evaluation = AnswerEvaluation(overall_score=6.0)
        gen = ReportGenerator([session])
        report = gen.generate_session_report(session)
        assert "Follow-up:" in report
        assert "Follow-up Score:" in report


class TestExportJson:
    def test_structure(self):
        gen = ReportGenerator([_make_session([7.0])])
        data = gen.export_json()
        assert "stats" in data
        assert "progress" in data
        assert "sessions" in data

    def test_stats_keys(self):
        gen = ReportGenerator([_make_session([7.0])])
        data = gen.export_json()
        assert "total_sessions" in data["stats"]
        assert "overall_average" in data["stats"]

    def test_progress_keys(self):
        gen = ReportGenerator([_make_session([7.0])])
        data = gen.export_json()
        assert "score_timeline" in data["progress"]
        assert "improvement_rate" in data["progress"]

    def test_empty(self):
        data = ReportGenerator([]).export_json()
        assert data["stats"]["total_sessions"] == 0
        assert len(data["sessions"]) == 0


class TestBar:
    def test_full(self):
        gen = ReportGenerator()
        assert gen._bar(10, 10) == "[##########]"

    def test_half(self):
        gen = ReportGenerator()
        assert gen._bar(5, 10) == "[#####.....]"

    def test_empty(self):
        gen = ReportGenerator()
        assert gen._bar(0, 10) == "[..........]"

    def test_zero_max(self):
        gen = ReportGenerator()
        assert gen._bar(5, 0) == "[..........]"
