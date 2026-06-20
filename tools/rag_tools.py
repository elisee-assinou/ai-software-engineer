from __future__ import annotations
import json
from langchain_core.tools import tool

_retriever = None


def init_rag_tools(retriever):
    global _retriever
    _retriever = retriever


@tool
def query_rules(query: str, stack: str = "general") -> str:
    """Query the architecture rules for relevant sections. Returns matching rule chunks."""
    if _retriever is None:
        return json.dumps({"error": "RAG not initialized"})
    result = _retriever.retrieve_for_task(query, stack)
    return result if result else "No matching rules found."


@tool
def load_workflow(task_type: str, is_new: bool = True) -> str:
    """Load the complete workflow file for a task type (backend/frontend) and situation (new/existing)."""
    if _retriever is None:
        return json.dumps({"error": "RAG not initialized"})
    return _retriever.retrieve_workflow(task_type, is_new) or "No matching workflow found."
