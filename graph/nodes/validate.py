from __future__ import annotations
from state.feature_state import FeatureState
from config.llm import create_llm
from context.prompt_builder import PromptBuilder
from graph.nodes.retrieve_context import get_retriever
from agents.validator_agent import validate_files


def validate_node(state: FeatureState) -> dict:
    retriever = get_retriever()
    prompt_builder = PromptBuilder(retriever)

    stacks = state.get("detected_stacks", [])
    stack = stacks[0] if stacks else "expressjs"

    llm = create_llm()
    validator_prompt = prompt_builder.build_validator_prompt(stack)

    updated_files, all_passed, summary = validate_files(
        files=state.get("generated_files", []),
        stack=stack,
        llm=llm,
        validator_prompt=validator_prompt,
    )

    retry_count = state.get("retry_count", 0)
    if not all_passed:
        retry_count += 1

    return {
        "generated_files": updated_files,
        "validation_passed": all_passed,
        "validation_summary": summary,
        "retry_count": retry_count,
        "execution_status": "previewing",
    }
