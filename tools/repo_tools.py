from __future__ import annotations
import subprocess
import json
from pathlib import Path
from langchain_core.tools import tool
from context.loader import detect_stacks


@tool
def analyze_repo_structure(repo_path: str) -> str:
    """Analyze a repository structure using graphify. Returns module list, files, and dependency info."""
    root = Path(repo_path)
    if not root.exists():
        return json.dumps({"error": f"Repository not found: {repo_path}"})

    result: dict = {"stacks": detect_stacks(repo_path), "modules": [], "files": []}

    import sys
    python = sys.executable
    try:
        subprocess.run(
            [python, "-m", "graphify", "extract", str(root), "--no-viz"],
            capture_output=True, text=True, timeout=60, cwd=str(root),
        )
        graph_file = root / "graphify-out" / "graph.json"
        if graph_file.exists():
            graph_data = json.loads(graph_file.read_text())
            result["graph"] = graph_data
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
        pass

    for modules_dir in ["src/modules", "lib/modules", "app/modules", "modules"]:
        mp = root / modules_dir
        if mp.exists():
            result["modules"] = [d.name for d in mp.iterdir() if d.is_dir() and not d.name.startswith(".")]
            break

    return json.dumps(result, indent=2)


@tool
def detect_stack(repo_path: str) -> str:
    """Detect the technology stack of a repository by reading config files."""
    stacks = detect_stacks(repo_path)
    return json.dumps({"stacks": stacks})


@tool
def list_repo_modules(repo_path: str) -> str:
    """List existing bounded context modules in a repository."""
    root = Path(repo_path)
    for modules_dir in ["src/modules", "lib/modules", "app/modules", "modules"]:
        mp = root / modules_dir
        if mp.exists():
            modules = [d.name for d in mp.iterdir() if d.is_dir() and not d.name.startswith(".")]
            return json.dumps({"modules_dir": modules_dir, "modules": sorted(modules)})
    return json.dumps({"modules_dir": None, "modules": []})
