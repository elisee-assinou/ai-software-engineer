from __future__ import annotations
from langgraph.types import interrupt
from state.feature_state import FeatureState


def human_review_node(state: FeatureState) -> dict:
    files_count = len(state.get("generated_files", []))
    validation_passed = state.get("validation_passed", False)

    response = interrupt({
        "type": "approval",
        "message": f"Review {files_count} generated files. Approve, reject with feedback, or cancel?",
        "validation_passed": validation_passed,
    })

    action = response.get("action", "cancel") if isinstance(response, dict) else str(response)

    if action == "approve":
        return {"preview_approved": True, "execution_status": "writing"}
    elif action == "reject":
        feedback = response.get("feedback", "") if isinstance(response, dict) else ""
        return {
            "preview_approved": False,
            "user_feedback": feedback,
            "retry_count": 0,
            "generated_files": [],
            "execution_status": "generating",
        }
    else:
        return {"execution_status": "failed", "error": "Cancelled by user"}
