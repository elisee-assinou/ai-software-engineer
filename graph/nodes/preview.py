from __future__ import annotations
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from state.feature_state import FeatureState

console = Console()


def preview_node(state: FeatureState) -> dict:
    files = state.get("generated_files", [])
    feature = state.get("feature_description", "")

    console.print()
    console.print(Panel(f"[bold cyan]Feature: {feature}[/bold cyan]", expand=False))
    console.print()

    tasks_files: dict[str, list] = {}
    for gf in files:
        tid = gf.get("task_id", "unknown")
        tasks_files.setdefault(tid, []).append(gf)

    table = Table(title="Generated Files", show_lines=True)
    table.add_column("Status", width=6)
    table.add_column("File Path", style="cyan")
    table.add_column("Lines", justify="right")
    table.add_column("Layer", style="dim")

    for task_id, task_files in tasks_files.items():
        for gf in task_files:
            status = "[green]PASS[/green]" if gf["validation_status"] == "passed" else "[red]FAIL[/red]"
            lines = len(gf["content"].split("\n"))
            table.add_row(status, gf["path"], str(lines), gf["layer"])

    console.print(table)
    console.print()

    summary = state.get("validation_summary", "")
    if summary:
        color = "green" if state.get("validation_passed") else "yellow"
        console.print(Panel(f"[{color}]{summary}[/{color}]", title="Validation"))

    passed = sum(1 for f in files if f["validation_status"] == "passed")
    console.print(f"\n[bold]{passed}/{len(files)} files passed validation[/bold]\n")

    return {"execution_status": "previewing"}
