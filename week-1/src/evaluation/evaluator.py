"""Answer evaluation engine."""

from __future__ import annotations

import re

from src.models.enums import AnswerRating, QuestionType
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation, EvaluationCriterion
from src.evaluation.criteria import get_criteria_for_type


class AnswerEvaluator:
    """Evaluate interview answers using heuristic and LLM-based methods."""

    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    def evaluate(self, question: Question, answer: Answer) -> AnswerEvaluation:
        """Evaluate an answer against a question."""
        if self.llm_client:
            return self._evaluate_with_llm(question, answer)
        return self._evaluate_heuristic(question, answer)

    def _evaluate_heuristic(
        self, question: Question, answer: Answer,
    ) -> AnswerEvaluation:
        """Heuristic-based evaluation (no LLM needed)."""
        criteria = get_criteria_for_type(question.question_type)
        answer_text = answer.text.strip()

        # Score each criterion
        scored_criteria = []
        for criterion in criteria:
            score = self._score_criterion(criterion.name, question, answer_text)
            scored_criteria.append(EvaluationCriterion(
                name=criterion.name,
                score=score,
                max_score=criterion.max_score,
                weight=criterion.weight,
                feedback=self._criterion_feedback(criterion.name, score),
            ))

        # Calculate overall score
        total_weight = sum(c.weight for c in scored_criteria)
        if total_weight > 0:
            overall = sum(c.weighted_score() for c in scored_criteria) / total_weight
        else:
            overall = 0.0

        # Determine covered/missed expected points
        covered, missed = self._check_expected_points(question, answer_text)

        # Identify strengths and improvements
        strengths = self._identify_strengths(scored_criteria, answer_text)
        improvements = self._identify_improvements(scored_criteria, answer_text)

        return AnswerEvaluation(
            answer_id=answer.answer_id,
            question_id=question.question_id,
            overall_score=round(overall, 2),
            rating=AnswerRating.from_score(overall),
            criteria=scored_criteria,
            strengths=strengths,
            improvements=improvements,
            expected_points_covered=covered,
            expected_points_missed=missed,
        )

    def _score_criterion(
        self, name: str, question: Question, answer_text: str,
    ) -> float:
        """Score a single criterion heuristically."""
        words = answer_text.split()
        word_count = len(words)
        sentences = [s.strip() for s in re.split(r'[.!?]+', answer_text) if s.strip()]
        sentence_count = len(sentences)

        if name == "relevance":
            return self._relevance_score(question, answer_text)
        elif name == "completeness":
            return self._completeness_score(question, answer_text)
        elif name == "clarity":
            return self._clarity_score(word_count, sentence_count)
        elif name == "depth":
            return self._depth_score(word_count, sentence_count)
        elif name == "structure":
            return self._structure_score(answer_text)
        elif name == "examples":
            return self._examples_score(answer_text)
        elif name == "star_format":
            return self._star_format_score(answer_text)
        elif name == "accuracy":
            return self._accuracy_score(question, answer_text)
        elif name == "correctness":
            return self._correctness_score(question, answer_text)
        elif name == "complexity_analysis":
            return self._complexity_analysis_score(answer_text)
        elif name == "scalability":
            return self._scalability_score(answer_text)
        elif name == "tradeoffs":
            return self._tradeoffs_score(answer_text)
        elif name == "practicality":
            return self._practicality_score(answer_text)
        elif name == "leadership":
            return self._leadership_score(answer_text)
        return 5.0  # default mid-score

    def _relevance_score(self, question: Question, answer: str) -> float:
        """Keyword overlap between question and answer."""
        q_words = set(re.findall(r'\w+', question.text.lower()))
        a_words = set(re.findall(r'\w+', answer.lower()))
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                     "have", "has", "had", "do", "does", "did", "will", "would",
                     "could", "should", "of", "in", "to", "for", "with", "on",
                     "at", "from", "by", "and", "or", "but", "not", "it", "this",
                     "that", "you", "your", "how", "what", "when", "where", "why",
                     "can", "tell", "me", "about", "time", "i"}
        q_words -= stopwords
        a_words -= stopwords
        if not q_words:
            return 5.0
        overlap = len(q_words & a_words) / len(q_words)
        return min(10.0, overlap * 12)  # scale up, cap at 10

    def _completeness_score(self, question: Question, answer: str) -> float:
        """How many expected points are covered."""
        if not question.expected_points:
            # Fall back to length-based
            word_count = len(answer.split())
            if word_count >= 100:
                return 8.0
            elif word_count >= 50:
                return 6.0
            elif word_count >= 20:
                return 4.0
            return 2.0

        covered = 0
        answer_lower = answer.lower()
        for point in question.expected_points:
            # Check if key words from expected point appear in answer
            point_words = set(re.findall(r'\w+', point.lower())) - {
                "the", "a", "an", "is", "are", "and", "or", "of", "in", "to",
            }
            if not point_words:
                continue
            matches = sum(1 for w in point_words if w in answer_lower)
            if matches / len(point_words) >= 0.4:
                covered += 1

        ratio = covered / len(question.expected_points)
        return min(10.0, ratio * 10)

    def _clarity_score(self, word_count: int, sentence_count: int) -> float:
        """Clarity based on sentence structure."""
        if sentence_count == 0:
            return 1.0
        avg_sentence_len = word_count / sentence_count
        # Ideal: 15-25 words per sentence
        if 10 <= avg_sentence_len <= 30:
            return 8.0
        elif 5 <= avg_sentence_len <= 40:
            return 6.0
        return 4.0

    def _depth_score(self, word_count: int, sentence_count: int) -> float:
        """Depth based on answer length."""
        if word_count >= 150:
            return 9.0
        elif word_count >= 100:
            return 7.0
        elif word_count >= 50:
            return 5.0
        elif word_count >= 20:
            return 3.0
        return 1.0

    def _structure_score(self, answer: str) -> float:
        """Check for structured formatting."""
        score = 5.0
        if any(marker in answer for marker in ["1.", "2.", "- ", "* ", "First", "Second"]):
            score += 2.0
        if "\n" in answer:
            score += 1.0
        if len(answer.split()) > 50:
            score += 1.0
        return min(10.0, score)

    def _examples_score(self, answer: str) -> float:
        """Check if concrete examples are given."""
        example_markers = ["for example", "for instance", "such as", "like ",
                          "specifically", "in my experience", "at my previous",
                          "when i", "one time"]
        lower = answer.lower()
        matches = sum(1 for m in example_markers if m in lower)
        if matches >= 2:
            return 9.0
        elif matches == 1:
            return 7.0
        return 4.0

    def _star_format_score(self, answer: str) -> float:
        """Check for STAR format (Situation, Task, Action, Result)."""
        lower = answer.lower()
        star_keywords = {
            "situation": ["situation", "context", "background", "scenario"],
            "task": ["task", "goal", "objective", "challenge", "problem"],
            "action": ["action", "approach", "decided", "implemented", "did"],
            "result": ["result", "outcome", "impact", "achieved", "learned"],
        }
        covered = 0
        for component, keywords in star_keywords.items():
            if any(kw in lower for kw in keywords):
                covered += 1
        return min(10.0, (covered / 4) * 10)

    def _accuracy_score(self, question: Question, answer: str) -> float:
        """Technical accuracy (proxy via expected points)."""
        return self._completeness_score(question, answer)

    def _correctness_score(self, question: Question, answer: str) -> float:
        """Coding correctness (proxy via expected points + code markers)."""
        base = self._completeness_score(question, answer)
        lower = answer.lower()
        if any(kw in lower for kw in ["def ", "function", "class ", "return ",
                                       "for ", "while ", "if "]):
            base = min(10.0, base + 1.0)
        return base

    def _complexity_analysis_score(self, answer: str) -> float:
        """Check for complexity analysis mentions."""
        lower = answer.lower()
        markers = ["o(n)", "o(1)", "o(n^2)", "o(log", "time complexity",
                   "space complexity", "big o", "linear", "constant",
                   "logarithmic", "quadratic"]
        matches = sum(1 for m in markers if m in lower)
        if matches >= 3:
            return 9.0
        elif matches >= 2:
            return 7.0
        elif matches >= 1:
            return 5.0
        return 2.0

    def _scalability_score(self, answer: str) -> float:
        """Check for scalability considerations."""
        lower = answer.lower()
        markers = ["scale", "million", "billion", "partition", "shard",
                   "replicate", "cache", "load balanc", "horizontal",
                   "vertical", "throughput", "latency"]
        matches = sum(1 for m in markers if m in lower)
        return min(10.0, 3.0 + matches * 1.5)

    def _tradeoffs_score(self, answer: str) -> float:
        """Check for tradeoff discussions."""
        lower = answer.lower()
        markers = ["tradeoff", "trade-off", "however", "on the other hand",
                   "downside", "disadvantage", "advantage", "pros and cons",
                   "versus", "vs", "alternatively", "compared to"]
        matches = sum(1 for m in markers if m in lower)
        if matches >= 3:
            return 9.0
        elif matches >= 2:
            return 7.0
        elif matches >= 1:
            return 5.0
        return 3.0

    def _practicality_score(self, answer: str) -> float:
        """How practical and actionable is the answer."""
        lower = answer.lower()
        markers = ["i would", "first", "then", "next", "finally",
                   "step", "plan", "approach", "ensure", "communicate"]
        matches = sum(1 for m in markers if m in lower)
        return min(10.0, 3.0 + matches * 1.2)

    def _leadership_score(self, answer: str) -> float:
        """Leadership qualities in the answer."""
        lower = answer.lower()
        markers = ["team", "collaborate", "communicate", "stakeholder",
                   "mentor", "lead", "consensus", "delegate", "ownership"]
        matches = sum(1 for m in markers if m in lower)
        return min(10.0, 3.0 + matches * 1.5)

    def _check_expected_points(
        self, question: Question, answer: str,
    ) -> tuple[list[str], list[str]]:
        """Check which expected points are covered and missed."""
        covered = []
        missed = []
        answer_lower = answer.lower()

        for point in question.expected_points:
            point_words = set(re.findall(r'\w+', point.lower())) - {
                "the", "a", "an", "is", "are", "and", "or", "of", "in", "to",
            }
            if not point_words:
                covered.append(point)
                continue
            matches = sum(1 for w in point_words if w in answer_lower)
            if matches / len(point_words) >= 0.4:
                covered.append(point)
            else:
                missed.append(point)

        return covered, missed

    def _identify_strengths(
        self, criteria: list[EvaluationCriterion], answer: str,
    ) -> list[str]:
        strengths = []
        for c in criteria:
            if c.score >= 7.0:
                strengths.append(f"Strong {c.name} ({c.score:.1f}/10)")
        if len(answer.split()) >= 100:
            strengths.append("Detailed answer with good depth")
        return strengths

    def _identify_improvements(
        self, criteria: list[EvaluationCriterion], answer: str,
    ) -> list[str]:
        improvements = []
        for c in criteria:
            if c.score < 5.0:
                improvements.append(f"Improve {c.name} (scored {c.score:.1f}/10)")
        if len(answer.split()) < 30:
            improvements.append("Provide a more detailed answer")
        return improvements

    def _criterion_feedback(self, name: str, score: float) -> str:
        """Generate brief feedback for a criterion score."""
        if score >= 8.0:
            return f"Excellent {name}."
        elif score >= 6.0:
            return f"Good {name}, could be stronger."
        elif score >= 4.0:
            return f"Adequate {name}, needs more depth."
        return f"Weak {name}, significant improvement needed."

    def _evaluate_with_llm(
        self, question: Question, answer: Answer,
    ) -> AnswerEvaluation:
        """LLM-based evaluation (delegates to heuristic + LLM feedback)."""
        # Start with heuristic base
        evaluation = self._evaluate_heuristic(question, answer)

        # Enhance with LLM feedback
        prompt = self._build_eval_prompt(question, answer)
        try:
            response = self.llm_client.chat(
                prompt=prompt,
                system="You are an expert interview coach. Evaluate answers concisely.",
                temperature=0.3,
            )
            if response and not response.startswith("Error"):
                evaluation.sample_answer = response
        except Exception:
            pass

        return evaluation

    def _build_eval_prompt(self, question: Question, answer: Answer) -> str:
        """Build evaluation prompt for LLM."""
        points = "\n".join(f"  - {p}" for p in question.expected_points) if question.expected_points else "  (none specified)"
        return (
            f"Question ({question.question_type.value}, {question.difficulty.value}):\n"
            f"{question.text}\n\n"
            f"Expected points:\n{points}\n\n"
            f"Candidate's answer:\n{answer.text}\n\n"
            f"Provide a brief sample ideal answer (2-3 sentences)."
        )
