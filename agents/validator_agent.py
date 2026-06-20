from __future__ import annotations
import json
from state.feature_state import GeneratedFile
from config.settings import MAX_FILE_LINES, MAX_USECASE_LINES

DOMAIN_FORBIDDEN_IMPORTS: dict[str, list[str]] = {
    "expressjs": ["express", "mongoose", "bull", "redis", "ioredis", "socket.io"],
    "nestjs": ["@nestjs", "typeorm", "class-validator", "class-transformer"],
    "django": ["django", "rest_framework", "celery"],
    "fastapi": ["fastapi", "sqlalchemy", "pydantic", "alembic"],
    "flutter": ["flutter", "dio", "get_it", "hive", "go_router"],
    "frontend": ["react", "next", "axios", "fetch"],
    "nextjs": ["react", "next", "axios", "fetch"],
}


def validate_files(
    files: list[GeneratedFile],
    stack: str,
    llm=None,
    validator_prompt: str = "",
) -> tuple[list[GeneratedFile], bool, str]:
    """Validate generated files. Returns (updated_files, all_passed, summary)."""
    all_issues: list[str] = []
    updated_files: list[GeneratedFile] = []

    for gf in files:
        issues = _check_file(gf, stack)
        if issues:
            gf = {**gf, "validation_status": "failed", "validation_errors": issues}
        else:
            gf = {**gf, "validation_status": "passed", "validation_errors": []}
        updated_files.append(gf)
        all_issues.extend(issues)

    if llm and not all_issues:
        llm_issues = _llm_review(updated_files, stack, llm, validator_prompt)
        if llm_issues:
            all_issues.extend(
                issue.get("issue", str(issue)) for issue in llm_issues
            )
            for issue in llm_issues:
                for i, gf in enumerate(updated_files):
                    if gf["path"] == issue.get("file", ""):
                        updated_files[i] = {
                            **gf,
                            "validation_status": "failed",
                            "validation_errors": gf["validation_errors"]
                            + [issue.get("issue", "")],
                        }

    all_passed = len(all_issues) == 0
    summary_parts = []
    passed_count = sum(
        1 for f in updated_files if f["validation_status"] == "passed"
    )
    total = len(updated_files)
    summary_parts.append(f"{passed_count}/{total} files passed validation")
    if all_issues:
        summary_parts.append(f"{len(all_issues)} issues found:")
        for issue in all_issues[:5]:
            summary_parts.append(f"  - {issue}")

    return updated_files, all_passed, "\n".join(summary_parts)


def _check_file(gf: GeneratedFile, stack: str) -> list[str]:
    issues: list[str] = []
    content = gf["content"]
    path = gf["path"]
    lines = content.split("\n")

    max_lines = (
        MAX_USECASE_LINES
        if "use-case" in path or "use_case" in path
        else MAX_FILE_LINES
    )
    if len(lines) > max_lines:
        issues.append(f"{path}: {len(lines)} lines (max {max_lines})")

    if "/domain/" in path:
        forbidden = DOMAIN_FORBIDDEN_IMPORTS.get(stack, [])
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if not (
                stripped.startswith("import")
                or stripped.startswith("from")
                or "require(" in stripped
            ):
                continue
            for pkg in forbidden:
                if pkg in line:
                    issues.append(
                        f"{path}:{i} forbidden import '{pkg}' in domain layer"
                    )

    return issues


def _llm_review(
    files: list[GeneratedFile],
    stack: str,
    llm,
    validator_prompt: str,
) -> list[dict]:
    files_text = []
    for gf in files[:5]:
        files_text.append(f"### {gf['path']}\n```\n{gf['content']}\n```")

    prompt = (
        f"{validator_prompt}\n\n"
        f"Review these files for the {stack} stack:\n\n"
        f"{''.join(files_text)}\n\n"
        "Return a JSON array of issues found. Empty array [] if all files pass."
    )

    try:
        response = llm.invoke(prompt)
        text = response.content if hasattr(response, "content") else str(response)

        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        result = json.loads(text)
        return result if isinstance(result, list) else []
    except Exception:
        return []
