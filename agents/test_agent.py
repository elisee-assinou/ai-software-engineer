from __future__ import annotations
import json
from agents.base_agent import create_agent, run_agent, parse_json_output
from state.feature_state import GeneratedFile, TaskItem


def generate_tests(
    llm,
    system_prompt: str,
    task: TaskItem,
    generated_files: list[GeneratedFile],
    tools: list,
) -> list[GeneratedFile]:
    executor = create_agent(llm, tools, system_prompt)

    files_summary = []
    for gf in generated_files:
        files_summary.append(f"### {gf['path']}\n```\n{gf['content']}\n```")

    input_text = (
        "Generate tests for the following code:\n\n"
        + "\n\n".join(files_summary)
    )

    output = run_agent(executor, input_text)

    try:
        files_data = parse_json_output(output)
        if isinstance(files_data, dict):
            files_data = [files_data]

        test_files: list[GeneratedFile] = []
        for f in files_data:
            gf: GeneratedFile = {
                "path": f.get("path", ""),
                "content": f.get("content", ""),
                "task_id": task["id"],
                "layer": "test",
                "validation_status": "pending",
                "validation_errors": [],
            }
            test_files.append(gf)
        return test_files
    except (json.JSONDecodeError, KeyError):
        return []
