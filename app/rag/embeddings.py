"""Embedding generation helpers."""

from langchain_core.documents import Document as LCDocument
from langchain_core.embeddings import Embeddings

from app.core.logging import get_logger
from app.llm.factory import get_embeddings

logger = get_logger(__name__)


async def embed_documents(
    documents: list[LCDocument],
    embeddings: Embeddings | None = None,
) -> list[tuple[LCDocument, list[float]]]:
    """Embed a list of LangChain Documents.

    Args:
        documents: Chunked documents to embed.
        embeddings: Embedding model; defaults to factory selection.

    Returns:
        List of (document, vector) pairs.
    """
    model = embeddings or get_embeddings()
    texts = [doc.page_content for doc in documents]

    logger.debug("Generating embeddings", count=len(texts))
    vectors = await model.aembed_documents(texts)

    return list(zip(documents, vectors))


async def embed_query(
    query: str,
    embeddings: Embeddings | None = None,
) -> list[float]:
    """Embed a single query string.

    Args:
        query: The user query to embed.
        embeddings: Embedding model; defaults to factory selection.

    Returns:
        Float vector.
    """
    model = embeddings or get_embeddings()
    return await model.aembed_query(query)
