from __future__ import annotations
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from state.feature_state import FeatureState
from config.settings import MAX_RETRIES
from graph.nodes.analyze_repo import analyze_repo_node
from graph.nodes.retrieve_context import retrieve_context_node
from graph.nodes.decompose import decompose_node
from graph.nodes.generate import generate_node
from graph.nodes.validate import validate_node
from graph.nodes.preview import preview_node
from graph.nodes.human_review import human_review_node
from graph.nodes.write import write_node


def _after_validation(state: FeatureState) -> str:
    if state.get("validation_passed", False):
        return "preview"
    elif state.get("retry_count", 0) < MAX_RETRIES:
        return "generate_code"
    else:
        return "preview"


def _after_review(state: FeatureState) -> str:
    status = state.get("execution_status", "")
    if status == "writing":
        return "write_files"
    elif status == "generating":
        return "generate_code"
    else:
        return END


def build_graph() -> StateGraph:
    graph = StateGraph(FeatureState)

    graph.add_node("analyze_repo", analyze_repo_node)
    graph.add_node("retrieve_context", retrieve_context_node)
    graph.add_node("decompose_feature", decompose_node)
    graph.add_node("generate_code", generate_node)
    graph.add_node("validate_code", validate_node)
    graph.add_node("preview", preview_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("write_files", write_node)

    graph.add_edge(START, "analyze_repo")
    graph.add_edge("analyze_repo", "retrieve_context")
    graph.add_edge("retrieve_context", "decompose_feature")
    graph.add_edge("decompose_feature", "generate_code")
    graph.add_edge("generate_code", "validate_code")
    graph.add_conditional_edges("validate_code", _after_validation)
    graph.add_edge("preview", "human_review")
    graph.add_conditional_edges("human_review", _after_review)
    graph.add_edge("write_files", END)

    return graph


def compile_graph():
    graph = build_graph()
    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer)
