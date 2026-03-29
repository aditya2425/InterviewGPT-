"""Tests for interview session models."""

import pytest
from src.models.enums import Difficulty, Role, SessionStatus, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.session.models import InterviewTurn, InterviewSession


class TestInterviewTurn:
    def test_defaults(self):
        turn = InterviewTurn()
        assert turn.turn_number == 0
        assert turn.answer is None
        assert turn.evaluation is None
        assert turn.follow_up_question == ""

    def test_is_answered_false(self):
        turn = InterviewTurn()
        assert turn.is_answered is False

    def test_is_answered_true(self):
        turn = InterviewTurn(answer=Answer(text="My answer"))
        assert turn.is_answered is True

    def test_is_answered_empty_text(self):
        turn = InterviewTurn(answer=Answer(text="  "))
        assert turn.is_answered is False

    def test_is_evaluated(self):
        turn = InterviewTurn()
        assert turn.is_evaluated is False
        turn.evaluation = AnswerEvaluation(overall_score=7.0)
        assert turn.is_evaluated is True

    def test_score(self):
        turn = InterviewTurn()
        assert turn.score == 0.0
        turn.evaluation = AnswerEvaluation(overall_score=8.5)
        assert turn.score == 8.5

    def test_to_dict_minimal(self):
        turn = InterviewTurn(turn_number=1)
        d = turn.to_dict()
        assert d["turn_number"] == 1
        assert "answer" not in d
        assert "evaluation" not in d

    def test_to_dict_full(self):
        turn = InterviewTurn(
            turn_number=1,
            question=Question(text="Q1"),
            answer=Answer(text="A1"),
            evaluation=AnswerEvaluation(overall_score=7.0),
            follow_up_question="Follow up?",
            follow_up_answer=Answer(text="FU answer"),
            follow_up_evaluation=AnswerEvaluation(overall_score=6.0),
        )
        d = turn.to_dict()
        assert "answer" in d
        assert "evaluation" in d
        assert d["follow_up_question"] == "Follow up?"
        assert "follow_up_answer" in d

    def test_from_dict(self):
        data = {
            "turn_number": 2,
            "question": {"text": "Q1", "question_type": "technical", "difficulty": "medium", "role": "software_engineer"},
            "answer": {"text": "My answer"},
        }
        turn = InterviewTurn.from_dict(data)
        assert turn.turn_number == 2
        assert turn.answer is not None
        assert turn.answer.text == "My answer"

    def test_roundtrip(self):
        turn = InterviewTurn(
            turn_number=1,
            question=Question(text="Test?"),
            answer=Answer(text="Answer"),
            evaluation=AnswerEvaluation(overall_score=6.0, rating=AnswerRating.SATISFACTORY),
        )
        restored = InterviewTurn.from_dict(turn.to_dict())
        assert restored.turn_number == 1
        assert restored.answer.text == "Answer"
        assert restored.evaluation.overall_score == 6.0


class TestInterviewSession:
    def test_defaults(self):
        session = InterviewSession()
        assert session.status == SessionStatus.NOT_STARTED
        assert session.turns == []
        assert session.target_questions == 5

    def test_add_turn(self):
        session = InterviewSession()
        q = Question(text="Q1")
        turn = session.add_turn(q)
        assert turn.turn_number == 1
        assert len(session.turns) == 1
        assert session.status == SessionStatus.IN_PROGRESS

    def test_current_turn_number(self):
        session = InterviewSession()
        assert session.current_turn_number == 0
        session.add_turn(Question(text="Q1"))
        assert session.current_turn_number == 1

    def test_answered_count(self):
        session = InterviewSession()
        session.add_turn(Question(text="Q1"))
        session.add_turn(Question(text="Q2"))
        assert session.answered_count == 0
        session.turns[0].answer = Answer(text="A1")
        assert session.answered_count == 1

    def test_get_current_turn(self):
        session = InterviewSession()
        session.add_turn(Question(text="Q1"))
        turn = session.get_current_turn()
        assert turn is not None
        assert turn.question.text == "Q1"

    def test_get_current_turn_answered(self):
        session = InterviewSession()
        session.add_turn(Question(text="Q1"))
        session.add_turn(Question(text="Q2"))
        session.turns[0].answer = Answer(text="A1")
        turn = session.get_current_turn()
        assert turn.question.text == "Q2"

    def test_get_current_turn_all_answered(self):
        session = InterviewSession()
        session.add_turn(Question(text="Q1"))
        session.turns[0].answer = Answer(text="A1")
        assert session.get_current_turn() is None

    def test_is_complete(self):
        session = InterviewSession(target_questions=1)
        session.add_turn(Question(text="Q1"))
        assert session.is_complete is False
        session.turns[0].answer = Answer(text="A1")
        assert session.is_complete is True

    def test_average_score(self):
        session = InterviewSession()
        session.add_turn(Question(text="Q1"))
        session.add_turn(Question(text="Q2"))
        session.turns[0].evaluation = AnswerEvaluation(overall_score=8.0)
        session.turns[1].evaluation = AnswerEvaluation(overall_score=6.0)
        assert session.average_score == pytest.approx(7.0)

    def test_average_score_empty(self):
        assert InterviewSession().average_score == 0.0

    def test_total_duration(self):
        session = InterviewSession()
        session.add_turn(Question())
        session.turns[0].answer = Answer(duration_seconds=30.0)
        session.turns[0].follow_up_answer = Answer(duration_seconds=15.0)
        assert session.total_duration == 45.0

    def test_complete(self):
        session = InterviewSession()
        session.complete()
        assert session.status == SessionStatus.COMPLETED
        assert session.completed_at != ""

    def test_abandon(self):
        session = InterviewSession()
        session.abandon()
        assert session.status == SessionStatus.ABANDONED

    def test_to_dict(self):
        session = InterviewSession(target_questions=3)
        session.add_turn(Question(text="Q1"))
        d = session.to_dict()
        assert d["target_questions"] == 3
        assert len(d["turns"]) == 1
        assert d["status"] == "in_progress"

    def test_from_dict(self):
        data = {
            "role": "ml_engineer",
            "difficulty": "hard",
            "status": "completed",
            "target_questions": 3,
            "turns": [],
        }
        session = InterviewSession.from_dict(data)
        assert session.role == Role.ML_ENGINEER
        assert session.difficulty == Difficulty.HARD
        assert session.status == SessionStatus.COMPLETED

    def test_roundtrip(self):
        session = InterviewSession(target_questions=2)
        session.add_turn(Question(text="Q1"))
        session.turns[0].answer = Answer(text="A1")
        session.turns[0].evaluation = AnswerEvaluation(overall_score=7.0, rating=AnswerRating.GOOD)
        restored = InterviewSession.from_dict(session.to_dict())
        assert restored.target_questions == 2
        assert len(restored.turns) == 1
        assert restored.turns[0].answer.text == "A1"
