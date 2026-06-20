from __future__ import annotations
import json
from langchain_core.tools import tool


@tool
def generate_file(path: str, content: str, task_id: str, layer: str) -> str:
    """Register a generated file in memory. Does NOT write to disk. Returns confirmation."""
    return json.dumps({
        "path": path,
        "content": content,
        "task_id": task_id,
        "layer": layer,
        "validation_status": "pending",
        "validation_errors": [],
    })
