"""
Event service — business logic for event CRUD, search, and filtering.
"""

from datetime import date as dt_date

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.event import Event
from app.db.models.user import User
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    """Event business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.repo = EventRepository(db)

    async def create_event(self, data: EventCreate, creator: User) -> Event:
        """Create a new event. Only Admin/Organizer can call this."""
        event = Event(
            title=data.title,
            description=data.description,
            venue=data.venue,
            date=data.date,
            time=data.time,
            capacity=data.capacity,
            banner=data.banner,
            created_by=creator.id,
        )
        return await self.repo.create(event)

    async def get_event(self, event_id: int) -> Event:
        """Fetch a single event by ID. Raises 404 if not found."""
        event = await self.repo.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )
        return event

    async def update_event(self, event_id: int, data: EventUpdate, user: User) -> Event:
        """
        Update an existing event.

        Only the creator or an Admin can update.
        """
        event = await self.get_event(event_id)

        if event.created_by != user.id and user.role.value != "Admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to update this event",
            )

        updated = await self.repo.update(event_id, data.model_dump(exclude_unset=True))
        return updated

    async def delete_event(self, event_id: int, user: User) -> None:
        """
        Delete an event.

        Only the creator or an Admin can delete.
        """
        event = await self.get_event(event_id)

        if event.created_by != user.id and user.role.value != "Admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this event",
            )

        deleted = await self.repo.delete(event_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

    async def list_events(
        self,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        venue: str | None = None,
        date: dt_date | None = None,
        upcoming_only: bool = False,
        sort_by: str = "date",
        sort_order: str = "desc",
    ) -> tuple[list[Event], int]:
        """Return a filtered, paginated list of events."""
        return await self.repo.list_events(
            skip=skip,
            limit=limit,
            search=search,
            venue=venue,
            date=date,
            upcoming_only=upcoming_only,
            sort_by=sort_by,
            sort_order=sort_order,
        )
