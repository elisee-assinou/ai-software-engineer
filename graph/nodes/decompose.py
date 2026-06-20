from __future__ import annotations
from state.feature_state import FeatureState
from config.llm import create_llm
from context.prompt_builder import PromptBuilder
from agents.supervisor_agent import decompose_feature
from graph.nodes.retrieve_context import get_retriever


def decompose_node(state: FeatureState) -> dict:
    retriever = get_retriever()
    prompt_builder = PromptBuilder(retriever)
    system_prompt = prompt_builder.build_supervisor_prompt()

    llm = create_llm()

    repo_modules = []
    repo_graph = state.get("repo_graph")
    if repo_graph and isinstance(repo_graph, dict):
        repo_modules = repo_graph.get("modules", [])

    tasks = decompose_feature(
        llm=llm,
        system_prompt=system_prompt,
        feature_description=state["feature_description"],
        detected_stacks=state.get("detected_stacks", []),
        repo_modules=repo_modules,
        repo_graph=repo_graph,
    )

    return {
        "tasks": tasks,
        "execution_status": "generating",
    }
