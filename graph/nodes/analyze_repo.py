from __future__ import annotations
import json
from state.feature_state import FeatureState
from context.loader import detect_stacks
from tools.repo_tools import analyze_repo_structure


def analyze_repo_node(state: FeatureState) -> dict:
    repo_path = state["target_repo_path"]
    stacks = detect_stacks(repo_path)

    repo_graph = None
    try:
        result = analyze_repo_structure.invoke({"repo_path": repo_path})
        repo_graph = json.loads(result) if isinstance(result, str) else result
    except Exception:
        pass

    return {
        "detected_stacks": stacks,
        "repo_graph": repo_graph,
        "execution_status": "decomposing",
    }
