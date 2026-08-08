"""
Registration model — join table between User and Event.

Tracks attendance, certificate status, and waitlist position.
A unique constraint on (user_id, event_id) prevents duplicate registrations.
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Registration(Base):
    __tablename__ = "registrations"

    # Unique constraint prevents the same user from registering twice for the same event
    __table_args__ = (
        UniqueConstraint("user_id", "event_id", name="uq_user_event"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    registered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    attendance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    certificate_issued: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_waitlisted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # ── Relationships ────────────────────────────────────────────
    user = relationship("User", back_populates="registrations")
    event = relationship("Event", back_populates="registrations")

    def __repr__(self) -> str:
        return f"<Registration id={self.id} user={self.user_id} event={self.event_id}>"
