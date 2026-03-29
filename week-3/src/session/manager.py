"""Interview session management."""

from __future__ import annotations

import json
import os

from src.config.settings import SESSIONS_DIR
from src.models.enums import Difficulty, Role, SessionStatus
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.questions.generator import QuestionGenerator, GenerationConfig
from src.evaluation.evaluator import AnswerEvaluator
from src.session.models import InterviewSession, InterviewTurn


class SessionManager:
    """Manage interview sessions end-to-end."""

    def __init__(
        self,
        generator: QuestionGenerator | None = None,
        evaluator: AnswerEvaluator | None = None,
        sessions_dir: str = "",
    ):
        self.generator = generator or QuestionGenerator()
        self.evaluator = evaluator or AnswerEvaluator()
        self.sessions_dir = sessions_dir or SESSIONS_DIR
        self._sessions: dict[str, InterviewSession] = {}

    def create_session(
        self,
        role: Role = Role.SOFTWARE_ENGINEER,
        difficulty: Difficulty = Difficulty.MEDIUM,
        num_questions: int = 5,
        seed: int | None = None,
    ) -> InterviewSession:
        """Create a new interview session with selected questions."""
        # Ensure bank is loaded
        if self.generator.question_count() == 0:
            self.generator.load_defaults(role)

        session = InterviewSession(
            role=role,
            difficulty=difficulty,
            target_questions=num_questions,
        )

        # Select questions
        config = GenerationConfig(
            role=role,
            difficulty=difficulty,
            count=num_questions,
            seed=seed,
        )
        questions = self.generator.select(config)

        # If not enough questions with exact difficulty, relax constraint
        if len(questions) < num_questions:
            config_relaxed = GenerationConfig(
                role=role,
                count=num_questions,
                seed=seed,
            )
            questions = self.generator.select(config_relaxed)

        # Add questions as turns
        for q in questions[:num_questions]:
            session.add_turn(q)

        self._sessions[session.session_id] = session
        return session

    def submit_answer(
        self,
        session_id: str,
        answer_text: str,
        duration_seconds: float = 0.0,
    ) -> tuple[AnswerEvaluation | None, str]:
        """Submit an answer for the current turn.

        Returns (evaluation, follow_up_question).
        """
        session = self.get_session(session_id)
        if session is None:
            return None, ""

        turn = session.get_current_turn()
        if turn is None:
            return None, ""

        # Create and store answer
        answer = Answer(
            question_id=turn.question.question_id,
            text=answer_text,
            duration_seconds=duration_seconds,
        )
        turn.answer = answer

        # Evaluate
        evaluation = self.evaluator.evaluate(turn.question, answer)
        turn.evaluation = evaluation

        # Generate follow-up if score is moderate
        follow_up = ""
        if 3.0 <= evaluation.overall_score <= 8.0:
            follow_up = self.generator.get_follow_up(turn.question, answer_text)
            turn.follow_up_question = follow_up

        # Check if session complete
        if session.answered_count >= session.target_questions:
            session.complete()

        return evaluation, follow_up

    def submit_follow_up(
        self,
        session_id: str,
        turn_number: int,
        answer_text: str,
        duration_seconds: float = 0.0,
    ) -> AnswerEvaluation | None:
        """Submit a follow-up answer."""
        session = self.get_session(session_id)
        if session is None:
            return None

        if turn_number < 1 or turn_number > len(session.turns):
            return None

        turn = session.turns[turn_number - 1]
        if not turn.follow_up_question:
            return None

        answer = Answer(
            question_id=turn.question.question_id,
            text=answer_text,
            duration_seconds=duration_seconds,
            is_follow_up=True,
            parent_answer_id=turn.answer.answer_id if turn.answer else "",
        )
        turn.follow_up_answer = answer

        # Evaluate follow-up
        follow_up_q = Question(
            text=turn.follow_up_question,
            question_type=turn.question.question_type,
            difficulty=turn.question.difficulty,
            role=turn.question.role,
            topic=turn.question.topic,
        )
        evaluation = self.evaluator.evaluate(follow_up_q, answer)
        turn.follow_up_evaluation = evaluation
        return evaluation

    def get_session(self, session_id: str) -> InterviewSession | None:
        return self._sessions.get(session_id)

    def list_sessions(self) -> list[InterviewSession]:
        return list(self._sessions.values())

    def complete_session(self, session_id: str) -> bool:
        session = self.get_session(session_id)
        if session:
            session.complete()
            return True
        return False

    def abandon_session(self, session_id: str) -> bool:
        session = self.get_session(session_id)
        if session:
            session.abandon()
            return True
        return False

    def save_session(self, session_id: str) -> str:
        """Save session to disk. Returns file path."""
        session = self.get_session(session_id)
        if session is None:
            raise ValueError(f"Session not found: {session_id}")

        os.makedirs(self.sessions_dir, exist_ok=True)
        path = os.path.join(self.sessions_dir, f"{session_id}.json")
        with open(path, "w") as f:
            json.dump(session.to_dict(), f, indent=2)
        return path

    def load_session(self, session_id: str) -> InterviewSession:
        """Load session from disk."""
        path = os.path.join(self.sessions_dir, f"{session_id}.json")
        with open(path) as f:
            data = json.load(f)
        session = InterviewSession.from_dict(data)
        self._sessions[session.session_id] = session
        return session

    def session_summary(self, session_id: str) -> dict:
        """Get a summary of the session."""
        session = self.get_session(session_id)
        if session is None:
            return {}
        return {
            "session_id": session.session_id,
            "role": session.role.value,
            "difficulty": session.difficulty.value,
            "status": session.status.value,
            "questions_total": session.target_questions,
            "questions_answered": session.answered_count,
            "average_score": round(session.average_score, 2),
            "total_duration_seconds": round(session.total_duration, 1),
        }
