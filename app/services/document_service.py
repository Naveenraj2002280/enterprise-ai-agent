"""Document CRUD and processing service."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import DocumentStatus
from app.core.logging import get_logger
from app.db.qdrant import delete_vectors_by_document
from app.models.document import Document
from app.rag.pipeline import ingest_document
from app.storage.file_manager import handle_upload, remove_upload
from app.utils.exceptions import NotFoundException
from app.utils.helpers import guess_mime_type

logger = get_logger(__name__)


async def upload_document(
    db: AsyncSession,
    file_data: bytes,
    original_filename: str,
    user_id: str,
) -> Document:
    """Save the file, create a DB record, then trigger RAG ingestion.

    Args:
        db: Active async DB session.
        file_data: Raw file bytes.
        original_filename: Name from the HTTP upload.
        user_id: UUID string of the uploading user.

    Returns:
        Persisted Document ORM instance.
    """
    # Persist to disk
    upload_info = await handle_upload(file_data, original_filename, user_id)

    # Create DB record
    doc = Document(
        id=uuid.uuid4(),
        owner_id=uuid.UUID(user_id),
        filename=upload_info["safe_name"],
        original_filename=original_filename,
        file_path=upload_info["saved_path"],
        mime_type=guess_mime_type(original_filename),
        file_size=upload_info["file_size"],
        file_hash=upload_info["file_hash"],
        status=DocumentStatus.PENDING,
    )
    db.add(doc)
    await db.flush()

    # Kick off ingestion (in production you'd push this to a background worker)
    await _process_document(db, doc)

    logger.info("Document uploaded", document_id=str(doc.id), filename=doc.filename)
    return doc


async def _process_document(db: AsyncSession, doc: Document) -> None:
    """Chunk, embed, and upsert a document into Qdrant. Updates DB status."""
    try:
        doc.status = DocumentStatus.PROCESSING
        await db.flush()

        chunk_count = await ingest_document(
            document_id=str(doc.id),
            file_path=doc.file_path,
            filename=doc.original_filename,
        )

        doc.status = DocumentStatus.READY
        doc.chunk_count = chunk_count
    except Exception as exc:
        logger.error("Document processing failed", document_id=str(doc.id), error=str(exc))
        doc.status = DocumentStatus.FAILED
        doc.error_message = str(exc)

    await db.flush()


async def get_document(db: AsyncSession, document_id: str, user_id: str) -> Document:
    """Fetch a document by ID, scoped to the requesting user."""
    result = await db.execute(
        select(Document).where(
            Document.id == uuid.UUID(document_id),
            Document.owner_id == uuid.UUID(user_id),
        )
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundException("Document")
    return doc


async def list_documents(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Document], int]:
    """Return paginated documents for a user.

    Returns:
        Tuple of (documents list, total count).
    """
    offset = (page - 1) * page_size

    total_result = await db.execute(
        select(Document).where(Document.owner_id == uuid.UUID(user_id))
    )
    all_docs = total_result.scalars().all()
    total = len(all_docs)

    result = await db.execute(
        select(Document)
        .where(Document.owner_id == uuid.UUID(user_id))
        .order_by(Document.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    docs = list(result.scalars().all())
    return docs, total


async def delete_document(db: AsyncSession, document_id: str, user_id: str) -> None:
    """Delete a document record, its vectors, and its file from disk."""
    doc = await get_document(db, document_id, user_id)

    # Remove vectors from Qdrant
    await delete_vectors_by_document(document_id)

    # Remove file from disk
    await remove_upload(doc.file_path)

    # Remove DB record
    await db.delete(doc)
    await db.flush()
    logger.info("Document deleted", document_id=document_id)
