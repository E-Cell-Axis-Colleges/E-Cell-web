"""
Event schemas — request/response models for event endpoints.
"""

import datetime as dt

from pydantic import BaseModel, Field, field_validator


class EventCreate(BaseModel):
    """Schema for creating a new event."""
    title: str = Field(..., min_length=3, max_length=255, description="Event title")
    description: str | None = Field(None, description="Detailed description")
    venue: str = Field(..., min_length=2, max_length=255, description="Event venue")
    date: dt.date = Field(..., description="Event date (YYYY-MM-DD)")
    time: dt.time = Field(..., description="Event time (HH:MM)")
    capacity: int = Field(..., ge=1, le=10000, description="Max participants")
    banner: str | None = Field(None, max_length=500, description="Banner image URL")

    @field_validator("date")
    @classmethod
    def validate_future_date(cls, v: dt.date) -> dt.date:
        if v < dt.date.today():
            raise ValueError("Event date must be in the future")
        return v


class EventUpdate(BaseModel):
    """Schema for updating an event (partial)."""
    title: str | None = Field(None, min_length=3, max_length=255)
    description: str | None = None
    venue: str | None = Field(None, min_length=2, max_length=255)
    date: dt.date | None = None
    time: dt.time | None = None
    capacity: int | None = Field(None, ge=1, le=10000)
    banner: str | None = Field(None, max_length=500)


class EventResponse(BaseModel):
    """Schema for event data in API responses."""
    id: int
    title: str
    description: str | None = None
    venue: str
    date: dt.date
    time: dt.time
    capacity: int
    banner: str | None = None
    created_by: int
    created_at: dt.datetime
    registered_count: int = 0

    model_config = {"from_attributes": True}
