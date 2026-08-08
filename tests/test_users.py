"""
Tests for user profile endpoints.
"""

import pytest
from httpx import AsyncClient

from app.db.models.user import User
from tests.conftest import get_auth_headers


# ── Get Profile ──────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_get_my_profile(client: AsyncClient, test_user: User):
    """User should be able to get their own profile."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.get("/users/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["name"] == "Test User"


# ── Update Profile ───────────────────────────────────────────────
@pytest.mark.asyncio
async def test_update_profile(client: AsyncClient, test_user: User):
    """User should be able to update their own profile."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.put("/users/me", json={
        "name": "Updated Name",
        "college": "Updated College",
    }, headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["college"] == "Updated College"


@pytest.mark.asyncio
async def test_update_profile_invalid_phone(client: AsyncClient, test_user: User):
    """Updating profile with invalid phone should return 422."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.put("/users/me", json={
        "phone": "abc",
    }, headers=headers)
    assert response.status_code == 422


# ── Get User by ID ───────────────────────────────────────────────
@pytest.mark.asyncio
async def test_get_user_by_id(client: AsyncClient, test_user: User):
    """Authenticated user should be able to fetch another user's profile."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.get(f"/users/{test_user.id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["id"] == test_user.id


@pytest.mark.asyncio
async def test_get_user_not_found(client: AsyncClient, test_user: User):
    """Fetching a non-existent user should return 404."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.get("/users/99999", headers=headers)
    assert response.status_code == 404


# ── Delete User (Admin) ─────────────────────────────────────────
@pytest.mark.asyncio
async def test_admin_delete_user(client: AsyncClient, test_admin: User, test_user: User):
    """Admin should be able to delete a user."""
    headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    response = await client.delete(f"/users/{test_user.id}", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_student_cannot_delete_user(client: AsyncClient, test_user: User):
    """Student should NOT be able to delete a user (403)."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.delete(f"/users/{test_user.id}", headers=headers)
    assert response.status_code == 403
