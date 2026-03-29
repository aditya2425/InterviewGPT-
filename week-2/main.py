"""InterviewGPT Week 2 — Interview Sessions & Adaptive Flow.

Usage:
    python main.py start                       # Start a new interview session
    python main.py resume <session_id>         # Resume an existing session
    python main.py list-sessions               # List all sessions
    python main.py summary <session_id>        # Show session summary
    python main.py list-questions              # List all available questions
    python main.py topics                      # List available topics
"""

import argparse
import sys

from src.models.enums import Difficulty, Role


def cmd_start(args):
    """Start a new interview session."""
    from src.session.manager import SessionManager

    mgr = SessionManager()
    session = mgr.create_session(
        role=Role(args.role),
        difficulty=Difficulty(args.difficulty),
        num_questions=args.questions,
    )
    print(f"Session created: {session.session_id[:8]}...")
    print(f"Role: {session.role.value} | Difficulty: {session.difficulty.value}")
    print(f"Questions: {session.target_questions}")

    for turn in session.turns:
        print(f"\n--- Question {turn.turn_number} [{turn.question.question_type.value}] ---")
        print(f"Q: {turn.question.text}\n")
        answer_text = input("Your answer (or 'skip'): ").strip()
        if answer_text.lower() == "skip":
            continue
        evaluation, follow_up = mgr.submit_answer(session.session_id, answer_text)
        if evaluation:
            print(f"Score: {evaluation.overall_score:.1f}/10 ({evaluation.rating.value})")
        if follow_up:
            print(f"\nFollow-up: {follow_up}")
            fu_text = input("Your answer: ").strip()
            if fu_text:
                mgr.submit_follow_up(session.session_id, turn.turn_number, fu_text)

    summary = mgr.session_summary(session.session_id)
    print(f"\n=== Session Complete ===")
    print(f"Average score: {summary['average_score']}/10")
    print(f"Answered: {summary['questions_answered']}/{summary['questions_total']}")


def cmd_list_sessions(args):
    """List all sessions."""
    from src.session.manager import SessionManager
    mgr = SessionManager()
    sessions = mgr.list_sessions()
    if not sessions:
        print("No active sessions.")
        return
    for s in sessions:
        print(f"  {s.session_id[:8]}  {s.status.value:12s}  {s.role.value}")


def cmd_list_questions(args):
    """List available questions."""
    from src.questions.generator import QuestionGenerator, GenerationConfig
    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))
    config = GenerationConfig(role=Role(args.role), count=100)
    questions = gen.select(config)
    for i, q in enumerate(questions, 1):
        print(f"  {i:2d}. [{q.difficulty.value:6s}] [{q.question_type.value:14s}] {q.text[:80]}")


def cmd_topics(args):
    """List available topics."""
    from src.questions.generator import QuestionGenerator
    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))
    for t in gen.available_topics():
        print(f"  - {t}")


def main():
    parser = argparse.ArgumentParser(description="InterviewGPT — Mock Interview Sessions")
    subparsers = parser.add_subparsers(dest="command")

    p_start = subparsers.add_parser("start", help="Start interview")
    p_start.add_argument("--role", default="software_engineer")
    p_start.add_argument("--difficulty", default="medium")
    p_start.add_argument("--questions", type=int, default=5)

    subparsers.add_parser("list-sessions", help="List sessions")

    p_list = subparsers.add_parser("list-questions", help="List questions")
    p_list.add_argument("--role", default="software_engineer")

    p_topics = subparsers.add_parser("topics", help="List topics")
    p_topics.add_argument("--role", default="software_engineer")

    args = parser.parse_args()
    commands = {
        "start": cmd_start,
        "list-sessions": cmd_list_sessions,
        "list-questions": cmd_list_questions,
        "topics": cmd_topics,
    }
    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
