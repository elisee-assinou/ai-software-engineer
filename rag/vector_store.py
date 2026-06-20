from __future__ import annotations

from pathlib import Path

from langchain_chroma import Chroma

from rag.chunking import Chunk


class RulesVectorStore:
    def __init__(self, persist_dir: str, embedding_function):
        self._persist_dir = persist_dir
        self._embedding_function = embedding_function
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self._store = Chroma(
            collection_name="ai_system_rules",
            persist_directory=persist_dir,
            embedding_function=embedding_function,
        )

    def add_chunks(self, chunks: list[Chunk]) -> None:
        if not chunks:
            return
        self._store.add_texts(
            texts=[c.content for c in chunks],
            metadatas=[c.metadata for c in chunks],
        )

    def query(
        self,
        query: str,
        stack: str | None = None,
        chunk_type: str | None = None,
        k: int = 5,
    ) -> list[dict]:
        conditions: list[dict] = []
        if stack:
            conditions.append({"stack": stack})
        if chunk_type:
            conditions.append({"chunk_type": chunk_type})

        where_filter: dict | None = None
        if len(conditions) > 1:
            where_filter = {"$and": conditions}
        elif len(conditions) == 1:
            where_filter = conditions[0]

        results = self._store.similarity_search(
            query,
            k=k,
            filter=where_filter,
        )
        return [
            {"content": doc.page_content, "metadata": doc.metadata}
            for doc in results
        ]

    def clear(self) -> None:
        self._store.delete_collection()
        self._store = Chroma(
            collection_name="ai_system_rules",
            persist_directory=self._persist_dir,
            embedding_function=self._embedding_function,
        )

    @property
    def count(self) -> int:
        return len(self._store.get()["ids"])
