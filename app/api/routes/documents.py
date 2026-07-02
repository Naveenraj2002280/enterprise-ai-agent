"""Document management endpoints."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes._deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.response import SuccessResponse
from app.schemas.upload import DocumentListResponse, DocumentResponse, DocumentUpdateRequest
from app.services.document_service import delete_document, get_document, list_documents

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get(
    "",
    response_model=SuccessResponse[DocumentListResponse],
    summary="List the current user's documents",
)
async def list_user_documents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[DocumentListResponse]:
    docs, total = await list_documents(db, str(current_user.id), page, page_size)
    return SuccessResponse(
        data=DocumentListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=[DocumentResponse.model_validate(d) for d in docs],
        )
    )


@router.get(
    "/{document_id}",
    response_model=SuccessResponse[DocumentResponse],
    summary="Get a single document",
)
async def get_single_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[DocumentResponse]:
    doc = await get_document(db, document_id, str(current_user.id))
    return SuccessResponse(data=DocumentResponse.model_validate(doc))


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a document and its vectors",
)
async def delete_single_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    await delete_document(db, document_id, str(current_user.id))
