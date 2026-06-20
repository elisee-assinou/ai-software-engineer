from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class Chunk:
    content: str
    metadata: dict[str, str]


_STACK_MAP = {
    "expressjs": "expressjs",
    "nestJs": "nestjs",
    "django": "django",
    "python-fastapi": "fastapi",
    "frontend": "frontend",
    "flutter": "flutter",
    "nextjs": "nextjs",
    "tailwind-tokens": "frontend",
    "assistant-safe-mode": "general",
}

MAX_CHUNK_CHARS = 3200


def detect_stack(filename: str) -> str:
    stem = Path(filename).stem
    return _STACK_MAP.get(stem, "general")


def detect_chunk_type(filepath: str) -> str:
    if "/rules/" in filepath:
        return "rule"
    elif "/workflows/" in filepath:
        return "workflow"
    elif "/prompts/" in filepath:
        return "prompt"
    elif "/architecture/" in filepath:
        return "context"
    return "general"


def chunk_markdown(content: str, filepath: str) -> list[Chunk]:
    stack = detect_stack(Path(filepath).name)
    chunk_type = detect_chunk_type(filepath)
    source_file = Path(filepath).name

    sections = re.split(r"\n(?=## )", content)
    chunks: list[Chunk] = []

    for section in sections:
        section = section.strip()
        if not section:
            continue

        title_match = re.match(r"^##\s+(.+)", section)
        section_title = title_match.group(1) if title_match else "intro"

        if len(section) <= MAX_CHUNK_CHARS:
            chunks.append(
                Chunk(
                    content=section,
                    metadata={
                        "source_file": source_file,
                        "stack": stack,
                        "section_title": section_title,
                        "chunk_type": chunk_type,
                    },
                )
            )
        else:
            _split_large_section(
                section, section_title, source_file, stack, chunk_type, chunks
            )

    return chunks


def _split_large_section(
    section: str,
    section_title: str,
    source_file: str,
    stack: str,
    chunk_type: str,
    chunks: list[Chunk],
) -> None:
    sub_sections = re.split(r"\n(?=### )", section)
    for sub in sub_sections:
        sub = sub.strip()
        if not sub:
            continue

        sub_title_match = re.match(r"^###\s+(.+)", sub)
        sub_title = (
            f"{section_title} > {sub_title_match.group(1)}"
            if sub_title_match
            else section_title
        )

        if len(sub) <= MAX_CHUNK_CHARS:
            chunks.append(
                Chunk(
                    content=sub,
                    metadata={
                        "source_file": source_file,
                        "stack": stack,
                        "section_title": sub_title,
                        "chunk_type": chunk_type,
                    },
                )
            )
        else:
            _split_by_paragraph(sub, sub_title, source_file, stack, chunk_type, chunks)


def _split_by_paragraph(
    text: str,
    title: str,
    source_file: str,
    stack: str,
    chunk_type: str,
    chunks: list[Chunk],
) -> None:
    paragraphs = text.split("\n\n")
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 > MAX_CHUNK_CHARS and current:
            chunks.append(
                Chunk(
                    content=current.strip(),
                    metadata={
                        "source_file": source_file,
                        "stack": stack,
                        "section_title": title,
                        "chunk_type": chunk_type,
                    },
                )
            )
            current = para
        else:
            current = current + "\n\n" + para if current else para

    if current.strip():
        chunks.append(
            Chunk(
                content=current.strip(),
                metadata={
                    "source_file": source_file,
                    "stack": stack,
                    "section_title": title,
                    "chunk_type": chunk_type,
                },
            )
        )
