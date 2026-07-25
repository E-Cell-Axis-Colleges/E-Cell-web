"""
Event repository — async CRUD, search, filtering, and pagination for events.
"""

from datetime import date as dt_date

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.event import Event
from app.db.models.registration import Registration


class EventRepository:
    """Data-access layer for Event entities."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, event_id: int) -> Event | None:
        """Fetch a single event by ID, eagerly loading registrations."""
        result = await self.db.execute(
            select(Event)
            .options(selectinload(Event.registrations))
            .where(Event.id == event_id)
        )
        return result.scalar_one_or_none()

    async def create(self, event: Event) -> Event:
        """Insert a new event."""
        self.db.add(event)
        await self.db.flush()
        await self.db.refresh(event)
        return event

    async def update(self, event_id: int, data: dict) -> Event | None:
        """Partial update of an event."""
        update_data = {k: v for k, v in data.items() if v is not None}
        if not update_data:
            return await self.get_by_id(event_id)

        await self.db.execute(
            update(Event).where(Event.id == event_id).values(**update_data)
        )
        await self.db.flush()
        return await self.get_by_id(event_id)

    async def delete(self, event_id: int) -> bool:
        """Delete an event by ID."""
        result = await self.db.execute(delete(Event).where(Event.id == event_id))
        await self.db.flush()
        return result.rowcount > 0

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
        """
        Return a paginated, filtered list of events with total count.

        Supports:
        - Full-text search on title (ILIKE)
        - Filter by venue (ILIKE)
        - Filter by exact date
        - Filter upcoming events only
        - Sorting by date or title
        """
        query = select(Event).options(selectinload(Event.registrations))
        count_query = select(func.count(Event.id))

        # ── Filters ─────────────────────────────────────────────
        if search:
            query = query.where(Event.title.ilike(f"%{search}%"))
            count_query = count_query.where(Event.title.ilike(f"%{search}%"))

        if venue:
            query = query.where(Event.venue.ilike(f"%{venue}%"))
            count_query = count_query.where(Event.venue.ilike(f"%{venue}%"))

        if date:
            query = query.where(Event.date == date)
            count_query = count_query.where(Event.date == date)

        if upcoming_only:
            today = dt_date.today()
            query = query.where(Event.date >= today)
            count_query = count_query.where(Event.date >= today)

        # ── Sorting ─────────────────────────────────────────────
        sort_column = Event.date if sort_by == "date" else Event.title
        order = sort_column.desc() if sort_order == "desc" else sort_column.asc()
        query = query.order_by(order)

        # ── Count ───────────────────────────────────────────────
        count_result = await self.db.execute(count_query)
        total = count_result.scalar_one()

        # ── Paginate ────────────────────────────────────────────
        result = await self.db.execute(query.offset(skip).limit(limit))
        events = list(result.scalars().all())

        return events, total

    async def count(self) -> int:
        """Return total number of events."""
        result = await self.db.execute(select(func.count(Event.id)))
        return result.scalar_one()

    async def count_upcoming(self) -> int:
        """Return the number of upcoming events."""
        today = dt_date.today()
        result = await self.db.execute(
            select(func.count(Event.id)).where(Event.date >= today)
        )
        return result.scalar_one()

    async def get_upcoming(self, limit: int = 5) -> list[Event]:
        """Return the next N upcoming events."""
        today = dt_date.today()
        result = await self.db.execute(
            select(Event)
            .options(selectinload(Event.registrations))
            .where(Event.date >= today)
            .order_by(Event.date.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_registered_count(self, event_id: int) -> int:
        """Count confirmed (non-waitlisted) registrations for an event."""
        result = await self.db.execute(
            select(func.count(Registration.id)).where(
                Registration.event_id == event_id,
                Registration.is_waitlisted == False,  # noqa: E712
            )
        )
        return result.scalar_one()
