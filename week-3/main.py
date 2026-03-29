"""InterviewGPT Week 3 — Analytics & Progress Tracking.

Usage:
    python main.py start                       # Start a new interview session
    python main.py report                      # Show performance report
    python main.py stats                       # Show statistics
    python main.py list-questions              # List all available questions
    python main.py topics                      # List available topics
"""

import argparse
import json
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
    print(f"Session: {session.session_id[:8]}...")
    print(f"Role: {session.role.value} | Difficulty: {session.difficulty.value}")

    for turn in session.turns:
        print(f"\n--- Q{turn.turn_number} [{turn.question.question_type.value}] ---")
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


def cmd_report(args):
    """Show performance report."""
    from src.analytics.report import ReportGenerator
    gen = ReportGenerator([])
    if args.input:
        with open(args.input) as f:
            data = json.load(f)
        from src.session.models import InterviewSession
        sessions = [InterviewSession.from_dict(s) for s in data.get("sessions", [])]
        gen = ReportGenerator(sessions)
    print(gen.generate_summary_report())

    if args.output:
        with open(args.output, "w") as f:
            json.dump(gen.export_json(), f, indent=2)
        print(f"Report exported to {args.output}")


def cmd_stats(args):
    """Show performance statistics."""
    from src.analytics.stats import PerformanceStats
    stats = PerformanceStats([])
    d = stats.to_dict()
    for key, value in d.items():
        print(f"  {key}: {value}")


def cmd_list_questions(args):
    """List available questions."""
    from src.questions.generator import QuestionGenerator, GenerationConfig
    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))
    config = GenerationConfig(role=Role(args.role), count=100)
    for i, q in enumerate(gen.select(config), 1):
        print(f"  {i:2d}. [{q.difficulty.value:6s}] [{q.question_type.value:14s}] {q.text[:80]}")


def cmd_topics(args):
    """List available topics."""
    from src.questions.generator import QuestionGenerator
    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))
    for t in gen.available_topics():
        print(f"  - {t}")


def main():
    parser = argparse.ArgumentParser(description="InterviewGPT — Analytics & Progress")
    subparsers = parser.add_subparsers(dest="command")

    p_start = subparsers.add_parser("start", help="Start interview")
    p_start.add_argument("--role", default="software_engineer")
    p_start.add_argument("--difficulty", default="medium")
    p_start.add_argument("--questions", type=int, default=5)

    p_report = subparsers.add_parser("report", help="Performance report")
    p_report.add_argument("--input", help="Load sessions from JSON")
    p_report.add_argument("--output", help="Export report JSON")

    subparsers.add_parser("stats", help="Show statistics")

    p_list = subparsers.add_parser("list-questions", help="List questions")
    p_list.add_argument("--role", default="software_engineer")

    p_topics = subparsers.add_parser("topics", help="List topics")
    p_topics.add_argument("--role", default="software_engineer")

    args = parser.parse_args()
    commands = {
        "start": cmd_start,
        "report": cmd_report,
        "stats": cmd_stats,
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
