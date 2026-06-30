"""Re-embed all READY documents (useful after changing the embedding model).

Usage:
    python -m scripts.create_embeddings
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select

from app.core.constants import DocumentStatus
from app.db.postgres import create_tables
from app.db.qdrant import ensure_collection, delete_vectors_by_document
from app.db.session import AsyncSessionLocal
from app.models.document import Document
from app.rag.pipeline import ingest_document


async def reembed_all() -> None:
    await create_tables()
    await ensure_collection()

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Document).where(Document.status == DocumentStatus.READY)
        )
        docs = result.scalars().all()
        print(f"Re-embedding {len(docs)} documents...")

        for doc in docs:
            try:
                print(f"  {doc.filename} ...", end="", flush=True)
                await delete_vectors_by_document(str(doc.id))
                chunk_count = await ingest_document(
                    document_id=str(doc.id),
                    file_path=doc.file_path,
                    filename=doc.original_filename,
                )
                doc.chunk_count = chunk_count
                await db.flush()
                print(f" ✓ ({chunk_count} chunks)")
            except Exception as exc:
                print(f" ✗ Error: {exc}")

        await db.commit()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(reembed_all())
