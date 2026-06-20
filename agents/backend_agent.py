from __future__ import annotations
import json
from agents.base_agent import create_agent, run_agent, parse_json_output
from state.feature_state import GeneratedFile, TaskItem


def generate_backend_code(
    llm,
    system_prompt: str,
    task: TaskItem,
    tools: list,
    existing_files_context: str = "",
) -> list[GeneratedFile]:
    executor = create_agent(llm, tools, system_prompt)

    input_text = (
        f"Task: {task['title']}\n"
        f"Description: {task['description']}\n"
        f"Module: {task['module']}\n"
        f"Layer: {task['layer']}\n"
        f"Stack: {task['stack']}\n"
        f"New feature: {task['is_new_feature']}\n"
    )
    if existing_files_context:
        input_text += f"\nExisting code context:\n{existing_files_context}"

    output = run_agent(executor, input_text)
    return _parse_generated_files(output, task["id"])


def _parse_generated_files(output: str, task_id: str) -> list[GeneratedFile]:
    try:
        files_data = parse_json_output(output)
        if isinstance(files_data, dict):
            files_data = [files_data]

        files: list[GeneratedFile] = []
        for f in files_data:
            gf: GeneratedFile = {
                "path": f.get("path", ""),
                "content": f.get("content", ""),
                "task_id": task_id,
                "layer": _detect_layer(f.get("path", "")),
                "validation_status": "pending",
                "validation_errors": [],
            }
            files.append(gf)
        return files
    except (json.JSONDecodeError, KeyError):
        return []


def _detect_layer(path: str) -> str:
    if "/domain/" in path:
        return "domain"
    elif "/application/" in path:
        return "application"
    elif "/infrastructure/" in path:
        return "infrastructure"
    elif "/presentation/" in path or "/ui/" in path:
        return "presentation"
    return "unknown"
