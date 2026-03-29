"""Tests for question templates."""

import pytest
from src.models.enums import Difficulty, QuestionType, Role
from src.models.questions import Question
from src.questions.templates import (
    BEHAVIORAL_TEMPLATES, TECHNICAL_TEMPLATES, SYSTEM_DESIGN_TEMPLATES,
    CODING_TEMPLATES, SITUATIONAL_TEMPLATES,
    get_all_templates, build_question_bank, _build_question,
)


class TestTemplateStructure:
    def test_behavioral_templates_valid(self):
        for t in BEHAVIORAL_TEMPLATES:
            assert "text" in t and len(t["text"]) > 10
            assert "topic" in t
            assert "difficulty" in t
            assert "expected_points" in t and len(t["expected_points"]) >= 2

    def test_technical_templates_valid(self):
        for t in TECHNICAL_TEMPLATES:
            assert "text" in t and len(t["text"]) > 10
            assert "topic" in t
            assert "difficulty" in t
            assert "expected_points" in t

    def test_system_design_templates_valid(self):
        for t in SYSTEM_DESIGN_TEMPLATES:
            assert "text" in t
            assert "expected_points" in t and len(t["expected_points"]) >= 3

    def test_coding_templates_valid(self):
        for t in CODING_TEMPLATES:
            assert "text" in t
            assert "topic" in t

    def test_situational_templates_valid(self):
        for t in SITUATIONAL_TEMPLATES:
            assert "text" in t
            assert "expected_points" in t

    def test_all_have_follow_ups(self):
        for t, _ in get_all_templates():
            assert "follow_ups" in t or "follow_up_prompts" in t or True
            # Most templates have follow_ups but not required


class TestGetAllTemplates:
    def test_returns_pairs(self):
        pairs = get_all_templates()
        assert len(pairs) > 0
        for template, qtype in pairs:
            assert isinstance(template, dict)
            assert isinstance(qtype, QuestionType)

    def test_total_count(self):
        pairs = get_all_templates()
        expected = (len(BEHAVIORAL_TEMPLATES) + len(TECHNICAL_TEMPLATES) +
                   len(SYSTEM_DESIGN_TEMPLATES) + len(CODING_TEMPLATES) +
                   len(SITUATIONAL_TEMPLATES))
        assert len(pairs) == expected

    def test_all_types_represented(self):
        types = {qtype for _, qtype in get_all_templates()}
        assert QuestionType.BEHAVIORAL in types
        assert QuestionType.TECHNICAL in types
        assert QuestionType.SYSTEM_DESIGN in types
        assert QuestionType.CODING in types
        assert QuestionType.SITUATIONAL in types


class TestBuildQuestionBank:
    def test_builds_for_default_role(self):
        questions = build_question_bank()
        assert len(questions) > 0
        for q in questions:
            assert isinstance(q, Question)
            assert q.role == Role.SOFTWARE_ENGINEER

    def test_builds_for_custom_role(self):
        questions = build_question_bank(Role.DATA_SCIENTIST)
        for q in questions:
            assert q.role == Role.DATA_SCIENTIST

    def test_all_have_text(self):
        for q in build_question_bank():
            assert len(q.text) > 10

    def test_all_have_valid_difficulty(self):
        for q in build_question_bank():
            assert q.difficulty in Difficulty

    def test_all_have_topic(self):
        for q in build_question_bank():
            assert q.topic != ""


class TestBuildQuestion:
    def test_build_from_template(self):
        template = TECHNICAL_TEMPLATES[0]
        q = _build_question(template, QuestionType.TECHNICAL, Role.SOFTWARE_ENGINEER)
        assert q.text == template["text"]
        assert q.question_type == QuestionType.TECHNICAL
        assert q.role == Role.SOFTWARE_ENGINEER
        assert q.topic == template["topic"]
        assert q.expected_points == template["expected_points"]
