"""Tests for session manager."""

import os
import json
import tempfile
import pytest
from src.models.enums import Difficulty, Role, SessionStatus
from src.session.manager import SessionManager


class TestCreateSession:
    def test_creates_session(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=3, seed=42)
        assert session is not None
        assert session.status == SessionStatus.IN_PROGRESS
        assert len(session.turns) == 3

    def test_session_role(self):
        mgr = SessionManager()
        session = mgr.create_session(role=Role.ML_ENGINEER, num_questions=2, seed=42)
        assert session.role == Role.ML_ENGINEER

    def test_session_difficulty(self):
        mgr = SessionManager()
        session = mgr.create_session(difficulty=Difficulty.EASY, num_questions=2, seed=42)
        assert session.difficulty == Difficulty.EASY

    def test_session_stored(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        assert mgr.get_session(session.session_id) is session

    def test_deterministic_with_seed(self):
        mgr1 = SessionManager()
        s1 = mgr1.create_session(num_questions=3, seed=42)
        mgr2 = SessionManager()
        s2 = mgr2.create_session(num_questions=3, seed=42)
        q1_texts = [t.question.text for t in s1.turns]
        q2_texts = [t.question.text for t in s2.turns]
        assert q1_texts == q2_texts

    def test_questions_have_text(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=3, seed=42)
        for turn in session.turns:
            assert len(turn.question.text) > 10


class TestSubmitAnswer:
    def test_submit_answer(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        evaluation, follow_up = mgr.submit_answer(
            session.session_id,
            "A process has its own memory space while threads share memory. "
            "Threads are lighter weight. Use processes for CPU-bound, threads for I/O.",
        )
        assert evaluation is not None
        assert evaluation.overall_score > 0
        assert session.turns[0].is_answered

    def test_submit_generates_follow_up(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        evaluation, follow_up = mgr.submit_answer(
            session.session_id,
            "A decent answer that covers some points but not everything about the topic.",
        )
        # Follow-up generated for moderate scores (3-8)
        if evaluation and 3.0 <= evaluation.overall_score <= 8.0:
            assert follow_up != ""

    def test_submit_to_nonexistent_session(self):
        mgr = SessionManager()
        evaluation, follow_up = mgr.submit_answer("nonexistent", "answer")
        assert evaluation is None
        assert follow_up == ""

    def test_session_completes_after_all_answers(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=1, seed=42)
        mgr.submit_answer(session.session_id, "My answer to the question.")
        assert session.status == SessionStatus.COMPLETED

    def test_no_turn_available(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=1, seed=42)
        mgr.submit_answer(session.session_id, "First answer.")
        evaluation, _ = mgr.submit_answer(session.session_id, "Second answer.")
        assert evaluation is None  # No more turns


class TestSubmitFollowUp:
    def test_submit_follow_up(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        # Submit main answer first
        mgr.submit_answer(session.session_id, "Some answer about the topic.")
        # Set a follow-up question
        session.turns[0].follow_up_question = "Can you elaborate?"
        evaluation = mgr.submit_follow_up(
            session.session_id, 1, "More detailed elaboration here.",
        )
        assert evaluation is not None

    def test_follow_up_nonexistent_session(self):
        mgr = SessionManager()
        assert mgr.submit_follow_up("nonexistent", 1, "text") is None

    def test_follow_up_invalid_turn(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        assert mgr.submit_follow_up(session.session_id, 99, "text") is None

    def test_follow_up_no_question(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        mgr.submit_answer(session.session_id, "Answer.")
        # No follow-up question set
        session.turns[0].follow_up_question = ""
        assert mgr.submit_follow_up(session.session_id, 1, "text") is None


class TestSessionManagement:
    def test_list_sessions(self):
        mgr = SessionManager()
        assert mgr.list_sessions() == []
        mgr.create_session(num_questions=1, seed=42)
        assert len(mgr.list_sessions()) == 1

    def test_complete_session(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=1, seed=42)
        assert mgr.complete_session(session.session_id) is True
        assert session.status == SessionStatus.COMPLETED

    def test_abandon_session(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=1, seed=42)
        assert mgr.abandon_session(session.session_id) is True
        assert session.status == SessionStatus.ABANDONED

    def test_complete_nonexistent(self):
        mgr = SessionManager()
        assert mgr.complete_session("nope") is False

    def test_session_summary(self):
        mgr = SessionManager()
        session = mgr.create_session(num_questions=2, seed=42)
        mgr.submit_answer(session.session_id, "My detailed answer about the topic.")
        summary = mgr.session_summary(session.session_id)
        assert summary["questions_answered"] == 1
        assert summary["questions_total"] == 2
        assert "average_score" in summary

    def test_summary_nonexistent(self):
        mgr = SessionManager()
        assert mgr.session_summary("nope") == {}


class TestSaveLoad:
    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = SessionManager(sessions_dir=tmpdir)
            session = mgr.create_session(num_questions=2, seed=42)
            mgr.submit_answer(session.session_id, "Test answer for save/load.")
            path = mgr.save_session(session.session_id)
            assert os.path.exists(path)

            # Load in a new manager
            mgr2 = SessionManager(sessions_dir=tmpdir)
            loaded = mgr2.load_session(session.session_id)
            assert loaded.session_id == session.session_id
            assert len(loaded.turns) == 2
            assert loaded.turns[0].answer.text == "Test answer for save/load."

    def test_save_nonexistent(self):
        mgr = SessionManager()
        with pytest.raises(ValueError):
            mgr.save_session("nonexistent")
