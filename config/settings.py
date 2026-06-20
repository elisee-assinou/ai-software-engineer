from __future__ import annotations

from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

AI_SYSTEM_PATH = Path(os.getenv("AI_SYSTEM_PATH", str(Path.home() / "ai-system")))
CHROMA_PERSIST_DIR = Path(__file__).parent.parent / "data" / "chroma"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_EMBED_MODEL = "nomic-embed-text"
OLLAMA_CHAT_MODEL = "qwen3.5:9b-mlx"
ANTHROPIC_MODEL = "claude-sonnet-4-20250514"
DEFAULT_PROVIDER = os.getenv("LLM_PROVIDER", "claude")
MAX_FILE_LINES = 150
MAX_USECASE_LINES = 60
MAX_RETRIES = 2

STACK_TO_RULES: dict[str, str] = {
    "expressjs": "rules/expressjs.md",
    "nestjs": "rules/nestJs.md",
    "django": "rules/django.md",
    "fastapi": "rules/python-fastapi.md",
    "nextjs": "rules/nextjs.md",
    "frontend": "rules/frontend.md",
    "flutter": "rules/flutter.md",
}

WORKFLOW_SELECTION: dict[tuple[str, bool], str] = {
    ("backend", True): "workflows/new-backend-workflow.md",
    ("backend", False): "workflows/existing-backend-workflow.md",
    ("frontend", True): "workflows/new-frontend-workflow.md",
    ("frontend", False): "workflows/existing-frontend-workflow.md",
    ("mobile", True): "workflows/new-backend-workflow.md",
    ("mobile", False): "workflows/existing-backend-workflow.md",
}

PROMPT_SELECTION: dict[str, str] = {
    "supervisor": "prompts/system-architect.md",
    "generator": "prompts/system-fullstack.md",
    "validator": "prompts/system-review.md",
}
