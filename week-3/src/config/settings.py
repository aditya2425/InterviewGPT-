import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM Provider Keys ──────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# ── Model Selection ─────────────────────────────────────────
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "openai")
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o")
ANTHROPIC_CHAT_MODEL = os.getenv("ANTHROPIC_CHAT_MODEL", "claude-sonnet-4-20250514")

# ── Interview Settings ──────────────────────────────────────
DEFAULT_DIFFICULTY = os.getenv("DEFAULT_DIFFICULTY", "medium")
DEFAULT_ROLE = os.getenv("DEFAULT_ROLE", "software_engineer")
QUESTIONS_PER_SESSION = int(os.getenv("QUESTIONS_PER_SESSION", "5"))
MAX_FOLLOW_UPS = int(os.getenv("MAX_FOLLOW_UPS", "2"))
ANSWER_MIN_LENGTH = int(os.getenv("ANSWER_MIN_LENGTH", "20"))
ANSWER_MAX_LENGTH = int(os.getenv("ANSWER_MAX_LENGTH", "2000"))

# ── Evaluation ──────────────────────────────────────────────
EVAL_TEMPERATURE = float(os.getenv("EVAL_TEMPERATURE", "0.3"))
PASSING_SCORE = float(os.getenv("PASSING_SCORE", "6.0"))
MAX_SCORE = float(os.getenv("MAX_SCORE", "10.0"))

# ── Storage ─────────────────────────────────────────────────
DATA_DIR = os.getenv("DATA_DIR", "./data")
SESSIONS_DIR = os.getenv("SESSIONS_DIR", "./data/sessions")
