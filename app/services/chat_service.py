"""Chat session and message service."""

import json
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.agents.graph import run_agent
from app.core.constants import ChatRole
from app.core.logging import get_logger
from app.models.chat import ChatMessage, ChatSession
from app.utils.exceptions import NotFoundException

logger = get_logger(__name__)


async def get_or_create_session(
    db: AsyncSession,
    user_id: str,
    session_id: str | None = None,
) -> ChatSession:
    """Return an existing chat session or create a new one."""
    if session_id:
        result = await db.execute(
            select(ChatSession)
            .options(selectinload(ChatSession.messages))
            .where(
                ChatSession.id == uuid.UUID(session_id),
                ChatSession.user_id == uuid.UUID(user_id),
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise NotFoundException("Chat session")
        return session

    session = ChatSession(
        id=uuid.uuid4(),
        user_id=uuid.UUID(user_id),
    )
    db.add(session)
    await db.flush()
    logger.debug("New chat session created", session_id=str(session.id))
    return session


def _build_history(messages: list[ChatMessage]) -> list[tuple[str, str]]:
    """Convert ORM messages to (role, content) tuples for the agent."""
    history = []
    for msg in messages:
        role = "user" if msg.role == ChatRole.USER else "assistant"
        history.append((role, msg.content))
    return history


async def process_chat(
    db: AsyncSession,
    user_id: str,
    query: str,
    session_id: str | None = None,
    document_ids: list[str] | None = None,
) -> dict:
    """Run the agent and persist the exchange.

    Returns:
        Dict with keys: session_id, assistant_message (ChatMessage ORM).
    """
    session = await get_or_create_session(db, user_id, session_id)

    # Build history from existing messages
    history = _build_history(session.messages or [])

    # Persist user message
    user_msg = ChatMessage(
        id=uuid.uuid4(),
        session_id=session.id,
        role=ChatRole.USER,
        content=query,
    )
    db.add(user_msg)
    await db.flush()

    # Run LangGraph agent
    agent_result = await run_agent(
        query=query,
        chat_history=history,
        document_ids=document_ids,
    )

    response_text = agent_result.get("response", "")
    reranked_chunks = agent_result.get("reranked_chunks", [])

    # Serialize source chunks
    sources_payload = [
        {
            "document_id": c.get("payload", {}).get("document_id", ""),
            "filename": c.get("payload", {}).get("filename", ""),
            "chunk_index": c.get("payload", {}).get("chunk_index", 0),
            "content": c.get("payload", {}).get("text", "")[:300],
            "score": round(c.get("score", 0.0), 4),
        }
        for c in reranked_chunks
    ]

    # Persist assistant message
    assistant_msg = ChatMessage(
        id=uuid.uuid4(),
        session_id=session.id,
        role=ChatRole.ASSISTANT,
        content=response_text,
        sources=json.dumps(sources_payload) if sources_payload else None,
    )
    db.add(assistant_msg)

    # Auto-generate session title from first user message
    if not session.title:
        session.title = query[:100]

    await db.flush()

    logger.info(
        "Chat processed",
        session_id=str(session.id),
        chunks_used=len(reranked_chunks),
    )

    return {
        "session_id": str(session.id),
        "assistant_message": assistant_msg,
        "sources": sources_payload,
    }


async def list_sessions(
    db: AsyncSession,
    user_id: str,
    page: int = 1,
    page_size: int = 20,
) -> list[ChatSession]:
    """List a user's chat sessions, newest first."""
    offset = (page - 1) * page_size
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == uuid.UUID(user_id))
        .order_by(ChatSession.updated_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    return list(result.scalars().all())


async def get_session_with_messages(
    db: AsyncSession,
    session_id: str,
    user_id: str,
) -> ChatSession:
    """Fetch a session with all messages loaded."""
    result = await db.execute(
        select(ChatSession)
        .options(selectinload(ChatSession.messages))
        .where(
            ChatSession.id == uuid.UUID(session_id),
            ChatSession.user_id == uuid.UUID(user_id),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundException("Chat session")
    return session
