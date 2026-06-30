"""Ollama (local LLM) chat and embedding wrappers."""

from langchain_community.chat_models import ChatOllama
from langchain_community.embeddings import OllamaEmbeddings

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_ollama_chat_model(
    model: str | None = None,
    temperature: float = 0.2,
) -> ChatOllama:
    """Return a configured ChatOllama instance.

    Args:
        model: Override the default Ollama model from settings.
        temperature: Sampling temperature.
    """
    return ChatOllama(
        base_url=settings.ollama_base_url,
        model=model or settings.ollama_model,
        temperature=temperature,
    )


def get_ollama_embeddings(model: str | None = None) -> OllamaEmbeddings:
    """Return OllamaEmbeddings pointed at the local Ollama server."""
    return OllamaEmbeddings(
        base_url=settings.ollama_base_url,
        model=model or settings.ollama_model,
    )
