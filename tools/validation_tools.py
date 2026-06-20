from __future__ import annotations
import re
import json
from pathlib import Path
from langchain_core.tools import tool

DOMAIN_FORBIDDEN_IMPORTS: dict[str, list[str]] = {
    "expressjs": ["express", "mongoose", "bull", "redis", "ioredis", "socket.io"],
    "nestjs": ["@nestjs", "typeorm", "class-validator", "class-transformer"],
    "django": ["django", "rest_framework", "celery"],
    "fastapi": ["fastapi", "sqlalchemy", "pydantic", "alembic"],
    "flutter": ["flutter", "dio", "get_it", "hive", "go_router"],
    "frontend": ["react", "next", "axios", "fetch"],
    "nextjs": ["react", "next", "axios", "fetch"],
}


@tool
def check_file_length(content: str, max_lines: int = 150) -> str:
    """Check if file content exceeds the maximum line count."""
    lines = content.split("\n")
    count = len(lines)
    passed = count <= max_lines
    return json.dumps({
        "passed": passed,
        "line_count": count,
        "max_lines": max_lines,
        "message": f"{'OK' if passed else f'File has {count} lines, max is {max_lines}'}",
    })


@tool
def check_domain_imports(content: str, stack: str, file_path: str) -> str:
    """Check if a domain layer file contains forbidden framework imports."""
    if "/domain/" not in file_path:
        return json.dumps({"passed": True, "message": "Not a domain file, skip check"})

    forbidden = DOMAIN_FORBIDDEN_IMPORTS.get(stack, [])
    violations = []

    for i, line in enumerate(content.split("\n"), 1):
        stripped = line.strip()
        if not (stripped.startswith("import") or stripped.startswith("from") or "require(" in stripped):
            continue
        for pkg in forbidden:
            if pkg in line:
                violations.append({"line": i, "import": stripped, "forbidden_package": pkg})

    return json.dumps({
        "passed": len(violations) == 0,
        "violations": violations,
        "message": f"{'OK' if not violations else f'{len(violations)} forbidden imports found in domain'}",
    })


@tool
def check_naming_conventions(file_path: str, stack: str) -> str:
    """Check if a file follows the naming conventions for its stack."""
    name = Path(file_path).stem
    errors = []

    if stack in ("django", "fastapi"):
        if not re.match(r'^[a-z][a-z0-9_]*$', name):
            errors.append(f"Python files must use snake_case: {name}")
    elif stack == "flutter":
        if not re.match(r'^[a-z][a-z0-9_]*$', name):
            errors.append(f"Dart files must use snake_case: {name}")
    elif stack in ("expressjs", "nestjs", "nextjs", "frontend"):
        if "/domain/" in file_path or "/entities/" in file_path or "/value-objects/" in file_path:
            if not re.match(r'^[A-Z][a-zA-Z0-9]*$', name):
                errors.append(f"Entity/VO files must use PascalCase: {name}")

    return json.dumps({
        "passed": len(errors) == 0,
        "errors": errors,
    })
