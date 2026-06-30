"""Pydantic schemas for chat endpoints."""

from datetime import datetime

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4096)
    session_id: str | None = Field(default=None, description="Continue an existing session")
    document_ids: list[str] = Field(
        default_factory=list,
        description="Scope retrieval to specific documents",
    )
    stream: bool = Field(default=False, description="Stream the response via SSE")


class SourceChunk(BaseModel):
    document_id: str
    filename: str
    chunk_index: int
    content: str
    score: float


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    sources: list[SourceChunk] = []
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatSessionResponse(BaseModel):
    id: str
    title: str | None
    created_at: datetime
    updated_at: datetime
    messages: list[ChatMessageResponse] = []

    model_config = {"from_attributes": True}


class ChatResponse(BaseModel):
    session_id: str
    message: ChatMessageResponse
