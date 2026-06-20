from __future__ import annotations
import json
from pathlib import Path
from langchain_core.tools import tool


@tool
def write_file_to_disk(repo_path: str, file_path: str, content: str) -> str:
    """Write a file to disk in the target repository. Only call after human approval."""
    full_path = Path(repo_path) / file_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")
    return json.dumps({"written": str(full_path), "lines": len(content.split("\n"))})
