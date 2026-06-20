from __future__ import annotations
import json
from pathlib import Path

PACKAGE_JSON_STACKS = {
    "express": "expressjs",
    "@nestjs/core": "nestjs",
    "next": "nextjs",
}

PYTHON_STACKS = {
    "django": "django",
    "fastapi": "fastapi",
    "Django": "django",
    "FastAPI": "fastapi",
}


def detect_stacks(repo_path: str) -> list[str]:
    root = Path(repo_path)
    stacks = []

    pkg = root / "package.json"
    if pkg.exists():
        try:
            data = json.loads(pkg.read_text())
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            for key, stack in PACKAGE_JSON_STACKS.items():
                if key in deps:
                    stacks.append(stack)
                    break
        except (json.JSONDecodeError, KeyError):
            pass

    for req_file in ["requirements.txt", "Pipfile"]:
        req = root / req_file
        if req.exists():
            content = req.read_text().lower()
            for key, stack in PYTHON_STACKS.items():
                if key.lower() in content:
                    stacks.append(stack)
                    break

    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        content = pyproject.read_text().lower()
        for key, stack in PYTHON_STACKS.items():
            if key.lower() in content and stack not in stacks:
                stacks.append(stack)
                break

    pubspec = root / "pubspec.yaml"
    if pubspec.exists():
        stacks.append("flutter")

    return stacks if stacks else ["frontend"]


def detect_is_new_module(repo_path: str, module_name: str) -> bool:
    root = Path(repo_path)
    for modules_dir in ["src/modules", "lib/modules", "app/modules", "modules"]:
        module_path = root / modules_dir / module_name
        if module_path.exists() and (module_path / "domain").exists():
            return False
    return True
