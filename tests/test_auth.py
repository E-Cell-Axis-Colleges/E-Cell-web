"""
Tests for authentication endpoints.
"""

import pytest
from httpx import AsyncClient

from tests.conftest import get_auth_headers


# ── Registration ─────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_register_success(client: AsyncClient):
    """New user registration should return 201 and user data."""
    response = await client.post("/auth/register", json={
        "name": "New User",
        "email": "new@example.com",
        "password": "Strong@1234",
        "phone": "+1234567890",
        "college": "MIT",
        "branch": "ECE",
        "year": 2,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert data["role"] == "Student"
    assert "password" not in data
    assert "password_hash" not in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_user):
    """Registering with an existing email should return 409."""
    response = await client.post("/auth/register", json={
        "name": "Duplicate",
        "email": "test@example.com",
        "password": "Strong@1234",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_weak_password(client: AsyncClient):
    """Registering with a weak password should return 422."""
    response = await client.post("/auth/register", json={
        "name": "Weak Pass",
        "email": "weak@example.com",
        "password": "short",
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_email(client: AsyncClient):
    """Registering with an invalid email should return 422."""
    response = await client.post("/auth/register", json={
        "name": "Bad Email",
        "email": "not-an-email",
        "password": "Strong@1234",
    })
    assert response.status_code == 422


# ── Login ────────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    """Login with correct credentials should return tokens."""
    response = await client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "Test@1234",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_user):
    """Login with wrong password should return 401."""
    response = await client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "WrongPass@1",
    })
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Login with a non-existent email should return 401."""
    response = await client.post("/auth/login", json={
        "email": "nobody@example.com",
        "password": "Strong@1234",
    })
    assert response.status_code == 401


# ── Get Me ───────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, test_user):
    """Authenticated user should be able to get their profile."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client: AsyncClient):
    """Unauthenticated request to /auth/me should return 401."""
    response = await client.get("/auth/me")
    assert response.status_code == 401


# ── Refresh Token ────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient, test_user):
    """Valid refresh token should return new access/refresh tokens."""
    # Login first
    login_resp = await client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "Test@1234",
    })
    refresh_token = login_resp.json()["refresh_token"]

    # Refresh
    response = await client.post("/auth/refresh", json={
        "refresh_token": refresh_token,
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


@pytest.mark.asyncio
async def test_refresh_invalid_token(client: AsyncClient):
    """Invalid refresh token should return 401."""
    response = await client.post("/auth/refresh", json={
        "refresh_token": "invalid.token.here",
    })
    assert response.status_code == 401


# ── Change Password ──────────────────────────────────────────────
@pytest.mark.asyncio
async def test_change_password(client: AsyncClient, test_user):
    """Should be able to change password with correct current password."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.put("/auth/change-password", json={
        "current_password": "Test@1234",
        "new_password": "NewPass@5678",
    }, headers=headers)
    assert response.status_code == 200

    # Verify new password works
    login_resp = await client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "NewPass@5678",
    })
    assert login_resp.status_code == 200


@pytest.mark.asyncio
async def test_change_password_wrong_current(client: AsyncClient, test_user):
    """Changing password with wrong current password should return 400."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.put("/auth/change-password", json={
        "current_password": "WrongPass@1",
        "new_password": "NewPass@5678",
    }, headers=headers)
    assert response.status_code == 400


# ── Logout ───────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_logout(client: AsyncClient, test_user):
    """Logout should blacklist the token and return success."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.post("/auth/logout", headers=headers)
    assert response.status_code == 200

    # Token should now be invalid
    me_resp = await client.get("/auth/me", headers=headers)
    assert me_resp.status_code == 401
