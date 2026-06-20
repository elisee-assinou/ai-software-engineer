from __future__ import annotations
import json
from agents.base_agent import create_agent, run_agent, parse_json_output
from state.feature_state import TaskItem


def decompose_feature(
    llm,
    system_prompt: str,
    feature_description: str,
    detected_stacks: list[str],
    repo_modules: list[str],
    repo_graph: dict | None = None,
) -> list[TaskItem]:
    tools = []
    executor = create_agent(llm, tools, system_prompt)

    context_parts = [
        f"Feature to implement: {feature_description}",
        f"Detected stacks: {', '.join(detected_stacks)}",
        f"Existing modules: {', '.join(repo_modules) if repo_modules else 'none'}",
    ]
    if repo_graph:
        context_parts.append(
            f"Repository structure: {json.dumps(repo_graph, indent=2)[:2000]}"
        )

    input_text = "\n".join(context_parts)
    output = run_agent(executor, input_text)

    try:
        tasks_data = parse_json_output(output)
        if isinstance(tasks_data, dict):
            tasks_data = [tasks_data]

        tasks: list[TaskItem] = []
        for i, t in enumerate(tasks_data):
            task: TaskItem = {
                "id": t.get("id", f"task-{i + 1}"),
                "type": t.get("type", "backend"),
                "title": t.get("title", ""),
                "description": t.get("description", ""),
                "stack": t.get(
                    "stack",
                    detected_stacks[0] if detected_stacks else "expressjs",
                ),
                "module": t.get("module", ""),
                "layer": t.get("layer", "domain"),
                "is_new_feature": t.get("is_new_feature", True),
                "dependencies": t.get("dependencies", []),
            }
            tasks.append(task)

        has_test = any(t["type"] == "test" for t in tasks)
        if not has_test and tasks:
            test_task: TaskItem = {
                "id": f"task-{len(tasks) + 1}",
                "type": "test",
                "title": "Generate tests",
                "description": (
                    f"Generate unit and integration tests for: {feature_description}"
                ),
                "stack": tasks[0]["stack"],
                "module": tasks[0]["module"],
                "layer": "domain",
                "is_new_feature": tasks[0]["is_new_feature"],
                "dependencies": [t["id"] for t in tasks],
            }
            tasks.append(test_task)

        return tasks
    except (json.JSONDecodeError, KeyError, IndexError):
        return [
            {
                "id": "task-1",
                "type": "backend",
                "title": feature_description,
                "description": feature_description,
                "stack": detected_stacks[0] if detected_stacks else "expressjs",
                "module": "unknown",
                "layer": "domain",
                "is_new_feature": True,
                "dependencies": [],
            }
        ]
