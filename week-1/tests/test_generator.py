"""Tests for question generator."""

import pytest
from src.models.enums import Difficulty, QuestionType, Role
from src.models.questions import Question, QuestionBank
from src.questions.generator import QuestionGenerator, GenerationConfig


def _sample_bank() -> QuestionBank:
    bank = QuestionBank()
    bank.add(Question(text="Q1", question_type=QuestionType.TECHNICAL,
                      difficulty=Difficulty.EASY, role=Role.SOFTWARE_ENGINEER,
                      topic="algorithms"))
    bank.add(Question(text="Q2", question_type=QuestionType.BEHAVIORAL,
                      difficulty=Difficulty.MEDIUM, role=Role.SOFTWARE_ENGINEER,
                      topic="teamwork"))
    bank.add(Question(text="Q3", question_type=QuestionType.TECHNICAL,
                      difficulty=Difficulty.HARD, role=Role.SOFTWARE_ENGINEER,
                      topic="databases"))
    bank.add(Question(text="Q4", question_type=QuestionType.SYSTEM_DESIGN,
                      difficulty=Difficulty.HARD, role=Role.BACKEND_ENGINEER,
                      topic="system_design"))
    return bank


class TestQuestionGenerator:
    def test_load_defaults(self):
        gen = QuestionGenerator()
        gen.load_defaults()
        assert gen.question_count() > 0

    def test_question_count(self):
        gen = QuestionGenerator(_sample_bank())
        assert gen.question_count() == 4

    def test_available_topics(self):
        gen = QuestionGenerator(_sample_bank())
        topics = gen.available_topics()
        assert "algorithms" in topics
        assert "teamwork" in topics
        assert "databases" in topics


class TestGenerationConfig:
    def test_defaults(self):
        config = GenerationConfig()
        assert config.role == Role.SOFTWARE_ENGINEER
        assert config.difficulty is None
        assert config.count == 5
        assert config.seed is None


class TestSelect:
    def test_select_all(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(count=10)
        # Only 3 match SOFTWARE_ENGINEER role
        results = gen.select(config)
        assert len(results) == 3

    def test_select_by_difficulty(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(difficulty=Difficulty.EASY)
        results = gen.select(config)
        assert len(results) == 1
        assert results[0].text == "Q1"

    def test_select_by_type(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(question_types=[QuestionType.TECHNICAL])
        results = gen.select(config)
        assert len(results) == 2
        assert all(q.question_type == QuestionType.TECHNICAL for q in results)

    def test_select_by_topic(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(topics=["algorithms"])
        results = gen.select(config)
        assert len(results) == 1

    def test_select_by_role(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(role=Role.BACKEND_ENGINEER, count=10)
        results = gen.select(config)
        assert len(results) == 1
        assert results[0].text == "Q4"

    def test_select_count_limit(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(count=2)
        results = gen.select(config)
        assert len(results) == 2

    def test_select_empty(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(difficulty=Difficulty.EXPERT)
        results = gen.select(config)
        assert results == []

    def test_select_deterministic_with_seed(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(count=3, seed=42)
        r1 = gen.select(config)
        r2 = gen.select(config)
        assert [q.text for q in r1] == [q.text for q in r2]

    def test_select_combined_filters(self):
        gen = QuestionGenerator(_sample_bank())
        config = GenerationConfig(
            question_types=[QuestionType.TECHNICAL],
            difficulty=Difficulty.HARD,
        )
        results = gen.select(config)
        assert len(results) == 1
        assert results[0].text == "Q3"


class TestGenerateCustom:
    def test_create_custom(self):
        gen = QuestionGenerator()
        q = gen.generate_custom(
            text="What is Docker?",
            topic="devops",
            difficulty=Difficulty.EASY,
        )
        assert q.text == "What is Docker?"
        assert q.topic == "devops"
        assert q.difficulty == Difficulty.EASY

    def test_custom_with_expected_points(self):
        gen = QuestionGenerator()
        q = gen.generate_custom(
            text="Explain microservices",
            expected_points=["Loose coupling", "Independent deployment"],
        )
        assert len(q.expected_points) == 2


class TestFollowUp:
    def test_follow_up_from_templates(self):
        gen = QuestionGenerator()
        q = Question(
            text="Test?",
            follow_up_prompts=["Follow up A", "Follow up B"],
        )
        follow_up = gen.get_follow_up(q, "some answer")
        assert follow_up in q.follow_up_prompts

    def test_follow_up_deterministic(self):
        gen = QuestionGenerator()
        q = Question(follow_up_prompts=["A", "B", "C"])
        f1 = gen.get_follow_up(q, "same answer")
        f2 = gen.get_follow_up(q, "same answer")
        assert f1 == f2

    def test_generic_follow_up(self):
        gen = QuestionGenerator()
        q = Question(question_type=QuestionType.TECHNICAL, follow_up_prompts=[])
        follow_up = gen.get_follow_up(q, "answer")
        assert "tradeoffs" in follow_up.lower()

    def test_generic_follow_up_behavioral(self):
        gen = QuestionGenerator()
        q = Question(question_type=QuestionType.BEHAVIORAL, follow_up_prompts=[])
        follow_up = gen.get_follow_up(q, "answer")
        assert "example" in follow_up.lower()

    def test_generic_follow_up_system_design(self):
        gen = QuestionGenerator()
        q = Question(question_type=QuestionType.SYSTEM_DESIGN, follow_up_prompts=[])
        follow_up = gen.get_follow_up(q, "answer")
        assert "scale" in follow_up.lower()
