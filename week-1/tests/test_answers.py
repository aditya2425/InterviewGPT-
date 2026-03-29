"""Tests for answer and evaluation models."""

import pytest
from src.models.enums import AnswerRating
from src.models.answers import Answer, EvaluationCriterion, AnswerEvaluation


class TestAnswer:
    def test_defaults(self):
        a = Answer()
        assert a.text == ""
        assert a.question_id == ""
        assert a.duration_seconds == 0.0
        assert a.is_follow_up is False
        assert a.parent_answer_id == ""

    def test_with_values(self):
        a = Answer(question_id="q1", text="My answer is...", duration_seconds=120.0)
        assert a.question_id == "q1"
        assert a.duration_seconds == 120.0

    def test_word_count(self):
        a = Answer(text="This is a test answer with seven words")
        assert a.word_count() == 8

    def test_word_count_empty(self):
        a = Answer(text="")
        assert a.word_count() == 0

    def test_unique_ids(self):
        a1 = Answer()
        a2 = Answer()
        assert a1.answer_id != a2.answer_id

    def test_to_dict(self):
        a = Answer(question_id="q1", text="My answer", is_follow_up=True)
        d = a.to_dict()
        assert d["question_id"] == "q1"
        assert d["text"] == "My answer"
        assert d["is_follow_up"] is True

    def test_from_dict(self):
        data = {"question_id": "q1", "text": "answer text", "duration_seconds": 60.0}
        a = Answer.from_dict(data)
        assert a.question_id == "q1"
        assert a.text == "answer text"
        assert a.duration_seconds == 60.0

    def test_roundtrip(self):
        a = Answer(question_id="q1", text="test", duration_seconds=30.0,
                   is_follow_up=True, parent_answer_id="a0")
        restored = Answer.from_dict(a.to_dict())
        assert restored.question_id == a.question_id
        assert restored.text == a.text
        assert restored.is_follow_up is True


class TestEvaluationCriterion:
    def test_defaults(self):
        c = EvaluationCriterion()
        assert c.name == ""
        assert c.score == 0.0
        assert c.max_score == 10.0
        assert c.weight == 1.0

    def test_weighted_score(self):
        c = EvaluationCriterion(score=8.0, weight=1.5)
        assert c.weighted_score() == 12.0

    def test_weighted_score_zero_weight(self):
        c = EvaluationCriterion(score=8.0, weight=0.0)
        assert c.weighted_score() == 0.0

    def test_to_dict(self):
        c = EvaluationCriterion(name="clarity", score=7.5, weight=1.0)
        d = c.to_dict()
        assert d["name"] == "clarity"
        assert d["score"] == 7.5

    def test_from_dict(self):
        c = EvaluationCriterion.from_dict({"name": "depth", "score": 6.0, "weight": 2.0})
        assert c.name == "depth"
        assert c.weight == 2.0


class TestAnswerEvaluation:
    def test_defaults(self):
        e = AnswerEvaluation()
        assert e.overall_score == 0.0
        assert e.rating == AnswerRating.POOR
        assert e.criteria == []
        assert e.strengths == []
        assert e.improvements == []

    def test_passing(self):
        e = AnswerEvaluation(overall_score=7.0)
        assert e.passing() is True
        assert e.passing(threshold=8.0) is False

    def test_not_passing(self):
        e = AnswerEvaluation(overall_score=4.0)
        assert e.passing() is False

    def test_criteria_avg(self):
        criteria = [
            EvaluationCriterion(score=8.0, weight=1.0),
            EvaluationCriterion(score=6.0, weight=1.0),
        ]
        e = AnswerEvaluation(criteria=criteria)
        assert e.criteria_avg() == pytest.approx(7.0)

    def test_criteria_avg_weighted(self):
        criteria = [
            EvaluationCriterion(score=8.0, weight=2.0),  # 16.0
            EvaluationCriterion(score=4.0, weight=1.0),  # 4.0
        ]
        e = AnswerEvaluation(criteria=criteria)
        # (16 + 4) / 3 = 6.67
        assert e.criteria_avg() == pytest.approx(20.0 / 3.0)

    def test_criteria_avg_empty(self):
        e = AnswerEvaluation()
        assert e.criteria_avg() == 0.0

    def test_to_dict(self):
        e = AnswerEvaluation(
            overall_score=7.5,
            rating=AnswerRating.GOOD,
            strengths=["Clear"],
            improvements=["More depth"],
        )
        d = e.to_dict()
        assert d["overall_score"] == 7.5
        assert d["rating"] == "good"
        assert d["strengths"] == ["Clear"]

    def test_from_dict(self):
        data = {
            "overall_score": 8.0,
            "rating": "good",
            "criteria": [{"name": "clarity", "score": 8.0}],
            "strengths": ["Good examples"],
        }
        e = AnswerEvaluation.from_dict(data)
        assert e.overall_score == 8.0
        assert e.rating == AnswerRating.GOOD
        assert len(e.criteria) == 1

    def test_roundtrip(self):
        e = AnswerEvaluation(
            overall_score=6.5,
            rating=AnswerRating.SATISFACTORY,
            criteria=[EvaluationCriterion(name="test", score=6.5)],
            expected_points_covered=["Point A"],
            expected_points_missed=["Point B"],
        )
        restored = AnswerEvaluation.from_dict(e.to_dict())
        assert restored.overall_score == e.overall_score
        assert restored.rating == e.rating
        assert len(restored.criteria) == 1
