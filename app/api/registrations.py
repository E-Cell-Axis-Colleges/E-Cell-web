"""
Registration routes — register/unregister for events, list participants.
"""

from fastapi import APIRouter, BackgroundTasks, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import get_current_active_user, require_role
from app.db.database import get_db
from app.db.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.registration import EventParticipant, RegistrationResponse, RegistrationStatus
from app.services.email_service import send_registration_confirmation
from app.services.event_service import EventService
from app.services.qr_service import generate_ticket_qr
from app.services.registration_service import RegistrationService

router = APIRouter(tags=["Registrations"])


@router.post(
    "/events/{event_id}/register",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register for an event",
    description="Register the current user for an event. Automatically waitlisted if at capacity.",
)
async def register_for_event(
    event_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    service = RegistrationService(db)
    registration = await service.register_for_event(current_user.id, event_id)

    # Send confirmation email in the background (non-blocking)
    if not registration.is_waitlisted:
        event_service = EventService(db)
        event = await event_service.get_event(event_id)
        background_tasks.add_task(
            send_registration_confirmation,
            to_email=current_user.email,
            user_name=current_user.name,
            event_title=event.title,
            event_date=str(event.date),
            event_venue=event.venue,
        )

    return registration


@router.delete(
    "/events/{event_id}/register",
    response_model=MessageResponse,
    summary="Unregister from an event",
    description="Cancel the current user's registration. If a confirmed spot opens, the first waitlisted user is promoted.",
)
async def unregister_from_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    service = RegistrationService(db)
    await service.unregister_from_event(current_user.id, event_id)
    return MessageResponse(detail="Successfully unregistered from the event")


@router.get(
    "/users/me/events",
    response_model=list[RegistrationResponse],
    summary="My registered events",
    description="List all events the current user has registered for.",
)
async def get_my_events(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    service = RegistrationService(db)
    return await service.get_user_events(current_user.id)


@router.get(
    "/events/{event_id}/participants",
    response_model=list[EventParticipant],
    summary="List event participants",
    description="Get all participants registered for an event. Requires Admin or Organizer role.",
)
async def get_event_participants(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("Admin", "Organizer")),
):
    service = RegistrationService(db)
    return await service.get_event_participants(event_id)


@router.get(
    "/events/{event_id}/status",
    response_model=RegistrationStatus,
    summary="Check registration status",
    description="Check if the current user is registered for an event, and their waitlist position if applicable.",
)
async def get_registration_status(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    service = RegistrationService(db)
    return await service.get_registration_status(current_user.id, event_id)


@router.get(
    "/events/{event_id}/ticket",
    summary="Get event ticket QR code",
    description="Generate a QR code ticket for a confirmed registration. Returns base64-encoded PNG.",
)
async def get_ticket_qr(
    event_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    reg_service = RegistrationService(db)
    reg_status = await reg_service.get_registration_status(current_user.id, event_id)

    if not reg_status.is_registered:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not registered for this event")

    if reg_status.is_waitlisted:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Cannot generate ticket while on waitlist")

    event_service = EventService(db)
    event = await event_service.get_event(event_id)

    # Get registration ID
    from app.repositories.registration_repository import RegistrationRepository
    reg_repo = RegistrationRepository(db)
    registration = await reg_repo.get_by_user_and_event(current_user.id, event_id)

    qr_data = await generate_ticket_qr(
        user_id=current_user.id,
        event_id=event_id,
        registration_id=registration.id,
        user_name=current_user.name,
        event_title=event.title,
    )

    return {"qr_code": qr_data}
