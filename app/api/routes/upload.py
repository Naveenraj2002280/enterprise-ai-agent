"""File upload endpoint."""

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes._deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.response import SuccessResponse
from app.schemas.upload import UploadResponse
from app.services.document_service import upload_document
from app.utils.validators import validate_upload

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post(
    "",
    response_model=SuccessResponse[UploadResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Upload a document for RAG ingestion",
)
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[UploadResponse]:
    """Upload a PDF, DOCX, TXT, or MD file.

    The document is immediately chunked, embedded, and stored in Qdrant.
    """
    file_data = await file.read()

    # Validate before creating DB record
    ok, error = validate_upload(file.filename or "upload", len(file_data))
    if not ok:
        from fastapi import HTTPException
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=error)

    doc = await upload_document(
        db=db,
        file_data=file_data,
        original_filename=file.filename or "upload",
        user_id=str(current_user.id),
    )

    return SuccessResponse(
        data=UploadResponse(
            document_id=str(doc.id),
            filename=doc.filename,
            status=doc.status,
            file_size=doc.file_size,
        ),
        message="Document uploaded and processed",
    )
