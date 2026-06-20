from __future__ import annotations

import hashlib
import json
from pathlib import Path

from rag.chunking import chunk_markdown
from rag.vector_store import RulesVectorStore

INDEX_STATE_FILE = "index_state.json"

_GLOB_PATTERNS = [
    "rules/*.md",
    "workflows/*.md",
    "prompts/*.md",
    "architecture/*.md",
    "STARTUP.md",
]


def _file_hash(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def _scan_ai_system(ai_system_path: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for pattern in _GLOB_PATTERNS:
        for f in ai_system_path.glob(pattern):
            rel = str(f.relative_to(ai_system_path))
            files[rel] = _file_hash(f)
    return files


def needs_reindex(ai_system_path: Path, persist_dir: Path) -> bool:
    state_file = persist_dir / INDEX_STATE_FILE
    if not state_file.exists():
        return True
    stored = json.loads(state_file.read_text())
    current = _scan_ai_system(ai_system_path)
    return stored != current


def index_ai_system(
    ai_system_path: Path,
    store: RulesVectorStore,
    persist_dir: Path,
    force: bool = False,
) -> int:
    if not force and not needs_reindex(ai_system_path, persist_dir):
        return 0

    store.clear()
    all_chunks = []

    for pattern in _GLOB_PATTERNS:
        for f in ai_system_path.glob(pattern):
            content = f.read_text(encoding="utf-8")
            chunks = chunk_markdown(content, str(f))
            all_chunks.extend(chunks)

    store.add_chunks(all_chunks)

    state_file = persist_dir / INDEX_STATE_FILE
    state_file.parent.mkdir(parents=True, exist_ok=True)
    current = _scan_ai_system(ai_system_path)
    state_file.write_text(json.dumps(current, indent=2))

    return len(all_chunks)
