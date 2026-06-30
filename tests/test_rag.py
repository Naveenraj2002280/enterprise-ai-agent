"""Tests for RAG pipeline utilities (unit-level, no external services)."""

import pytest

from app.rag.chunking import chunk_text
from app.rag.reranker import rerank


def test_chunk_text_basic():
    text = "Hello world. " * 200  # ~2600 chars
    chunks = chunk_text(text, metadata={"document_id": "test-123"})
    assert len(chunks) > 1
    for i, chunk in enumerate(chunks):
        assert chunk.metadata["chunk_index"] == i
        assert chunk.metadata["document_id"] == "test-123"
        assert len(chunk.page_content) > 0


def test_chunk_text_small_doc():
    text = "Short document."
    chunks = chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0].page_content == text


def test_chunk_text_empty():
    chunks = chunk_text("")
    assert len(chunks) == 0


def test_rerank_empty_chunks():
    result = rerank("some query", [])
    assert result == []


def test_rerank_fallback_sorting():
    chunks = [
        {"payload": {"text": "low relevance"}, "score": 0.3},
        {"payload": {"text": "high relevance"}, "score": 0.9},
        {"payload": {"text": "medium relevance"}, "score": 0.6},
    ]
    # Cross-encoder may not be installed in CI; always test fallback path
    result = rerank("query", chunks, top_k=2)
    assert len(result) == 2
    # First result should have highest score (0.9)
    assert result[0]["score"] == 0.9


def test_rerank_respects_top_k():
    chunks = [{"payload": {"text": f"chunk {i}"}, "score": float(i)} for i in range(10)]
    result = rerank("query", chunks, top_k=3)
    assert len(result) == 3
