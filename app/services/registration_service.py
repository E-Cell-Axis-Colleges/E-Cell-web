"""
Registration service — business logic for event registrations.

Handles capacity checks, duplicate prevention, waitlisting, and promotion.
"""

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.registration import Registration
from app.repositories.event_repository import EventRepository
from app.repositories.registration_repository import RegistrationRepository
from app.schemas.registration import EventParticipant, RegistrationStatus


class RegistrationService:
    """Registration business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.reg_repo = RegistrationRepository(db)
        self.event_repo = EventRepository(db)

    async def register_for_event(self, user_id: int, event_id: int) -> Registration:
        """
        Register a user for an event.

        Rules:
        1. Cannot register twice → 409
        2. If capacity is full → add to waitlist
        3. Event must exist → 404
        """
        # Verify event exists
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        # Check for duplicate registration
        existing = await self.reg_repo.get_by_user_and_event(user_id, event_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You are already registered for this event",
            )

        # Check capacity
        confirmed_count = await self.reg_repo.count_by_event(event_id, exclude_waitlist=True)
        is_waitlisted = confirmed_count >= event.capacity

        registration = Registration(
            user_id=user_id,
            event_id=event_id,
            is_waitlisted=is_waitlisted,
        )

        return await self.reg_repo.create(registration)

    async def unregister_from_event(self, user_id: int, event_id: int) -> None:
        """
        Cancel a user's registration for an event.

        If the cancelled registration was confirmed, promote the first
        waitlisted user to fill the opened slot.
        """
        existing = await self.reg_repo.get_by_user_and_event(user_id, event_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registration not found",
            )

        was_confirmed = not existing.is_waitlisted

        deleted = await self.reg_repo.delete_by_user_and_event(user_id, event_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Registration not found",
            )

        # If a confirmed spot opened up, promote from waitlist
        if was_confirmed:
            await self.reg_repo.promote_from_waitlist(event_id)

    async def get_user_events(self, user_id: int) -> list[Registration]:
        """Get all events a user has registered for."""
        return await self.reg_repo.get_user_events(user_id)

    async def get_event_participants(self, event_id: int) -> list[EventParticipant]:
        """Get all participants for an event."""
        # Verify event exists
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found",
            )

        registrations = await self.reg_repo.get_event_participants(event_id)
        return [
            EventParticipant(
                user_id=reg.user.id,
                name=reg.user.name,
                email=reg.user.email,
                college=reg.user.college,
                registered_at=reg.registered_at,
                attendance=reg.attendance,
                is_waitlisted=reg.is_waitlisted,
            )
            for reg in registrations
        ]

    async def get_registration_status(self, user_id: int, event_id: int) -> RegistrationStatus:
        """Check a user's registration status for a specific event."""
        registration = await self.reg_repo.get_by_user_and_event(user_id, event_id)
        if not registration:
            return RegistrationStatus(is_registered=False, is_waitlisted=False)

        position = None
        if registration.is_waitlisted:
            position = await self.reg_repo.get_waitlist_position(user_id, event_id)

        return RegistrationStatus(
            is_registered=True,
            is_waitlisted=registration.is_waitlisted,
            position=position,
        )
