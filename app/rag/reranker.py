"""Cross-encoder re-ranking of retrieved chunks.

Falls back to score-based sorting when the cross-encoder model is unavailable.
"""

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def rerank(
    query: str,
    chunks: list[dict],
    top_k: int | None = None,
) -> list[dict]:
    """Re-rank *chunks* by relevance to *query* using a cross-encoder.

    Tries to use ``sentence-transformers`` cross-encoder. If unavailable,
    falls back to ordering by the original Qdrant similarity score.

    Args:
        query: The original user query.
        chunks: List of chunk dicts from the retriever (must have 'payload').
        top_k: How many top chunks to keep after re-ranking.

    Returns:
        Re-ranked (and trimmed) list of chunk dicts.
    """
    k = top_k or settings.reranker_top_k

    if not chunks:
        return chunks

    try:
        from sentence_transformers import CrossEncoder

        model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        texts = [c["payload"].get("text", "") for c in chunks]
        pairs = [[query, t] for t in texts]
        scores = model.predict(pairs)

        ranked = sorted(
            zip(chunks, scores),
            key=lambda x: x[1],
            reverse=True,
        )
        result = [c for c, _ in ranked[:k]]
        logger.debug("Cross-encoder reranked", input=len(chunks), output=len(result))
        return result

    except ImportError:
        logger.warning("sentence-transformers not available, falling back to score sort")
    except Exception as exc:
        logger.warning("Reranker failed, falling back", error=str(exc))

    # Fallback: sort by vector-similarity score
    sorted_chunks = sorted(chunks, key=lambda c: c.get("score", 0), reverse=True)
    return sorted_chunks[:k]
