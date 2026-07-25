"""
Registration repository — async CRUD for event registrations.
"""

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models.event import Event
from app.db.models.registration import Registration
from app.db.models.user import User


class RegistrationRepository:
    """Data-access layer for Registration entities."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, registration_id: int) -> Registration | None:
        """Fetch a registration by ID."""
        result = await self.db.execute(
            select(Registration).where(Registration.id == registration_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user_and_event(self, user_id: int, event_id: int) -> Registration | None:
        """Check if a user is already registered for an event."""
        result = await self.db.execute(
            select(Registration).where(
                Registration.user_id == user_id,
                Registration.event_id == event_id,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, registration: Registration) -> Registration:
        """Insert a new registration."""
        self.db.add(registration)
        await self.db.flush()
        await self.db.refresh(registration)
        return registration

    async def delete_by_user_and_event(self, user_id: int, event_id: int) -> bool:
        """Remove a user's registration from an event."""
        result = await self.db.execute(
            delete(Registration).where(
                Registration.user_id == user_id,
                Registration.event_id == event_id,
            )
        )
        await self.db.flush()
        return result.rowcount > 0

    async def count_by_event(self, event_id: int, exclude_waitlist: bool = True) -> int:
        """Count registrations for an event, optionally excluding waitlisted."""
        query = select(func.count(Registration.id)).where(
            Registration.event_id == event_id
        )
        if exclude_waitlist:
            query = query.where(Registration.is_waitlisted == False)  # noqa: E712
        result = await self.db.execute(query)
        return result.scalar_one()

    async def get_user_events(self, user_id: int) -> list[Registration]:
        """Get all events a user has registered for."""
        result = await self.db.execute(
            select(Registration)
            .options(selectinload(Registration.event))
            .where(Registration.user_id == user_id)
            .order_by(Registration.registered_at.desc())
        )
        return list(result.scalars().all())

    async def get_event_participants(self, event_id: int) -> list[Registration]:
        """Get all participants registered for an event."""
        result = await self.db.execute(
            select(Registration)
            .options(selectinload(Registration.user))
            .where(Registration.event_id == event_id)
            .order_by(Registration.registered_at.asc())
        )
        return list(result.scalars().all())

    async def get_waitlisted(self, event_id: int) -> list[Registration]:
        """Get waitlisted registrations for an event, ordered by registration time."""
        result = await self.db.execute(
            select(Registration)
            .where(
                Registration.event_id == event_id,
                Registration.is_waitlisted == True,  # noqa: E712
            )
            .order_by(Registration.registered_at.asc())
        )
        return list(result.scalars().all())

    async def promote_from_waitlist(self, event_id: int) -> Registration | None:
        """
        Promote the first waitlisted registration to confirmed.

        Called when a confirmed registration is cancelled and a spot opens up.
        """
        waitlisted = await self.get_waitlisted(event_id)
        if waitlisted:
            first = waitlisted[0]
            first.is_waitlisted = False
            await self.db.flush()
            return first
        return None

    async def count_total(self) -> int:
        """Return total number of registrations."""
        result = await self.db.execute(select(func.count(Registration.id)))
        return result.scalar_one()

    async def get_recent(self, limit: int = 10) -> list[Registration]:
        """Get the most recent registrations with user and event data."""
        result = await self.db.execute(
            select(Registration)
            .options(selectinload(Registration.user), selectinload(Registration.event))
            .order_by(Registration.registered_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_waitlist_position(self, user_id: int, event_id: int) -> int | None:
        """Get the waitlist position for a user in an event (1-indexed)."""
        waitlisted = await self.get_waitlisted(event_id)
        for i, reg in enumerate(waitlisted, 1):
            if reg.user_id == user_id:
                return i
        return None
