from pathlib import Path
from langchain_core.tools import tool


@tool
def read_project_file(file_path: str) -> str:
    """
    Lit le contenu d'un fichier du projet.

    Utilise cet outil quand tu as besoin
    d'analyser un fichier source.
    """

    path = Path(file_path)

    if not path.exists():
        return f"Le fichier {file_path} n'existe pas."

    return path.read_text(encoding="utf-8")