"""OpenAI chat and embedding wrappers."""

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def get_openai_chat_model(
    model: str | None = None,
    temperature: float = 0.2,
    streaming: bool = False,
) -> ChatOpenAI:
    """Return a configured ChatOpenAI instance.

    Args:
        model: Override the default model from settings.
        temperature: Sampling temperature (0 = deterministic).
        streaming: Enable token streaming.
    """
    return ChatOpenAI(
        api_key=settings.openai_api_key,
        model=model or settings.openai_model,
        temperature=temperature,
        streaming=streaming,
    )


def get_openai_embeddings(model: str | None = None) -> OpenAIEmbeddings:
    """Return a configured OpenAIEmbeddings instance."""
    return OpenAIEmbeddings(
        api_key=settings.openai_api_key,
        model=model or settings.openai_embedding_model,
    )
