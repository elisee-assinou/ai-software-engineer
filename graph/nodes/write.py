from __future__ import annotations
from pathlib import Path
from rich.console import Console
from state.feature_state import FeatureState

console = Console()


def write_node(state: FeatureState) -> dict:
    repo_path = state["target_repo_path"]
    files = state.get("generated_files", [])
    written = []

    for gf in files:
        if gf["validation_status"] == "failed":
            continue

        full_path = Path(repo_path) / gf["path"]
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(gf["content"], encoding="utf-8")
        written.append(gf["path"])
        console.print(f"  [green]✓[/green] {gf['path']}")

    console.print(f"\n[bold green]{len(written)} files written to {repo_path}[/bold green]\n")

    return {
        "files_written": written,
        "execution_status": "done",
    }
