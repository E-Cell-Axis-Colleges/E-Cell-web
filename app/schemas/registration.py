"""
Registration schemas — responses for event registration endpoints.
"""

from datetime import datetime

from pydantic import BaseModel


class RegistrationResponse(BaseModel):
    """Schema for a single registration record."""
    id: int
    user_id: int
    event_id: int
    registered_at: datetime
    attendance: bool
    certificate_issued: bool
    is_waitlisted: bool

    model_config = {"from_attributes": True}


class RegistrationStatus(BaseModel):
    """Summary status for a user's registration to an event."""
    is_registered: bool
    is_waitlisted: bool
    position: int | None = None  # position in waitlist, if applicable


class EventParticipant(BaseModel):
    """User info returned in participant lists."""
    user_id: int
    name: str
    email: str
    college: str | None = None
    registered_at: datetime
    attendance: bool
    is_waitlisted: bool
