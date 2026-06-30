"""Tests for chat endpoints."""

import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient

BASE_AUTH = "/api/v1/auth"
BASE_CHAT = "/api/v1/chat"


async def _get_token(client: AsyncClient, suffix: str = "chat") -> str:
    """Register a user and return their access token."""
    username = f"chatuser_{suffix}"
    await client.post(
        f"{BASE_AUTH}/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "Test1234!",
        },
    )
    resp = await client.post(
        f"{BASE_AUTH}/login",
        json={"username": username, "password": "Test1234!"},
    )
    return resp.json()["data"]["access_token"]


@pytest.mark.asyncio
async def test_chat_requires_auth(client: AsyncClient):
    resp = await client.post(BASE_CHAT, json={"message": "Hello"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_chat_creates_session(client: AsyncClient):
    token = await _get_token(client, "create_session")
    headers = {"Authorization": f"Bearer {token}"}

    with patch("app.agents.graph.run_agent", new_callable=AsyncMock) as mock_agent:
        mock_agent.return_value = {
            "response": "Hello! How can I help?",
            "reranked_chunks": [],
        }
        resp = await client.post(
            BASE_CHAT,
            json={"message": "Hello"},
            headers=headers,
        )

    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "session_id" in data
    assert data["message"]["role"] == "assistant"
    assert data["message"]["content"] == "Hello! How can I help?"


@pytest.mark.asyncio
async def test_list_sessions_empty(client: AsyncClient):
    token = await _get_token(client, "list_sessions")
    resp = await client.get(
        f"{BASE_CHAT}/sessions",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)
