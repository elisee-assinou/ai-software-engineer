from __future__ import annotations

from config.settings import (
    OLLAMA_BASE_URL,
    OLLAMA_CHAT_MODEL,
    ANTHROPIC_MODEL,
    DEFAULT_PROVIDER,
)


def create_llm(provider: str | None = None, model: str | None = None):
    provider = provider or DEFAULT_PROVIDER
    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=model or OLLAMA_CHAT_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0,
        )
    elif provider == "claude":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model or ANTHROPIC_MODEL,
            temperature=0,
        )
    else:
        raise ValueError(f"Unknown provider: {provider}")


def create_embeddings():
    from langchain_ollama import OllamaEmbeddings
    from config.settings import OLLAMA_EMBED_MODEL

    return OllamaEmbeddings(
        model=OLLAMA_EMBED_MODEL,
        base_url=OLLAMA_BASE_URL,
    )
