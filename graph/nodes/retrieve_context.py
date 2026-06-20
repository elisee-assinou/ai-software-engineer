from __future__ import annotations
from pathlib import Path
from state.feature_state import FeatureState
from config.settings import AI_SYSTEM_PATH, CHROMA_PERSIST_DIR
from config.llm import create_embeddings
from rag.vector_store import RulesVectorStore
from rag.indexer import index_ai_system, needs_reindex
from rag.retriever import RulesRetriever
from tools.rag_tools import init_rag_tools

_retriever = None


def get_retriever() -> RulesRetriever:
    global _retriever
    if _retriever is None:
        embeddings = create_embeddings()
        store = RulesVectorStore(str(CHROMA_PERSIST_DIR), embeddings)
        if needs_reindex(Path(AI_SYSTEM_PATH), CHROMA_PERSIST_DIR):
            index_ai_system(Path(AI_SYSTEM_PATH), store, CHROMA_PERSIST_DIR)
        _retriever = RulesRetriever(store)
        init_rag_tools(_retriever)
    return _retriever


def retrieve_context_node(state: FeatureState) -> dict:
    retriever = get_retriever()
    stacks = state.get("detected_stacks", [])

    retrieved_rules = {}
    for stack in stacks:
        rules = retriever.retrieve_for_task(
            state["feature_description"], stack
        )
        if rules:
            retrieved_rules[stack] = rules

    architecture_context = retriever.retrieve_architecture_context()

    return {
        "retrieved_rules": retrieved_rules,
        "architecture_context": architecture_context,
    }
