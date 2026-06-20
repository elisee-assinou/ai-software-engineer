from __future__ import annotations

from pathlib import Path

from rag.vector_store import RulesVectorStore


class RulesRetriever:
    def __init__(self, store: RulesVectorStore, ai_system_path: Path):
        self._store = store
        self._ai_system_path = ai_system_path

    def retrieve_for_task(
        self,
        task_description: str,
        stack: str,
        layer: str | None = None,
    ) -> str:
        query = f"{task_description} {stack}"
        if layer:
            query += f" {layer}"
        query += " architecture rules"

        results = self._store.query(query=query, stack=stack, chunk_type="rule", k=5)

        if not results:
            results = self._store.query(query=query, k=5)

        sections = [r["content"] for r in results]
        return "\n\n---\n\n".join(sections)

    def retrieve_workflow(self, task_type: str, is_new: bool) -> str:
        workflow_map = {
            ("backend", True): "workflows/new-backend-workflow.md",
            ("backend", False): "workflows/existing-backend-workflow.md",
            ("frontend", True): "workflows/new-frontend-workflow.md",
            ("frontend", False): "workflows/existing-frontend-workflow.md",
            ("mobile", True): "workflows/new-backend-workflow.md",
            ("mobile", False): "workflows/existing-backend-workflow.md",
        }
        workflow_file = workflow_map.get((task_type, is_new))
        if not workflow_file:
            return ""

        path = self._ai_system_path / workflow_file
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    def retrieve_prompt(self, role: str) -> str:
        prompt_map = {
            "architect": "prompts/system-architect.md",
            "fullstack": "prompts/system-fullstack.md",
            "reviewer": "prompts/system-review.md",
        }
        prompt_file = prompt_map.get(role)
        if not prompt_file:
            return ""

        path = self._ai_system_path / prompt_file
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    def retrieve_architecture_context(self) -> str:
        path = self._ai_system_path / "architecture" / "context.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""
