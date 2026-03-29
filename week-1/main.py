"""InterviewGPT Week 1 — Question Bank & Answer Evaluation.

Usage:
    python main.py list-questions              # List all available questions
    python main.py practice                    # Start a practice session
    python main.py evaluate                    # Evaluate a sample answer
    python main.py topics                      # List available topics
"""

import argparse
import sys

from src.models.enums import Difficulty, QuestionType, Role


def cmd_list_questions(args):
    """List available interview questions."""
    from src.questions.generator import QuestionGenerator, GenerationConfig

    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))

    config = GenerationConfig(
        role=Role(args.role),
        count=100,  # show all
        difficulty=Difficulty(args.difficulty) if args.difficulty else None,
    )
    questions = gen.select(config)

    print(f"Questions for {args.role} ({len(questions)} total):")
    for i, q in enumerate(questions, 1):
        print(f"  {i:2d}. [{q.difficulty.value:6s}] [{q.question_type.value:14s}] {q.text[:80]}")


def cmd_topics(args):
    """List available topics."""
    from src.questions.generator import QuestionGenerator

    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))
    topics = gen.available_topics()
    print(f"Topics for {args.role} ({len(topics)}):")
    for t in topics:
        print(f"  - {t}")


def cmd_practice(args):
    """Start a practice session (single question)."""
    from src.questions.generator import QuestionGenerator, GenerationConfig
    from src.models.answers import Answer
    from src.evaluation.evaluator import AnswerEvaluator
    from src.evaluation.feedback import FeedbackFormatter

    gen = QuestionGenerator()
    gen.load_defaults(Role(args.role))

    config = GenerationConfig(role=Role(args.role), count=1)
    questions = gen.select(config)
    if not questions:
        print("No questions available.")
        sys.exit(1)

    q = questions[0]
    print(f"\n[{q.question_type.value} | {q.difficulty.value}]")
    print(f"Q: {q.text}\n")

    answer_text = input("Your answer: ").strip()
    if not answer_text:
        print("No answer provided.")
        return

    answer = Answer(question_id=q.question_id, text=answer_text)
    evaluator = AnswerEvaluator()
    evaluation = evaluator.evaluate(q, answer)
    formatter = FeedbackFormatter()
    print(f"\n{formatter.format_evaluation(evaluation)}")


def main():
    parser = argparse.ArgumentParser(description="InterviewGPT — Mock Interview System")
    subparsers = parser.add_subparsers(dest="command")

    p_list = subparsers.add_parser("list-questions", help="List questions")
    p_list.add_argument("--role", default="software_engineer")
    p_list.add_argument("--difficulty", default=None)

    p_topics = subparsers.add_parser("topics", help="List topics")
    p_topics.add_argument("--role", default="software_engineer")

    p_practice = subparsers.add_parser("practice", help="Practice interview")
    p_practice.add_argument("--role", default="software_engineer")

    args = parser.parse_args()
    commands = {
        "list-questions": cmd_list_questions,
        "topics": cmd_topics,
        "practice": cmd_practice,
    }
    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
