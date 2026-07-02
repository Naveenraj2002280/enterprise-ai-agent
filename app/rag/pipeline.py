"""End-to-end RAG ingestion pipeline.

Usage:
    await ingest_document(document_id, file_path, filename)
"""

import uuid
from pathlib import Path

from app.core.logging import get_logger
from app.db.qdrant import ensure_collection, upsert_vectors
from app.rag.chunking import load_and_chunk
from app.rag.embeddings import embed_documents

logger = get_logger(__name__)


async def ingest_document(
    document_id: str,
    file_path: str | Path,
    filename: str,
    extra_metadata: dict | None = None,
) -> int:
    """Full RAG ingestion: chunk → embed → upsert into Qdrant.

    Args:
        document_id: UUID of the document record in PostgreSQL.
        file_path: Path to the raw file on disk.
        filename: Original filename (used in chunk metadata).
        extra_metadata: Additional fields to store in the Qdrant payload.

    Returns:
        Number of chunks ingested.
    """
    await ensure_collection()

    base_meta = {
        "document_id": document_id,
        "filename": filename,
        **(extra_metadata or {}),
    }

    # 1. Load and chunk
    logger.info("Chunking document", document_id=document_id, filename=filename)
    chunks = load_and_chunk(file_path, metadata=base_meta)

    if not chunks:
        logger.warning("No chunks produced", document_id=document_id)
        return 0

    # 2. Embed
    logger.info("Embedding chunks", count=len(chunks))
    embedded = await embed_documents(chunks)

    # 3. Upsert into Qdrant
    points = [
        {
            "id": str(uuid.uuid4()),
            "vector": vector,
            "payload": {
                **doc.metadata,
                "text": doc.page_content,
            },
        }
        for doc, vector in embedded
    ]

    await upsert_vectors(points)
    logger.info("Ingestion complete", document_id=document_id, chunks=len(points))
    return len(points)
