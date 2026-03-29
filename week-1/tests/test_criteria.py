"""Tests for evaluation criteria."""

import pytest
from src.models.enums import QuestionType
from src.evaluation.criteria import (
    relevance_criterion, completeness_criterion, clarity_criterion,
    depth_criterion, structure_criterion, examples_criterion,
    get_criteria_for_type, total_weight,
)


class TestIndividualCriteria:
    def test_relevance(self):
        c = relevance_criterion()
        assert c.name == "relevance"
        assert c.weight == 1.5
        assert c.max_score == 10.0

    def test_completeness(self):
        c = completeness_criterion()
        assert c.name == "completeness"
        assert c.weight == 1.5

    def test_clarity(self):
        c = clarity_criterion()
        assert c.name == "clarity"
        assert c.weight == 1.0

    def test_depth(self):
        c = depth_criterion()
        assert c.name == "depth"

    def test_structure(self):
        c = structure_criterion()
        assert c.name == "structure"
        assert c.weight == 0.5

    def test_examples(self):
        c = examples_criterion()
        assert c.name == "examples"
        assert c.weight == 0.5


class TestGetCriteriaForType:
    def test_behavioral_criteria(self):
        criteria = get_criteria_for_type(QuestionType.BEHAVIORAL)
        names = [c.name for c in criteria]
        assert "relevance" in names
        assert "completeness" in names
        assert "clarity" in names
        assert "star_format" in names
        assert "examples" in names

    def test_technical_criteria(self):
        criteria = get_criteria_for_type(QuestionType.TECHNICAL)
        names = [c.name for c in criteria]
        assert "relevance" in names
        assert "depth" in names
        assert "accuracy" in names

    def test_system_design_criteria(self):
        criteria = get_criteria_for_type(QuestionType.SYSTEM_DESIGN)
        names = [c.name for c in criteria]
        assert "scalability" in names
        assert "tradeoffs" in names
        assert "structure" in names

    def test_coding_criteria(self):
        criteria = get_criteria_for_type(QuestionType.CODING)
        names = [c.name for c in criteria]
        assert "correctness" in names
        assert "complexity_analysis" in names

    def test_situational_criteria(self):
        criteria = get_criteria_for_type(QuestionType.SITUATIONAL)
        names = [c.name for c in criteria]
        assert "practicality" in names
        assert "leadership" in names

    def test_all_have_base_criteria(self):
        for qtype in QuestionType:
            criteria = get_criteria_for_type(qtype)
            names = [c.name for c in criteria]
            assert "relevance" in names
            assert "completeness" in names
            assert "clarity" in names

    def test_criteria_count_varies(self):
        behavioral = get_criteria_for_type(QuestionType.BEHAVIORAL)
        coding = get_criteria_for_type(QuestionType.CODING)
        assert len(behavioral) == 5
        assert len(coding) == 5


class TestTotalWeight:
    def test_simple(self):
        criteria = get_criteria_for_type(QuestionType.TECHNICAL)
        w = total_weight(criteria)
        assert w > 0

    def test_empty(self):
        assert total_weight([]) == 0.0
