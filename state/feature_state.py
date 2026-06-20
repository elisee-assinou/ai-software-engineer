from __future__ import annotations

from typing import TypedDict, Optional, Literal, Annotated

from langgraph.graph import add_messages


class TaskItem(TypedDict):
    id: str
    type: Literal["backend", "frontend", "test", "mobile"]
    title: str
    description: str
    stack: str
    module: str
    layer: str
    is_new_feature: bool
    dependencies: list[str]


class GeneratedFile(TypedDict):
    path: str
    content: str
    task_id: str
    layer: str
    validation_status: Literal["pending", "passed", "failed"]
    validation_errors: list[str]


class FeatureState(TypedDict, total=False):
    feature_description: str
    target_repo_path: str
    detected_stacks: list[str]
    repo_graph: Optional[dict]
    tasks: list[TaskItem]
    retrieved_rules: dict[str, str]
    retrieved_workflows: dict[str, str]
    selected_prompt: str
    architecture_context: str
    generated_files: list[GeneratedFile]
    validation_passed: bool
    validation_summary: str
    retry_count: int
    preview_approved: Optional[bool]
    user_feedback: Optional[str]
    files_written: list[str]
    execution_status: Literal[
        "pending",
        "decomposing",
        "generating",
        "validating",
        "previewing",
        "writing",
        "done",
        "failed",
    ]
    error: Optional[str]
    messages: Annotated[list, add_messages]
