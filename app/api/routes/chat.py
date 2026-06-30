"""Chat endpoints."""

import json

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes._deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatMessageResponse,
    ChatSessionResponse,
    SourceChunk,
)
from app.schemas.response import SuccessResponse
from app.services.chat_service import (
    get_session_with_messages,
    list_sessions,
    process_chat,
)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "",
    response_model=SuccessResponse[ChatResponse],
    status_code=status.HTTP_200_OK,
    summary="Send a message to the AI agent",
)
async def chat(
    payload: ChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[ChatResponse]:
    """Send a query to the RAG agent and receive a response.

    Optionally continue an existing session with `session_id` and scope
    retrieval to specific documents with `document_ids`.
    """
    result = await process_chat(
        db=db,
        user_id=str(current_user.id),
        query=payload.message,
        session_id=payload.session_id,
        document_ids=payload.document_ids if payload.document_ids else None,
    )

    assistant_msg = result["assistant_message"]
    sources_data = result.get("sources", [])

    sources = [SourceChunk(**s) for s in sources_data]

    message_response = ChatMessageResponse(
        id=str(assistant_msg.id),
        role=assistant_msg.role,
        content=assistant_msg.content,
        sources=sources,
        created_at=assistant_msg.created_at,
    )

    return SuccessResponse(
        data=ChatResponse(
            session_id=result["session_id"],
            message=message_response,
        )
    )


@router.get(
    "/sessions",
    response_model=SuccessResponse[list[ChatSessionResponse]],
    summary="List the current user's chat sessions",
)
async def list_chat_sessions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[list[ChatSessionResponse]]:
    sessions = await list_sessions(db, str(current_user.id), page, page_size)
    return SuccessResponse(
        data=[ChatSessionResponse.model_validate(s) for s in sessions]
    )


@router.get(
    "/sessions/{session_id}",
    response_model=SuccessResponse[ChatSessionResponse],
    summary="Get a chat session with its full message history",
)
async def get_chat_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SuccessResponse[ChatSessionResponse]:
    session = await get_session_with_messages(db, session_id, str(current_user.id))

    messages = []
    for msg in session.messages:
        sources = []
        if msg.sources:
            try:
                raw = json.loads(msg.sources)
                sources = [SourceChunk(**s) for s in raw]
            except Exception:
                pass
        messages.append(
            ChatMessageResponse(
                id=str(msg.id),
                role=msg.role,
                content=msg.content,
                sources=sources,
                created_at=msg.created_at,
            )
        )

    return SuccessResponse(
        data=ChatSessionResponse(
            id=str(session.id),
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at,
            messages=messages,
        )
    )
