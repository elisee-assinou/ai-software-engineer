from __future__ import annotations
from agents.backend_agent import generate_backend_code as _generate
from state.feature_state import GeneratedFile, TaskItem


def generate_frontend_code(
    llm,
    system_prompt: str,
    task: TaskItem,
    tools: list,
    existing_files_context: str = "",
) -> list[GeneratedFile]:
    return _generate(llm, system_prompt, task, tools, existing_files_context)
