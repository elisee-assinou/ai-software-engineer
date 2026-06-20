from __future__ import annotations
from rag.retriever import RulesRetriever


class PromptBuilder:
    def __init__(self, retriever: RulesRetriever):
        self._retriever = retriever

    def build_supervisor_prompt(self) -> str:
        arch_prompt = self._retriever.retrieve_prompt("supervisor")
        context = self._retriever.retrieve_architecture_context()
        parts = ["You are a senior software architect decomposing features into tasks."]
        if arch_prompt:
            parts.append(f"## System Prompt\n{arch_prompt}")
        if context:
            parts.append(f"## Architecture Context\n{context}")
        parts.append(self._decomposition_instructions())
        return "\n\n".join(parts)

    def build_generator_prompt(
        self,
        task_description: str,
        stack: str,
        layer: str,
        task_type: str,
        is_new: bool,
    ) -> str:
        base_prompt = self._retriever.retrieve_prompt("generator")
        rules = self._retriever.retrieve_for_task(task_description, stack, layer)
        workflow = self._retriever.retrieve_workflow(task_type, is_new)

        parts = [f"You are a senior {stack} developer generating production code."]
        if base_prompt:
            parts.append(f"## System Prompt\n{base_prompt}")
        if rules:
            parts.append(f"## Architecture Rules ({stack})\n{rules}")
        if workflow:
            parts.append(f"## Workflow\n{workflow}")
        parts.append(self._generation_instructions())
        return "\n\n".join(parts)

    def build_validator_prompt(self, stack: str) -> str:
        review_prompt = self._retriever.retrieve_prompt("validator")
        rules = self._retriever.retrieve_for_task("validation architecture review", stack)

        parts = ["You are a senior code reviewer validating architectural compliance."]
        if review_prompt:
            parts.append(f"## Review Prompt\n{review_prompt}")
        if rules:
            parts.append(f"## Rules to Validate Against\n{rules}")
        parts.append(self._validation_instructions())
        return "\n\n".join(parts)

    def build_test_prompt(self, stack: str) -> str:
        rules = self._retriever.retrieve_for_task("testing unit test integration", stack)
        parts = ["You are a senior test engineer writing comprehensive tests."]
        if rules:
            parts.append(f"## Architecture Rules\n{rules}")
        parts.append(self._test_instructions())
        return "\n\n".join(parts)

    @staticmethod
    def _decomposition_instructions() -> str:
        return """## Instructions
Decompose the feature into a list of tasks. Each task must specify:
- id: unique identifier (e.g. "task-1")
- type: "backend", "frontend", "mobile", or "test"
- title: short title
- description: what the task does
- stack: the technology stack
- module: the bounded context / module name
- layer: "domain", "application", "infrastructure", or "presentation"
- is_new_feature: true if creating a new module, false if modifying existing
- dependencies: list of task IDs this depends on

Return ONLY a JSON array of task objects. No other text."""

    @staticmethod
    def _generation_instructions() -> str:
        return """## Instructions
Generate production-ready code files for this task.
For EACH file, output a JSON object with:
- path: relative path from repo root
- content: the complete file content

Rules:
- Files must be under 150 lines
- Domain layer must be pure (no framework imports)
- Use Result pattern, never throw
- Use factory methods on entities
- Mappers are mandatory between layers
- Follow the architecture rules strictly

Return ONLY a JSON array of file objects. No other text."""

    @staticmethod
    def _validation_instructions() -> str:
        return """## Instructions
Review each generated file for architectural compliance.
Check:
1. File length (max 150 lines, use cases max 60)
2. Domain purity (no framework imports in domain/)
3. Layer boundaries respected
4. Naming conventions per stack
5. Result pattern usage (no throws in use cases)
6. Mapper presence between layers

For each issue found, return a JSON object:
- file: the file path
- line: approximate line number
- issue: description
- severity: "critical" or "warning"
- rule: the violated rule

Return ONLY a JSON array. Empty array if all passes."""

    @staticmethod
    def _test_instructions() -> str:
        return """## Instructions
Generate test files for the provided code.
- Unit tests for domain entities and value objects
- Unit tests for use cases (mock repositories)
- Integration tests for infrastructure if applicable

Return ONLY a JSON array of file objects with path and content."""
