"""Tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


BASE = "/api/v1/auth"


@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    resp = await client.post(
        f"{BASE}/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "Test1234!",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["username"] == "testuser"


@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient):
    payload = {
        "username": "dupuser",
        "email": "dup@example.com",
        "password": "Test1234!",
    }
    await client.post(f"{BASE}/register", json=payload)
    resp = await client.post(f"{BASE}/register", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    # Register first
    await client.post(
        f"{BASE}/register",
        json={"username": "loginuser", "email": "login@example.com", "password": "Test1234!"},
    )
    resp = await client.post(
        f"{BASE}/login",
        json={"username": "loginuser", "password": "Test1234!"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()["data"]


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    await client.post(
        f"{BASE}/register",
        json={"username": "wrongpw", "email": "wrongpw@example.com", "password": "Test1234!"},
    )
    resp = await client.post(
        f"{BASE}/login",
        json={"username": "wrongpw", "password": "WrongPass1"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_authenticated(client: AsyncClient):
    await client.post(
        f"{BASE}/register",
        json={"username": "meuser", "email": "me@example.com", "password": "Test1234!"},
    )
    login_resp = await client.post(
        f"{BASE}/login",
        json={"username": "meuser", "password": "Test1234!"},
    )
    token = login_resp.json()["data"]["access_token"]
    resp = await client.get(f"{BASE}/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["data"]["username"] == "meuser"


@pytest.mark.asyncio
async def test_me_unauthenticated(client: AsyncClient):
    resp = await client.get(f"{BASE}/me")
    assert resp.status_code == 401
