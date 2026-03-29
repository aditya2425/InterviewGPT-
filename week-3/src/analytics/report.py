"""Report generation for interview analytics."""

from __future__ import annotations

from src.analytics.stats import PerformanceStats
from src.analytics.progress import ProgressTracker
from src.session.models import InterviewSession


class ReportGenerator:
    """Generate comprehensive interview reports."""

    def __init__(self, sessions: list[InterviewSession] | None = None):
        self.sessions = sessions or []

    def generate_summary_report(self) -> str:
        """Generate a text summary report."""
        stats = PerformanceStats(self.sessions)
        tracker = ProgressTracker(self.sessions)

        lines = [
            "=" * 50,
            "   INTERVIEWGPT — Performance Report",
            "=" * 50,
            "",
        ]

        # Overview
        lines.append("OVERVIEW")
        lines.append(f"  Sessions completed:    {stats.total_sessions()}")
        lines.append(f"  Questions answered:    {stats.total_questions_answered()}")
        lines.append(f"  Average score:         {stats.overall_average_score():.1f}/10")
        lines.append(f"  Passing rate:          {stats.passing_rate() * 100:.0f}%")
        lines.append(f"  Current streak:        {tracker.streak()} sessions")
        lines.append(f"  Improvement:           {tracker.improvement_rate():+.1f}%")
        lines.append("")

        # Scores by difficulty
        by_diff = stats.score_by_difficulty()
        if by_diff:
            lines.append("SCORES BY DIFFICULTY")
            for diff, score in sorted(by_diff.items()):
                bar = self._bar(score, 10)
                lines.append(f"  {diff:10s} {bar} {score:.1f}")
            lines.append("")

        # Scores by type
        by_type = stats.score_by_question_type()
        if by_type:
            lines.append("SCORES BY QUESTION TYPE")
            for qt, score in sorted(by_type.items()):
                bar = self._bar(score, 10)
                lines.append(f"  {qt:16s} {bar} {score:.1f}")
            lines.append("")

        # Topic mastery
        mastery = tracker.topic_mastery()
        if mastery:
            lines.append("TOPIC MASTERY")
            for topic, status in sorted(mastery.items()):
                icon = {"mastered": "[+++]", "improving": "[++ ]", "struggling": "[+  ]"}
                lines.append(f"  {icon.get(status, '[   ]')} {topic:20s} {status}")
            lines.append("")

        # Rating distribution
        ratings = stats.rating_distribution()
        if ratings:
            lines.append("RATING DISTRIBUTION")
            for rating, count in sorted(ratings.items()):
                lines.append(f"  {rating:25s} {count}")
            lines.append("")

        # Strongest and weakest
        strongest = stats.strongest_topics()
        weakest = stats.weakest_topics()
        if strongest:
            lines.append("STRONGEST TOPICS")
            for topic, score in strongest:
                lines.append(f"  + {topic} ({score:.1f})")
        if weakest:
            lines.append("AREAS FOR IMPROVEMENT")
            for topic, score in weakest:
                lines.append(f"  - {topic} ({score:.1f})")

        lines.append("")
        lines.append("=" * 50)
        return "\n".join(lines)

    def generate_session_report(self, session: InterviewSession) -> str:
        """Generate a report for a single session."""
        lines = [
            f"Session: {session.session_id[:8]}...",
            f"Role: {session.role.value} | Difficulty: {session.difficulty.value}",
            f"Status: {session.status.value}",
            f"Questions: {session.answered_count}/{session.target_questions}",
            f"Average Score: {session.average_score:.1f}/10",
            "",
        ]

        for turn in session.turns:
            lines.append(f"--- Q{turn.turn_number}: {turn.question.text[:60]}... ---")
            if turn.is_answered:
                lines.append(f"  Answer: {turn.answer.text[:100]}...")
            if turn.is_evaluated:
                lines.append(f"  Score: {turn.score:.1f}/10 ({turn.evaluation.rating.value})")
                if turn.evaluation.strengths:
                    lines.append(f"  Strengths: {', '.join(turn.evaluation.strengths[:2])}")
                if turn.evaluation.improvements:
                    lines.append(f"  Improve: {', '.join(turn.evaluation.improvements[:2])}")
            if turn.follow_up_question:
                lines.append(f"  Follow-up: {turn.follow_up_question}")
                if turn.follow_up_evaluation:
                    lines.append(f"  Follow-up Score: {turn.follow_up_evaluation.overall_score:.1f}/10")
            lines.append("")

        return "\n".join(lines)

    def export_json(self) -> dict:
        """Export report data as JSON-serializable dict."""
        stats = PerformanceStats(self.sessions)
        tracker = ProgressTracker(self.sessions)
        return {
            "stats": stats.to_dict(),
            "progress": tracker.to_dict(),
            "sessions": [s.to_dict() for s in self.sessions],
        }

    def _bar(self, value: float, max_val: float, width: int = 10) -> str:
        filled = int((value / max_val) * width) if max_val > 0 else 0
        return "[" + "#" * filled + "." * (width - filled) + "]"
