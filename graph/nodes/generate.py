from __future__ import annotations
from state.feature_state import FeatureState, GeneratedFile
from config.llm import create_llm
from context.prompt_builder import PromptBuilder
from context.loader import detect_is_new_module
from graph.nodes.retrieve_context import get_retriever
from agents.backend_agent import generate_backend_code
from agents.frontend_agent import generate_frontend_code
from agents.mobile_agent import generate_mobile_code
from agents.test_agent import generate_tests
from tools.file_tools import read_project_file
from tools.rag_tools import query_rules

AGENT_MAP = {
    "backend": generate_backend_code,
    "frontend": generate_frontend_code,
    "mobile": generate_mobile_code,
}


def generate_node(state: FeatureState) -> dict:
    retriever = get_retriever()
    prompt_builder = PromptBuilder(retriever)
    llm = create_llm()

    all_generated: list[GeneratedFile] = list(state.get("generated_files", []))
    feedback = state.get("user_feedback", "")
    validation_errors = state.get("validation_summary", "")

    for task in state.get("tasks", []):
        if task["type"] == "test":
            continue

        generator = AGENT_MAP.get(task["type"])
        if not generator:
            continue

        is_new = detect_is_new_module(
            state["target_repo_path"], task["module"]
        ) if task.get("module") else task.get("is_new_feature", True)

        system_prompt = prompt_builder.build_generator_prompt(
            task_description=task["description"],
            stack=task["stack"],
            layer=task["layer"],
            task_type=task["type"],
            is_new=is_new,
        )

        if feedback:
            system_prompt += f"\n\n## User Feedback\n{feedback}"
        if validation_errors:
            system_prompt += f"\n\n## Previous Validation Errors (fix these)\n{validation_errors}"

        tools = [read_project_file, query_rules]
        files = generator(
            llm=llm,
            system_prompt=system_prompt,
            task=task,
            tools=tools,
        )
        all_generated.extend(files)

    test_tasks = [t for t in state.get("tasks", []) if t["type"] == "test"]
    for test_task in test_tasks:
        system_prompt = prompt_builder.build_test_prompt(test_task["stack"])
        test_files = generate_tests(
            llm=llm,
            system_prompt=system_prompt,
            task=test_task,
            generated_files=all_generated,
            tools=[],
        )
        all_generated.extend(test_files)

    return {
        "generated_files": all_generated,
        "execution_status": "validating",
    }
