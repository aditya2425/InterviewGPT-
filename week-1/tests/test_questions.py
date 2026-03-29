"""Tests for question models."""

import pytest
from src.models.enums import Difficulty, QuestionType, Role
from src.models.questions import Question, QuestionBank


class TestQuestion:
    def test_defaults(self):
        q = Question()
        assert q.text == ""
        assert q.question_type == QuestionType.TECHNICAL
        assert q.difficulty == Difficulty.MEDIUM
        assert q.role == Role.SOFTWARE_ENGINEER
        assert q.topic == ""
        assert q.expected_points == []
        assert q.follow_up_prompts == []
        assert q.time_limit_seconds == 300

    def test_with_values(self):
        q = Question(
            text="Explain REST APIs",
            question_type=QuestionType.TECHNICAL,
            difficulty=Difficulty.EASY,
            topic="api_design",
            expected_points=["HTTP methods", "Resources"],
        )
        assert q.text == "Explain REST APIs"
        assert q.difficulty == Difficulty.EASY
        assert len(q.expected_points) == 2

    def test_unique_ids(self):
        q1 = Question()
        q2 = Question()
        assert q1.question_id != q2.question_id

    def test_to_dict(self):
        q = Question(text="Test?", topic="testing", difficulty=Difficulty.HARD)
        d = q.to_dict()
        assert d["text"] == "Test?"
        assert d["topic"] == "testing"
        assert d["difficulty"] == "hard"
        assert d["question_type"] == "technical"
        assert "question_id" in d

    def test_from_dict(self):
        data = {
            "text": "What is Python?",
            "question_type": "technical",
            "difficulty": "easy",
            "role": "software_engineer",
            "topic": "languages",
            "expected_points": ["Interpreted", "Dynamic typing"],
        }
        q = Question.from_dict(data)
        assert q.text == "What is Python?"
        assert q.difficulty == Difficulty.EASY
        assert len(q.expected_points) == 2

    def test_roundtrip(self):
        q = Question(
            text="Design a cache",
            question_type=QuestionType.SYSTEM_DESIGN,
            difficulty=Difficulty.HARD,
            role=Role.BACKEND_ENGINEER,
            topic="caching",
            expected_points=["Eviction policy", "TTL"],
            follow_up_prompts=["How to scale?"],
            time_limit_seconds=600,
        )
        restored = Question.from_dict(q.to_dict())
        assert restored.text == q.text
        assert restored.difficulty == q.difficulty
        assert restored.role == q.role
        assert restored.expected_points == q.expected_points

    def test_from_dict_defaults(self):
        q = Question.from_dict({})
        assert q.text == ""
        assert q.difficulty == Difficulty.MEDIUM
        assert q.question_type == QuestionType.TECHNICAL


class TestQuestionBank:
    def test_empty(self):
        bank = QuestionBank()
        assert bank.count() == 0
        assert bank.topics() == []

    def test_add_and_count(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1"))
        bank.add(Question(text="Q2"))
        assert bank.count() == 2

    def test_get_by_id(self):
        bank = QuestionBank()
        q = Question(text="Find me")
        bank.add(q)
        found = bank.get_by_id(q.question_id)
        assert found is not None
        assert found.text == "Find me"

    def test_get_by_id_not_found(self):
        bank = QuestionBank()
        assert bank.get_by_id("nonexistent") is None

    def test_filter_by_type(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", question_type=QuestionType.BEHAVIORAL))
        bank.add(Question(text="Q2", question_type=QuestionType.TECHNICAL))
        bank.add(Question(text="Q3", question_type=QuestionType.TECHNICAL))
        results = bank.filter(question_type=QuestionType.TECHNICAL)
        assert len(results) == 2

    def test_filter_by_difficulty(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", difficulty=Difficulty.EASY))
        bank.add(Question(text="Q2", difficulty=Difficulty.HARD))
        results = bank.filter(difficulty=Difficulty.EASY)
        assert len(results) == 1
        assert results[0].text == "Q1"

    def test_filter_by_role(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", role=Role.SOFTWARE_ENGINEER))
        bank.add(Question(text="Q2", role=Role.DATA_SCIENTIST))
        results = bank.filter(role=Role.DATA_SCIENTIST)
        assert len(results) == 1

    def test_filter_by_topic(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", topic="algorithms"))
        bank.add(Question(text="Q2", topic="databases"))
        results = bank.filter(topic="algorithms")
        assert len(results) == 1

    def test_filter_case_insensitive_topic(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", topic="Algorithms"))
        results = bank.filter(topic="algorithms")
        assert len(results) == 1

    def test_filter_combined(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", question_type=QuestionType.TECHNICAL, difficulty=Difficulty.HARD))
        bank.add(Question(text="Q2", question_type=QuestionType.TECHNICAL, difficulty=Difficulty.EASY))
        bank.add(Question(text="Q3", question_type=QuestionType.BEHAVIORAL, difficulty=Difficulty.HARD))
        results = bank.filter(question_type=QuestionType.TECHNICAL, difficulty=Difficulty.HARD)
        assert len(results) == 1
        assert results[0].text == "Q1"

    def test_topics(self):
        bank = QuestionBank()
        bank.add(Question(topic="databases"))
        bank.add(Question(topic="algorithms"))
        bank.add(Question(topic="databases"))
        bank.add(Question(topic=""))
        assert bank.topics() == ["algorithms", "databases"]

    def test_to_dict_from_dict(self):
        bank = QuestionBank()
        bank.add(Question(text="Q1", topic="t1"))
        bank.add(Question(text="Q2", topic="t2"))
        restored = QuestionBank.from_dict(bank.to_dict())
        assert restored.count() == 2
        assert restored.topics() == ["t1", "t2"]
