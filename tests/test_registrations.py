"""
Tests for event registration endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.event import Event
from app.db.models.user import User
from tests.conftest import get_auth_headers

from datetime import date, time


# ── Register for Event ───────────────────────────────────────────
@pytest.mark.asyncio
async def test_register_for_event(client: AsyncClient, test_user: User, test_event: Event):
    """Student should be able to register for an event."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.post(f"/events/{test_event.id}/register", headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["user_id"] == test_user.id
    assert data["event_id"] == test_event.id
    assert data["is_waitlisted"] is False


@pytest.mark.asyncio
async def test_register_duplicate(client: AsyncClient, test_user: User, test_event: Event):
    """Registering twice for the same event should return 409."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    # First registration
    await client.post(f"/events/{test_event.id}/register", headers=headers)
    # Duplicate
    response = await client.post(f"/events/{test_event.id}/register", headers=headers)
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_nonexistent_event(client: AsyncClient, test_user: User):
    """Registering for a non-existent event should return 404."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.post("/events/99999/register", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_register_waitlist(client: AsyncClient, test_user: User, test_admin: User, db_session: AsyncSession):
    """When capacity is full, new registrations should be waitlisted."""
    # Create an event with capacity 1
    event = Event(
        title="Tiny Event",
        description="Only one spot",
        venue="Room 1",
        date=date(2027, 6, 15),
        time=time(10, 0),
        capacity=1,
        created_by=test_admin.id,
    )
    db_session.add(event)
    await db_session.commit()
    await db_session.refresh(event)

    # Admin fills the single spot
    admin_headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    resp1 = await client.post(f"/events/{event.id}/register", headers=admin_headers)
    assert resp1.status_code == 201
    assert resp1.json()["is_waitlisted"] is False

    # Student should be waitlisted
    user_headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    resp2 = await client.post(f"/events/{event.id}/register", headers=user_headers)
    assert resp2.status_code == 201
    assert resp2.json()["is_waitlisted"] is True


# ── Unregister ───────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_unregister_from_event(client: AsyncClient, test_user: User, test_event: Event):
    """Student should be able to unregister from an event."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    # Register first
    await client.post(f"/events/{test_event.id}/register", headers=headers)
    # Unregister
    response = await client.delete(f"/events/{test_event.id}/register", headers=headers)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_unregister_not_registered(client: AsyncClient, test_user: User, test_event: Event):
    """Unregistering without being registered should return 404."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.delete(f"/events/{test_event.id}/register", headers=headers)
    assert response.status_code == 404


# ── My Events ────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_get_my_events(client: AsyncClient, test_user: User, test_event: Event):
    """User should see their registered events."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    # Register
    await client.post(f"/events/{test_event.id}/register", headers=headers)
    # Get my events
    response = await client.get("/users/me/events", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["event_id"] == test_event.id


# ── Registration Status ─────────────────────────────────────────
@pytest.mark.asyncio
async def test_registration_status(client: AsyncClient, test_user: User, test_event: Event):
    """Registration status should reflect current state."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")

    # Not registered
    resp1 = await client.get(f"/events/{test_event.id}/status", headers=headers)
    assert resp1.status_code == 200
    assert resp1.json()["is_registered"] is False

    # Register
    await client.post(f"/events/{test_event.id}/register", headers=headers)

    # Now registered
    resp2 = await client.get(f"/events/{test_event.id}/status", headers=headers)
    assert resp2.status_code == 200
    assert resp2.json()["is_registered"] is True
    assert resp2.json()["is_waitlisted"] is False


# ── Participants (Admin/Organizer only) ──────────────────────────
@pytest.mark.asyncio
async def test_get_participants_as_admin(
    client: AsyncClient, test_admin: User, test_user: User, test_event: Event,
):
    """Admin should be able to view event participants."""
    # Register test user
    user_headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    await client.post(f"/events/{test_event.id}/register", headers=user_headers)

    # Admin views participants
    admin_headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    response = await client.get(f"/events/{test_event.id}/participants", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_get_participants_as_student_forbidden(
    client: AsyncClient, test_user: User, test_event: Event,
):
    """Student should NOT be able to view participants (403)."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.get(f"/events/{test_event.id}/participants", headers=headers)
    assert response.status_code == 403
