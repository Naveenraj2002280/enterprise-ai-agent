"""Qdrant vector-database client and collection helpers."""

from qdrant_client import AsyncQdrantClient
from qdrant_client.http.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
)

from app.core.config import settings
from app.core.constants import EMBEDDING_DIMENSIONS
from app.core.logging import get_logger

logger = get_logger(__name__)

_client: AsyncQdrantClient | None = None


def get_qdrant_client() -> AsyncQdrantClient:
    """Return (or lazily create) the shared Qdrant client."""
    global _client
    if _client is None:
        _client = AsyncQdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )
    return _client


async def ensure_collection(
    collection_name: str | None = None,
    vector_size: int | None = None,
) -> None:
    """Create the Qdrant collection if it doesn't exist yet."""
    client = get_qdrant_client()
    name = collection_name or settings.qdrant_collection_name

    # Determine vector dimension from configured embedding model
    if vector_size is None:
        model_key = (
            settings.openai_embedding_model
            if settings.embedding_provider == "openai"
            else settings.local_embedding_model
        )
        vector_size = EMBEDDING_DIMENSIONS.get(model_key, 1536)

    existing = [c.name for c in (await client.get_collections()).collections]
    if name not in existing:
        await client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
        logger.info("Qdrant collection created", collection=name, vector_size=vector_size)
    else:
        logger.debug("Qdrant collection already exists", collection=name)


async def upsert_vectors(
    points: list[dict],
    collection_name: str | None = None,
) -> None:
    """Upsert a list of vector points into Qdrant.

    Each item in *points* must have keys: id, vector, payload.
    """
    client = get_qdrant_client()
    name = collection_name or settings.qdrant_collection_name

    structured = [
        PointStruct(id=p["id"], vector=p["vector"], payload=p.get("payload", {}))
        for p in points
    ]
    await client.upsert(collection_name=name, points=structured)
    logger.debug("Upserted vectors", count=len(structured), collection=name)


async def search_vectors(
    query_vector: list[float],
    top_k: int = 5,
    collection_name: str | None = None,
    filter_payload: dict | None = None,
) -> list[dict]:
    """Similarity search returning top-k results with payloads.

    Args:
        query_vector: The embedding to search against.
        top_k: Number of results to return.
        collection_name: Override the default collection.
        filter_payload: Optional key-value pairs to filter by payload fields.

    Returns:
        List of dicts with keys: id, score, payload.
    """
    client = get_qdrant_client()
    name = collection_name or settings.qdrant_collection_name

    query_filter = None
    if filter_payload:
        query_filter = Filter(
            must=[
                FieldCondition(key=k, match=MatchValue(value=v))
                for k, v in filter_payload.items()
            ]
        )

    results = await client.search(
        collection_name=name,
        query_vector=query_vector,
        limit=top_k,
        query_filter=query_filter,
        with_payload=True,
    )

    return [
        {"id": str(r.id), "score": r.score, "payload": r.payload}
        for r in results
    ]


async def delete_vectors_by_document(
    document_id: str,
    collection_name: str | None = None,
) -> None:
    """Delete all vectors associated with a document."""
    client = get_qdrant_client()
    name = collection_name or settings.qdrant_collection_name

    await client.delete(
        collection_name=name,
        points_selector=Filter(
            must=[FieldCondition(key="document_id", match=MatchValue(value=document_id))]
        ),
    )
    logger.info("Deleted vectors for document", document_id=document_id)


async def check_qdrant_health() -> bool:
    """Return True if Qdrant is reachable."""
    try:
        client = get_qdrant_client()
        await client.get_collections()
        return True
    except Exception as exc:
        logger.error("Qdrant health check failed", error=str(exc))
        return False
