"""
Event routes — CRUD, search, filtering, and pagination.
"""

import math
from datetime import date as dt_date

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_active_user, require_role
from app.db.database import get_db
from app.db.models.user import User
from app.schemas.common import MessageResponse, PaginatedResponse, PaginationMeta
from app.schemas.event import EventCreate, EventResponse, EventUpdate
from app.services.event_service import EventService

router = APIRouter(prefix="/events", tags=["Events"])


def _event_to_response(event) -> EventResponse:
    """Convert an Event model to an EventResponse schema, computing registered_count."""
    reg_count = len([r for r in event.registrations if not r.is_waitlisted]) if event.registrations else 0
    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        venue=event.venue,
        date=event.date,
        time=event.time,
        capacity=event.capacity,
        banner=event.banner,
        created_by=event.created_by,
        created_at=event.created_at,
        registered_count=reg_count,
    )


@router.post(
    "/",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new event",
    description="Create a new event. Only Admin and Organizer roles are allowed.",
)
async def create_event(
    data: EventCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("Admin", "Organizer")),
):
    service = EventService(db)
    event = await service.create_event(data, current_user)
    # Reload to get registrations relationship
    event = await service.get_event(event.id)
    return _event_to_response(event)


@router.get(
    "/",
    response_model=PaginatedResponse[EventResponse],
    summary="List events",
    description="Retrieve a paginated list of events with optional search, venue filter, date filter, and upcoming filter.",
)
async def list_events(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    search: str | None = Query(None, description="Search by title"),
    venue: str | None = Query(None, description="Filter by venue"),
    date: dt_date | None = Query(None, description="Filter by exact date"),
    upcoming: bool = Query(False, description="Show only upcoming events"),
    sort_by: str = Query("date", pattern="^(date|title)$", description="Sort field"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order"),
    db: AsyncSession = Depends(get_db),
):
    service = EventService(db)
    skip = (page - 1) * per_page

    events, total = await service.list_events(
        skip=skip,
        limit=per_page,
        search=search,
        venue=venue,
        date=date,
        upcoming_only=upcoming,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return PaginatedResponse(
        items=[_event_to_response(e) for e in events],
        meta=PaginationMeta(
            total=total,
            page=page,
            per_page=per_page,
            total_pages=math.ceil(total / per_page) if total > 0 else 0,
        ),
    )


@router.get(
    "/{event_id}",
    response_model=EventResponse,
    summary="Get event details",
    description="Retrieve full details of a specific event by ID.",
)
async def get_event(event_id: int, db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    event = await service.get_event(event_id)
    return _event_to_response(event)


@router.put(
    "/{event_id}",
    response_model=EventResponse,
    summary="Update an event",
    description="Update event details. Only the creator or an Admin can update.",
)
async def update_event(
    event_id: int,
    data: EventUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("Admin", "Organizer")),
):
    service = EventService(db)
    event = await service.update_event(event_id, data, current_user)
    return _event_to_response(event)


@router.delete(
    "/{event_id}",
    response_model=MessageResponse,
    summary="Delete an event",
    description="Delete an event. Only the creator or an Admin can delete.",
)
async def delete_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("Admin", "Organizer")),
):
    service = EventService(db)
    await service.delete_event(event_id, current_user)
    return MessageResponse(detail="Event deleted successfully")
