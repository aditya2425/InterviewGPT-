"""Tests for answer evaluator."""

import pytest
from src.models.enums import Difficulty, QuestionType, AnswerRating
from src.models.questions import Question
from src.models.answers import Answer, AnswerEvaluation
from src.evaluation.evaluator import AnswerEvaluator


def _tech_question():
    return Question(
        text="Explain the difference between a process and a thread. When would you use each?",
        question_type=QuestionType.TECHNICAL,
        difficulty=Difficulty.MEDIUM,
        topic="operating_systems",
        expected_points=[
            "Process has own memory space, thread shares",
            "Threads are lighter weight",
            "Use cases: CPU-bound vs I/O-bound",
            "Synchronization challenges with threads",
        ],
    )


def _behavioral_question():
    return Question(
        text="Tell me about a time you had to deal with a difficult team member.",
        question_type=QuestionType.BEHAVIORAL,
        difficulty=Difficulty.MEDIUM,
        topic="teamwork",
        expected_points=[
            "Specific situation described",
            "Actions taken to resolve conflict",
            "Outcome and lessons learned",
            "Empathy and communication skills shown",
        ],
    )


class TestEvaluatorHeuristic:
    def test_good_technical_answer(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(
            question_id=q.question_id,
            text=(
                "A process is an independent execution unit with its own memory space, "
                "while a thread shares memory with other threads in the same process. "
                "Threads are lighter weight and faster to create. For CPU-bound tasks, "
                "you'd use multiple processes to avoid GIL issues in Python. For I/O-bound "
                "work, threads work well. The main challenge with threads is synchronization - "
                "you need locks and mutexes to prevent race conditions and deadlocks."
            ),
        )
        evaluation = evaluator.evaluate(q, answer)
        assert isinstance(evaluation, AnswerEvaluation)
        assert evaluation.overall_score > 5.0
        assert len(evaluation.criteria) > 0
        assert len(evaluation.expected_points_covered) > 0

    def test_poor_technical_answer(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="I don't know.")
        evaluation = evaluator.evaluate(q, answer)
        assert evaluation.overall_score < 5.0
        assert len(evaluation.improvements) > 0

    def test_good_behavioral_answer(self):
        evaluator = AnswerEvaluator()
        q = _behavioral_question()
        answer = Answer(
            question_id=q.question_id,
            text=(
                "In my previous role, I had a situation where a team member consistently "
                "missed deadlines. The task was to ensure our project stayed on track. "
                "I decided to approach them privately and communicate my concerns with "
                "empathy. I learned they were dealing with personal issues. We worked "
                "together to adjust the workload. The result was improved team collaboration "
                "and we delivered on time. The outcome taught me the importance of "
                "understanding context before making judgments."
            ),
        )
        evaluation = evaluator.evaluate(q, answer)
        assert evaluation.overall_score > 5.0
        # STAR format should be detected
        star_criterion = next((c for c in evaluation.criteria if c.name == "star_format"), None)
        assert star_criterion is not None
        assert star_criterion.score > 5.0

    def test_empty_answer(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="")
        evaluation = evaluator.evaluate(q, answer)
        assert evaluation.overall_score < 5.0

    def test_evaluation_has_rating(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="Processes and threads are different.")
        evaluation = evaluator.evaluate(q, answer)
        assert isinstance(evaluation.rating, AnswerRating)

    def test_evaluation_ids_match(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        a = Answer(question_id=q.question_id, text="Answer text here.")
        evaluation = evaluator.evaluate(q, a)
        assert evaluation.answer_id == a.answer_id
        assert evaluation.question_id == q.question_id


class TestExpectedPoints:
    def test_covered_points(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(
            question_id=q.question_id,
            text="A process has its own memory space while threads share memory. Threads are lighter weight.",
        )
        evaluation = evaluator.evaluate(q, answer)
        assert len(evaluation.expected_points_covered) >= 2
        assert len(evaluation.expected_points_missed) >= 1

    def test_no_points_covered(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="I like pizza and ice cream.")
        evaluation = evaluator.evaluate(q, answer)
        assert len(evaluation.expected_points_missed) >= 3


class TestSpecificScoring:
    def test_complexity_analysis_detected(self):
        evaluator = AnswerEvaluator()
        q = Question(
            text="Implement two sum",
            question_type=QuestionType.CODING,
            expected_points=["Hash map", "O(n) time"],
        )
        answer = Answer(
            text="Use a hash map for O(n) time complexity and O(n) space complexity. "
                 "The brute force is O(n^2) with two nested loops.",
        )
        evaluation = evaluator.evaluate(q, answer)
        complexity_criterion = next(
            (c for c in evaluation.criteria if c.name == "complexity_analysis"), None
        )
        assert complexity_criterion is not None
        assert complexity_criterion.score >= 7.0

    def test_scalability_detected(self):
        evaluator = AnswerEvaluator()
        q = Question(
            text="Design a URL shortener",
            question_type=QuestionType.SYSTEM_DESIGN,
            expected_points=["Hash strategy", "Database"],
        )
        answer = Answer(
            text="We can scale horizontally with sharding. Use a cache layer to handle "
                 "millions of requests. Load balancing distributes traffic. Consider "
                 "partitioning the database for throughput.",
        )
        evaluation = evaluator.evaluate(q, answer)
        scalability = next(
            (c for c in evaluation.criteria if c.name == "scalability"), None
        )
        assert scalability is not None
        assert scalability.score >= 6.0

    def test_star_format_detection(self):
        evaluator = AnswerEvaluator()
        q = _behavioral_question()
        answer = Answer(
            text="The situation was that our team faced a tight deadline. "
                 "My task was to coordinate the effort. "
                 "I took action by organizing daily standups. "
                 "The result was we delivered on time.",
        )
        evaluation = evaluator.evaluate(q, answer)
        star = next((c for c in evaluation.criteria if c.name == "star_format"), None)
        assert star is not None
        assert star.score >= 7.0

    def test_examples_scoring(self):
        evaluator = AnswerEvaluator()
        q = _behavioral_question()
        answer = Answer(
            text="For example, in my experience at my previous company, "
                 "I encountered this situation. Specifically, when I was "
                 "working on a project, I had to resolve a conflict.",
        )
        evaluation = evaluator.evaluate(q, answer)
        examples = next((c for c in evaluation.criteria if c.name == "examples"), None)
        assert examples is not None
        assert examples.score >= 7.0


class TestWithMockLLM:
    def test_llm_evaluation(self):
        class MockLLM:
            def chat(self, prompt, system="", temperature=0.3):
                return "A good answer would cover process isolation, shared memory in threads, and synchronization."

        evaluator = AnswerEvaluator(llm_client=MockLLM())
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="Processes and threads differ in memory.")
        evaluation = evaluator.evaluate(q, answer)
        assert evaluation.sample_answer != ""

    def test_llm_error_graceful(self):
        class BrokenLLM:
            def chat(self, prompt, system="", temperature=0.3):
                raise RuntimeError("API down")

        evaluator = AnswerEvaluator(llm_client=BrokenLLM())
        q = _tech_question()
        answer = Answer(question_id=q.question_id, text="Some answer about processes.")
        evaluation = evaluator.evaluate(q, answer)
        # Should still return heuristic evaluation
        assert evaluation.overall_score > 0


class TestBuildEvalPrompt:
    def test_prompt_structure(self):
        evaluator = AnswerEvaluator()
        q = _tech_question()
        a = Answer(question_id=q.question_id, text="My answer.")
        prompt = evaluator._build_eval_prompt(q, a)
        assert "technical" in prompt.lower()
        assert "medium" in prompt.lower()
        assert q.text in prompt
        assert a.text in prompt
        assert "Expected points" in prompt
