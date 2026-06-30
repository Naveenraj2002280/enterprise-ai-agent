"""Vector-store retriever backed by Qdrant."""

from app.core.config import settings
from app.core.logging import get_logger
from app.db.qdrant import search_vectors
from app.rag.embeddings import embed_query

logger = get_logger(__name__)


async def retrieve(
    query: str,
    top_k: int | None = None,
    document_ids: list[str] | None = None,
) -> list[dict]:
    """Retrieve the most relevant chunks for *query* from Qdrant.

    Args:
        query: User's natural-language question.
        top_k: Number of chunks to retrieve.
        document_ids: Optional filter to scope retrieval to specific documents.

    Returns:
        List of result dicts with keys: id, score, payload.
        Payload includes: text, document_id, filename, chunk_index.
    """
    k = top_k or settings.top_k_retrieval

    # Build optional payload filter
    filter_payload: dict | None = None
    if document_ids and len(document_ids) == 1:
        # Qdrant simple equality filter for a single document
        filter_payload = {"document_id": document_ids[0]}

    query_vector = await embed_query(query)
    results = await search_vectors(query_vector, top_k=k, filter_payload=filter_payload)

    # Post-filter for multiple document_ids (Qdrant needs must_any for this)
    if document_ids and len(document_ids) > 1:
        results = [r for r in results if r["payload"].get("document_id") in document_ids]

    logger.debug("Retrieved chunks", count=len(results), query_preview=query[:80])
    return results
