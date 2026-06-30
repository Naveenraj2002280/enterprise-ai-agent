"""LLM and embedding factory — selects provider based on settings."""

from functools import lru_cache
from typing import Union

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel

from app.core.config import settings
from app.core.constants import EmbeddingProvider, LLMProvider
from app.core.logging import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=4)
def get_chat_model(
    provider: str | None = None,
    temperature: float = 0.2,
    streaming: bool = False,
) -> BaseChatModel:
    """Return a chat model for the configured (or specified) provider.

    Args:
        provider: "openai" | "ollama". Falls back to settings.llm_provider.
        temperature: Sampling temperature.
        streaming: Enable token-level streaming.
    """
    resolved = provider or settings.llm_provider

    if resolved == LLMProvider.OPENAI:
        from app.llm.openai import get_openai_chat_model
        logger.info("Using OpenAI chat model", model=settings.openai_model)
        return get_openai_chat_model(temperature=temperature, streaming=streaming)

    if resolved == LLMProvider.OLLAMA:
        from app.llm.ollama import get_ollama_chat_model
        logger.info("Using Ollama chat model", model=settings.ollama_model)
        return get_ollama_chat_model(temperature=temperature)

    raise ValueError(f"Unknown LLM provider: {resolved!r}. Choose 'openai' or 'ollama'.")


@lru_cache(maxsize=2)
def get_embeddings(provider: str | None = None) -> Embeddings:
    """Return an embeddings model for the configured (or specified) provider.

    Args:
        provider: "openai" | "local". Falls back to settings.embedding_provider.
    """
    resolved = provider or settings.embedding_provider

    if resolved == EmbeddingProvider.OPENAI:
        from app.llm.openai import get_openai_embeddings
        logger.info("Using OpenAI embeddings", model=settings.openai_embedding_model)
        return get_openai_embeddings()

    if resolved == EmbeddingProvider.LOCAL:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        logger.info("Using local HuggingFace embeddings", model=settings.local_embedding_model)
        return HuggingFaceEmbeddings(model_name=settings.local_embedding_model)

    raise ValueError(f"Unknown embedding provider: {resolved!r}. Choose 'openai' or 'local'.")
