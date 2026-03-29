"""Interview question templates organized by type and topic."""

from __future__ import annotations

from src.models.enums import Difficulty, QuestionType, Role
from src.models.questions import Question


# ── Behavioral Questions ─────────────────────────────────────

BEHAVIORAL_TEMPLATES: list[dict] = [
    {
        "text": "Tell me about a time you had to deal with a difficult team member. How did you handle it?",
        "topic": "teamwork",
        "subtopic": "conflict_resolution",
        "difficulty": "medium",
        "expected_points": [
            "Specific situation described",
            "Actions taken to resolve conflict",
            "Outcome and lessons learned",
            "Empathy and communication skills shown",
        ],
        "follow_ups": [
            "What would you do differently if this happened again?",
            "How did this experience change your approach to teamwork?",
        ],
    },
    {
        "text": "Describe a project where you had to learn a new technology quickly. How did you approach it?",
        "topic": "learning",
        "subtopic": "adaptability",
        "difficulty": "medium",
        "expected_points": [
            "Specific technology and context",
            "Learning strategy described",
            "Challenges faced and overcome",
            "Successful application of new knowledge",
        ],
        "follow_ups": [
            "What resources did you find most helpful?",
            "How do you stay current with new technologies?",
        ],
    },
    {
        "text": "Tell me about a time you failed at something. What did you learn?",
        "topic": "growth",
        "subtopic": "failure_recovery",
        "difficulty": "medium",
        "expected_points": [
            "Honest acknowledgment of failure",
            "Context and what went wrong",
            "Specific lessons learned",
            "How behavior changed afterward",
        ],
        "follow_ups": [
            "How do you prevent similar failures now?",
            "How has this shaped your decision-making process?",
        ],
    },
    {
        "text": "Describe a situation where you had to make a decision with incomplete information.",
        "topic": "decision_making",
        "subtopic": "uncertainty",
        "difficulty": "hard",
        "expected_points": [
            "Context and stakes involved",
            "How available information was gathered",
            "Decision-making framework used",
            "Outcome and risk management",
        ],
        "follow_ups": [
            "What frameworks do you use for decision-making under uncertainty?",
        ],
    },
]

# ── Technical Questions ──────────────────────────────────────

TECHNICAL_TEMPLATES: list[dict] = [
    {
        "text": "Explain the difference between a process and a thread. When would you use each?",
        "topic": "operating_systems",
        "subtopic": "concurrency",
        "difficulty": "medium",
        "expected_points": [
            "Process has own memory space, thread shares",
            "Threads are lighter weight",
            "Use cases: CPU-bound vs I/O-bound",
            "Synchronization challenges with threads",
        ],
        "follow_ups": [
            "How does the GIL affect threading in Python?",
            "What is a deadlock and how do you prevent it?",
        ],
    },
    {
        "text": "What is the CAP theorem? How does it affect distributed system design?",
        "topic": "distributed_systems",
        "subtopic": "consistency",
        "difficulty": "hard",
        "expected_points": [
            "Consistency, Availability, Partition tolerance defined",
            "Can only guarantee two of three",
            "Real-world tradeoff examples (CP vs AP)",
            "Eventual consistency as practical approach",
        ],
        "follow_ups": [
            "Give an example of a CP system vs an AP system.",
            "How does eventual consistency work in practice?",
        ],
    },
    {
        "text": "Explain how a hash table works. What are collision resolution strategies?",
        "topic": "data_structures",
        "subtopic": "hash_tables",
        "difficulty": "medium",
        "expected_points": [
            "Hash function maps keys to indices",
            "O(1) average lookup/insert",
            "Chaining vs open addressing",
            "Load factor and resizing",
        ],
        "follow_ups": [
            "What makes a good hash function?",
            "What is the worst-case time complexity?",
        ],
    },
    {
        "text": "What is database indexing? Explain B-tree vs hash index tradeoffs.",
        "topic": "databases",
        "subtopic": "indexing",
        "difficulty": "hard",
        "expected_points": [
            "Index speeds up read queries",
            "B-tree supports range queries",
            "Hash index for equality lookups",
            "Write performance tradeoffs",
        ],
        "follow_ups": [
            "When would you avoid adding an index?",
            "Explain composite indexes.",
        ],
    },
    {
        "text": "What is REST? How does it differ from GraphQL?",
        "topic": "api_design",
        "subtopic": "rest_vs_graphql",
        "difficulty": "easy",
        "expected_points": [
            "REST uses resources and HTTP methods",
            "GraphQL uses single endpoint with queries",
            "Over-fetching/under-fetching comparison",
            "Use case differences",
        ],
        "follow_ups": [
            "What are the downsides of GraphQL?",
        ],
    },
    {
        "text": "Explain the SOLID principles. Give an example of violating one.",
        "topic": "software_design",
        "subtopic": "solid",
        "difficulty": "medium",
        "expected_points": [
            "Single Responsibility, Open/Closed, Liskov, Interface Segregation, Dependency Inversion",
            "Clear explanation of at least 3",
            "Concrete violation example",
            "How to fix the violation",
        ],
        "follow_ups": [
            "Which SOLID principle do you find most commonly violated?",
        ],
    },
]

# ── System Design Questions ──────────────────────────────────

SYSTEM_DESIGN_TEMPLATES: list[dict] = [
    {
        "text": "Design a URL shortening service like bit.ly.",
        "topic": "system_design",
        "subtopic": "web_services",
        "difficulty": "medium",
        "expected_points": [
            "Hash/encoding strategy for short URLs",
            "Database schema and storage",
            "Read-heavy workload optimization",
            "Caching strategy",
            "Analytics tracking",
        ],
        "follow_ups": [
            "How would you handle billions of URLs?",
            "How would you implement custom short URLs?",
        ],
    },
    {
        "text": "Design a real-time chat application like Slack.",
        "topic": "system_design",
        "subtopic": "real_time",
        "difficulty": "hard",
        "expected_points": [
            "WebSocket for real-time communication",
            "Message storage and retrieval",
            "Presence/online status tracking",
            "Scaling to millions of users",
            "Message delivery guarantees",
        ],
        "follow_ups": [
            "How would you handle message ordering?",
            "How would you implement read receipts?",
        ],
    },
    {
        "text": "Design a rate limiter for an API gateway.",
        "topic": "system_design",
        "subtopic": "infrastructure",
        "difficulty": "medium",
        "expected_points": [
            "Token bucket or sliding window algorithm",
            "Distributed rate limiting with Redis",
            "Per-user vs per-endpoint limits",
            "HTTP 429 response handling",
        ],
        "follow_ups": [
            "How do you handle rate limiting in a distributed system?",
        ],
    },
]

# ── Coding Questions ─────────────────────────────────────────

CODING_TEMPLATES: list[dict] = [
    {
        "text": "Given an array of integers, find two numbers that add up to a target sum. Explain your approach and time complexity.",
        "topic": "algorithms",
        "subtopic": "two_sum",
        "difficulty": "easy",
        "expected_points": [
            "Hash map approach for O(n) time",
            "Brute force O(n^2) mentioned as baseline",
            "Edge cases: duplicates, empty array",
            "Space complexity O(n)",
        ],
        "follow_ups": [
            "What if the array is sorted?",
            "What if you need to find three numbers?",
        ],
    },
    {
        "text": "Implement an LRU cache with O(1) get and put operations. Explain your design.",
        "topic": "algorithms",
        "subtopic": "lru_cache",
        "difficulty": "hard",
        "expected_points": [
            "Hash map + doubly linked list",
            "O(1) get, O(1) put",
            "Eviction of least recently used",
            "Thread safety considerations",
        ],
        "follow_ups": [
            "How would you make this thread-safe?",
            "How would you implement an LFU cache instead?",
        ],
    },
]

# ── Situational Questions ────────────────────────────────────

SITUATIONAL_TEMPLATES: list[dict] = [
    {
        "text": "Your team disagrees on the technology choice for a new project. How do you resolve this?",
        "topic": "leadership",
        "subtopic": "technical_decisions",
        "difficulty": "medium",
        "expected_points": [
            "Gather requirements and constraints first",
            "Create evaluation criteria",
            "Prototype or proof of concept",
            "Consensus building approach",
        ],
        "follow_ups": [
            "What if the team lead strongly disagrees with the majority?",
        ],
    },
    {
        "text": "You discover a critical security vulnerability in production. What do you do?",
        "topic": "incident_response",
        "subtopic": "security",
        "difficulty": "hard",
        "expected_points": [
            "Immediate containment",
            "Notify security team and stakeholders",
            "Assess impact and scope",
            "Fix, test, deploy patch",
            "Post-mortem and prevention",
        ],
        "follow_ups": [
            "How do you balance speed of fix vs thoroughness?",
        ],
    },
]


def _build_question(template: dict, qtype: QuestionType, role: Role) -> Question:
    """Build a Question from a template dict."""
    return Question(
        text=template["text"],
        question_type=qtype,
        difficulty=Difficulty(template["difficulty"]),
        role=role,
        topic=template["topic"],
        subtopic=template.get("subtopic", ""),
        expected_points=template.get("expected_points", []),
        follow_up_prompts=template.get("follow_ups", []),
    )


def get_all_templates() -> list[tuple[dict, QuestionType]]:
    """Return all templates with their question types."""
    pairs: list[tuple[dict, QuestionType]] = []
    for t in BEHAVIORAL_TEMPLATES:
        pairs.append((t, QuestionType.BEHAVIORAL))
    for t in TECHNICAL_TEMPLATES:
        pairs.append((t, QuestionType.TECHNICAL))
    for t in SYSTEM_DESIGN_TEMPLATES:
        pairs.append((t, QuestionType.SYSTEM_DESIGN))
    for t in CODING_TEMPLATES:
        pairs.append((t, QuestionType.CODING))
    for t in SITUATIONAL_TEMPLATES:
        pairs.append((t, QuestionType.SITUATIONAL))
    return pairs


def build_question_bank(role: Role = Role.SOFTWARE_ENGINEER) -> list[Question]:
    """Build a list of Questions from all templates for a given role."""
    questions = []
    for template, qtype in get_all_templates():
        questions.append(_build_question(template, qtype, role))
    return questions
