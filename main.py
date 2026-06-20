from __future__ import annotations

import uuid
import typer
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

app = typer.Typer(
    name="aise",
    help="AI Software Engineer — generate features from a single sentence.",
)
console = Console()


@app.command()
def implement(
    description: str = typer.Argument(help="Feature description in one sentence"),
    repo: str = typer.Option(..., "--repo", "-r", help="Path to the target repository"),
    provider: str = typer.Option("claude", "--provider", "-p", help="LLM provider: claude or ollama"),
):
    """Decompose, generate, validate, and write a feature."""
    import os

    os.environ.setdefault("LLM_PROVIDER", provider)

    repo_path = Path(repo).expanduser().resolve()
    if not repo_path.exists():
        console.print(f"[red]Repository not found: {repo_path}[/red]")
        raise typer.Exit(1)

    console.print(Panel(
        f"[bold]Feature:[/bold] {description}\n"
        f"[bold]Repo:[/bold] {repo_path}\n"
        f"[bold]Provider:[/bold] {provider}",
        title="AI Software Engineer",
        border_style="cyan",
    ))

    from graph.feature_graph import compile_graph

    graph = compile_graph()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    initial_state = {
        "feature_description": description,
        "target_repo_path": str(repo_path),
        "detected_stacks": [],
        "repo_graph": None,
        "tasks": [],
        "retrieved_rules": {},
        "retrieved_workflows": {},
        "selected_prompt": "",
        "architecture_context": "",
        "generated_files": [],
        "validation_passed": False,
        "validation_summary": "",
        "retry_count": 0,
        "preview_approved": None,
        "user_feedback": None,
        "files_written": [],
        "execution_status": "pending",
        "error": None,
        "messages": [],
    }

    console.print("\n[dim]Starting pipeline...[/dim]\n")

    try:
        for event in graph.stream(initial_state, config=config, stream_mode="updates"):
            for node_name, updates in event.items():
                status = updates.get("execution_status", "")
                if status:
                    console.print(f"  [cyan]→[/cyan] {node_name}: {status}")

        state = graph.get_state(config)
        while state.next:
            console.print("\n[bold yellow]Action required:[/bold yellow]")
            action = typer.prompt(
                "Approve (a), Reject with feedback (r), or Cancel (c)?",
                default="a",
            )

            if action.lower() == "a":
                response = {"action": "approve"}
            elif action.lower() == "r":
                feedback = typer.prompt("Feedback")
                response = {"action": "reject", "feedback": feedback}
            else:
                response = {"action": "cancel"}

            for event in graph.stream(
                {"__interrupt_response__": response},
                config=config,
                stream_mode="updates",
            ):
                for node_name, updates in event.items():
                    status = updates.get("execution_status", "")
                    if status:
                        console.print(f"  [cyan]→[/cyan] {node_name}: {status}")

            state = graph.get_state(config)

        final_state = graph.get_state(config).values
        if final_state.get("execution_status") == "done":
            written = final_state.get("files_written", [])
            console.print(f"\n[bold green]Done! {len(written)} files written.[/bold green]")
        elif final_state.get("error"):
            console.print(f"\n[red]{final_state['error']}[/red]")

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        raise typer.Exit(1)


@app.command()
def index(
    force: bool = typer.Option(False, "--force", "-f", help="Force re-indexing even if no changes"),
):
    """Index (or re-index) the ai-system/ rules for RAG."""
    from config.settings import AI_SYSTEM_PATH, CHROMA_PERSIST_DIR
    from config.llm import create_embeddings
    from rag.vector_store import RulesVectorStore
    from rag.indexer import index_ai_system

    console.print("[dim]Indexing ai-system/ content...[/dim]")

    embeddings = create_embeddings()
    store = RulesVectorStore(str(CHROMA_PERSIST_DIR), embeddings)
    count = index_ai_system(Path(AI_SYSTEM_PATH), store, CHROMA_PERSIST_DIR, force=force)

    if count > 0:
        console.print(f"[green]Indexed {count} chunks from {AI_SYSTEM_PATH}[/green]")
    else:
        console.print("[dim]Index is up to date, no changes needed.[/dim]")


@app.command()
def status():
    """Check system status: Ollama, ChromaDB, API key, Graphify."""
    import shutil
    import os

    checks: list[tuple[str, str, str]] = []

    try:
        import ollama as ollama_client
        models = ollama_client.list()
        model_names = [m.model for m in models.models] if hasattr(models, "models") else []
        checks.append(("[green]✓[/green]", "Ollama", f"Running, {len(model_names)} models"))
    except Exception:
        checks.append(("[red]✗[/red]", "Ollama", "Not running"))

    from config.settings import CHROMA_PERSIST_DIR
    if CHROMA_PERSIST_DIR.exists() and any(CHROMA_PERSIST_DIR.iterdir()):
        checks.append(("[green]✓[/green]", "ChromaDB", f"Index at {CHROMA_PERSIST_DIR}"))
    else:
        checks.append(("[yellow]○[/yellow]", "ChromaDB", "Not indexed yet (run: aise index)"))

    key = os.getenv("ANTHROPIC_API_KEY", "")
    if key:
        checks.append(("[green]✓[/green]", "Claude API", f"Key set ({key[:8]}...)"))
    else:
        checks.append(("[yellow]○[/yellow]", "Claude API", "ANTHROPIC_API_KEY not set"))

    try:
        import graphify as _graphify
        version = getattr(_graphify, "__version__", "installed")
        checks.append(("[green]✓[/green]", "Graphify", f"Python package ({version})"))
    except ImportError:
        if shutil.which("graphify"):
            checks.append(("[green]✓[/green]", "Graphify", "CLI installed"))
        else:
            checks.append(("[yellow]○[/yellow]", "Graphify", "Not installed (optional)"))

    from config.settings import AI_SYSTEM_PATH
    if Path(AI_SYSTEM_PATH).exists():
        rule_count = len(list(Path(AI_SYSTEM_PATH).glob("rules/*.md")))
        checks.append(("[green]✓[/green]", "ai-system/", f"{rule_count} rule files at {AI_SYSTEM_PATH}"))
    else:
        checks.append(("[red]✗[/red]", "ai-system/", f"Not found at {AI_SYSTEM_PATH}"))

    from rich.table import Table
    table = Table(title="System Status")
    table.add_column("", width=3)
    table.add_column("Component")
    table.add_column("Status")
    for status_icon, component, info in checks:
        table.add_row(status_icon, component, info)

    console.print(table)


if __name__ == "__main__":
    app()
