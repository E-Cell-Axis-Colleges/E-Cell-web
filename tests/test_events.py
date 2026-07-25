"""
Tests for event endpoints.
"""

import pytest
from httpx import AsyncClient

from app.db.models.user import User
from tests.conftest import get_auth_headers


# ── Create Event ─────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_create_event_as_admin(client: AsyncClient, test_admin: User):
    """Admin should be able to create an event."""
    headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    response = await client.post("/events/", json={
        "title": "Startup Pitch Competition",
        "description": "Pitch your startup idea",
        "venue": "Auditorium A",
        "date": "2027-03-15",
        "time": "14:00",
        "capacity": 200,
    }, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Startup Pitch Competition"
    assert data["capacity"] == 200


@pytest.mark.asyncio
async def test_create_event_as_organizer(client: AsyncClient, test_organizer: User):
    """Organizer should be able to create an event."""
    headers = await get_auth_headers(client, "organizer@example.com", "Organizer@1234")
    response = await client.post("/events/", json={
        "title": "Workshop on AI",
        "venue": "Lab 101",
        "date": "2027-06-01",
        "time": "10:00",
        "capacity": 50,
    }, headers=headers)
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_create_event_as_student_forbidden(client: AsyncClient, test_user: User):
    """Student should NOT be able to create an event (403)."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.post("/events/", json={
        "title": "Unauthorized Event",
        "venue": "Room 1",
        "date": "2027-04-01",
        "time": "09:00",
        "capacity": 10,
    }, headers=headers)
    assert response.status_code == 403


# ── List Events ──────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_list_events(client: AsyncClient, test_event):
    """Listing events should return a paginated response."""
    response = await client.get("/events/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "meta" in data
    assert data["meta"]["total"] >= 1


@pytest.mark.asyncio
async def test_list_events_search(client: AsyncClient, test_event):
    """Searching events by title should filter correctly."""
    response = await client.get("/events/", params={"search": "Hackathon"})
    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) >= 1
    assert "Hackathon" in items[0]["title"]


@pytest.mark.asyncio
async def test_list_events_search_no_results(client: AsyncClient, test_event):
    """Searching with non-matching term should return empty."""
    response = await client.get("/events/", params={"search": "Nonexistent"})
    assert response.status_code == 200
    assert response.json()["meta"]["total"] == 0


# ── Get Event ────────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_get_event(client: AsyncClient, test_event):
    """Fetching an event by ID should return event data."""
    response = await client.get(f"/events/{test_event.id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test Hackathon"


@pytest.mark.asyncio
async def test_get_event_not_found(client: AsyncClient):
    """Fetching a non-existent event should return 404."""
    response = await client.get("/events/99999")
    assert response.status_code == 404


# ── Update Event ─────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_update_event(client: AsyncClient, test_admin: User, test_event):
    """Admin should be able to update their event."""
    headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    response = await client.put(f"/events/{test_event.id}", json={
        "title": "Updated Hackathon",
        "capacity": 150,
    }, headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Hackathon"
    assert response.json()["capacity"] == 150


# ── Delete Event ─────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_delete_event(client: AsyncClient, test_admin: User, test_event):
    """Admin should be able to delete an event."""
    headers = await get_auth_headers(client, "admin@example.com", "Admin@1234")
    response = await client.delete(f"/events/{test_event.id}", headers=headers)
    assert response.status_code == 200

    # Verify it's gone
    get_resp = await client.get(f"/events/{test_event.id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_event_as_student_forbidden(client: AsyncClient, test_user: User, test_event):
    """Student should NOT be able to delete an event (403)."""
    headers = await get_auth_headers(client, "test@example.com", "Test@1234")
    response = await client.delete(f"/events/{test_event.id}", headers=headers)
    assert response.status_code == 403
