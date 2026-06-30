"""Service layer for embedding operations (wraps rag/embeddings)."""

from app.core.logging import get_logger
from app.rag.embeddings import embed_query as _embed_query

logger = get_logger(__name__)


async def get_query_embedding(query: str) -> list[float]:
    """Embed a single user query string.

    Args:
        query: Natural-language query text.

    Returns:
        Float embedding vector.
    """
    logger.debug("Embedding query", query_preview=query[:80])
    return await _embed_query(query)
