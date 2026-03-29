"""Feedback formatting for evaluations."""

from __future__ import annotations

from src.models.answers import AnswerEvaluation


class FeedbackFormatter:
    """Format evaluation results into readable feedback."""

    def format_evaluation(self, evaluation: AnswerEvaluation) -> str:
        """Format a single evaluation into readable feedback."""
        lines = [
            f"Score: {evaluation.overall_score:.1f}/10 ({evaluation.rating.value})",
            "",
        ]

        # Criteria breakdown
        if evaluation.criteria:
            lines.append("Criteria Breakdown:")
            for c in evaluation.criteria:
                bar = self._score_bar(c.score, c.max_score)
                lines.append(f"  {c.name:20s} {bar} {c.score:.1f}/{c.max_score:.0f}")
            lines.append("")

        # Strengths
        if evaluation.strengths:
            lines.append("Strengths:")
            for s in evaluation.strengths:
                lines.append(f"  + {s}")
            lines.append("")

        # Improvements
        if evaluation.improvements:
            lines.append("Areas for Improvement:")
            for imp in evaluation.improvements:
                lines.append(f"  - {imp}")
            lines.append("")

        # Expected points
        if evaluation.expected_points_covered:
            lines.append(f"Points Covered ({len(evaluation.expected_points_covered)}):")
            for p in evaluation.expected_points_covered:
                lines.append(f"  [x] {p}")
        if evaluation.expected_points_missed:
            lines.append(f"Points Missed ({len(evaluation.expected_points_missed)}):")
            for p in evaluation.expected_points_missed:
                lines.append(f"  [ ] {p}")

        # Sample answer
        if evaluation.sample_answer:
            lines.append("")
            lines.append("Sample Answer:")
            lines.append(f"  {evaluation.sample_answer}")

        return "\n".join(lines)

    def format_summary(self, evaluations: list[AnswerEvaluation]) -> str:
        """Format a summary of multiple evaluations."""
        if not evaluations:
            return "No evaluations to summarize."

        scores = [e.overall_score for e in evaluations]
        avg = sum(scores) / len(scores)
        passing = sum(1 for e in evaluations if e.passing())

        lines = [
            "=== Interview Summary ===",
            "",
            f"Questions answered: {len(evaluations)}",
            f"Average score: {avg:.1f}/10",
            f"Passing (>=6.0): {passing}/{len(evaluations)}",
            f"Highest: {max(scores):.1f}/10",
            f"Lowest: {min(scores):.1f}/10",
            "",
        ]

        # Rating distribution
        from collections import Counter
        ratings = Counter(e.rating.value for e in evaluations)
        lines.append("Rating Distribution:")
        for rating, count in sorted(ratings.items()):
            lines.append(f"  {rating:25s} {count}")

        # Common strengths and improvements
        all_strengths: dict[str, int] = {}
        all_improvements: dict[str, int] = {}
        for e in evaluations:
            for s in e.strengths:
                all_strengths[s] = all_strengths.get(s, 0) + 1
            for imp in e.improvements:
                all_improvements[imp] = all_improvements.get(imp, 0) + 1

        if all_strengths:
            lines.append("")
            lines.append("Common Strengths:")
            for s, count in sorted(all_strengths.items(), key=lambda x: -x[1])[:3]:
                lines.append(f"  + {s} (x{count})")

        if all_improvements:
            lines.append("")
            lines.append("Top Areas for Improvement:")
            for imp, count in sorted(all_improvements.items(), key=lambda x: -x[1])[:3]:
                lines.append(f"  - {imp} (x{count})")

        return "\n".join(lines)

    def _score_bar(self, score: float, max_score: float, width: int = 10) -> str:
        """Create a visual score bar."""
        filled = int((score / max_score) * width) if max_score > 0 else 0
        return "[" + "#" * filled + "." * (width - filled) + "]"
