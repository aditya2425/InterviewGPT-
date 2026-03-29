"""Tests for feedback formatter."""

import pytest
from src.models.enums import AnswerRating
from src.models.answers import AnswerEvaluation, EvaluationCriterion
from src.evaluation.feedback import FeedbackFormatter


def _sample_evaluation(score=7.5, rating=AnswerRating.GOOD):
    return AnswerEvaluation(
        overall_score=score,
        rating=rating,
        criteria=[
            EvaluationCriterion(name="relevance", score=8.0, max_score=10.0, weight=1.5,
                              feedback="Excellent relevance."),
            EvaluationCriterion(name="clarity", score=6.0, max_score=10.0, weight=1.0,
                              feedback="Good clarity, could be stronger."),
            EvaluationCriterion(name="depth", score=4.0, max_score=10.0, weight=1.0,
                              feedback="Adequate depth, needs more depth."),
        ],
        strengths=["Strong relevance (8.0/10)"],
        improvements=["Improve depth (scored 4.0/10)"],
        expected_points_covered=["Point A covered"],
        expected_points_missed=["Point B missed"],
        sample_answer="A good answer would include...",
    )


class TestFormatEvaluation:
    def test_contains_score(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "7.5/10" in output
        assert "good" in output

    def test_contains_criteria(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "relevance" in output
        assert "clarity" in output
        assert "depth" in output

    def test_contains_strengths(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "Strong relevance" in output

    def test_contains_improvements(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "Improve depth" in output

    def test_contains_expected_points(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "[x] Point A covered" in output
        assert "[ ] Point B missed" in output

    def test_contains_sample_answer(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(_sample_evaluation())
        assert "A good answer would include" in output

    def test_empty_evaluation(self):
        fmt = FeedbackFormatter()
        output = fmt.format_evaluation(AnswerEvaluation())
        assert "0.0/10" in output

    def test_no_sample_answer(self):
        fmt = FeedbackFormatter()
        e = _sample_evaluation()
        e.sample_answer = ""
        output = fmt.format_evaluation(e)
        assert "Sample Answer" not in output


class TestFormatSummary:
    def test_summary_basic(self):
        fmt = FeedbackFormatter()
        evals = [
            _sample_evaluation(8.0, AnswerRating.GOOD),
            _sample_evaluation(6.0, AnswerRating.SATISFACTORY),
            _sample_evaluation(4.0, AnswerRating.NEEDS_IMPROVEMENT),
        ]
        output = fmt.format_summary(evals)
        assert "Interview Summary" in output
        assert "Questions answered: 3" in output
        assert "Average score: 6.0/10" in output
        assert "Highest: 8.0/10" in output
        assert "Lowest: 4.0/10" in output

    def test_summary_passing_count(self):
        fmt = FeedbackFormatter()
        evals = [
            _sample_evaluation(7.0, AnswerRating.GOOD),
            _sample_evaluation(3.0, AnswerRating.NEEDS_IMPROVEMENT),
        ]
        output = fmt.format_summary(evals)
        assert "Passing (>=6.0): 1/2" in output

    def test_summary_empty(self):
        fmt = FeedbackFormatter()
        output = fmt.format_summary([])
        assert "No evaluations" in output

    def test_summary_rating_distribution(self):
        fmt = FeedbackFormatter()
        evals = [
            _sample_evaluation(8.0, AnswerRating.GOOD),
            _sample_evaluation(8.5, AnswerRating.GOOD),
        ]
        output = fmt.format_summary(evals)
        assert "Rating Distribution" in output
        assert "good" in output

    def test_summary_common_strengths(self):
        fmt = FeedbackFormatter()
        evals = [_sample_evaluation(), _sample_evaluation()]
        output = fmt.format_summary(evals)
        assert "Common Strengths" in output


class TestScoreBar:
    def test_full(self):
        fmt = FeedbackFormatter()
        assert fmt._score_bar(10.0, 10.0) == "[##########]"

    def test_empty(self):
        fmt = FeedbackFormatter()
        assert fmt._score_bar(0.0, 10.0) == "[..........]"

    def test_half(self):
        fmt = FeedbackFormatter()
        assert fmt._score_bar(5.0, 10.0) == "[#####.....]"

    def test_zero_max(self):
        fmt = FeedbackFormatter()
        assert fmt._score_bar(5.0, 0.0) == "[..........]"
