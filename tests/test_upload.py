"""Tests for file upload endpoint."""

import io
import pytest
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient

BASE_AUTH = "/api/v1/auth"
BASE_UPLOAD = "/api/v1/upload"


async def _get_token(client: AsyncClient, suffix: str = "upload") -> str:
    username = f"uploaduser_{suffix}"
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
async def test_upload_requires_auth(client: AsyncClient):
    resp = await client.post(
        BASE_UPLOAD,
        files={"file": ("test.txt", b"hello", "text/plain")},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_upload_invalid_extension(client: AsyncClient):
    token = await _get_token(client, "invalid_ext")
    resp = await client.post(
        BASE_UPLOAD,
        files={"file": ("malware.exe", b"binary", "application/octet-stream")},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_upload_text_file_success(client: AsyncClient):
    token = await _get_token(client, "txt_success")

    with patch("app.services.document_service.ingest_document", new_callable=AsyncMock) as mock_ingest:
        mock_ingest.return_value = 5  # 5 chunks
        resp = await client.post(
            BASE_UPLOAD,
            files={"file": ("notes.txt", b"Hello world content for testing.", "text/plain")},
            headers={"Authorization": f"Bearer {token}"},
        )

    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["filename"] == "notes.txt"
    assert "document_id" in data
