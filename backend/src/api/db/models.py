from datetime import datetime
from enum import StrEnum, auto
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class Users(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )

    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)

    events: Mapped[list[Events]] = relationship(back_populates="user")
    bookings: Mapped[list[Bookings]] = relationship(back_populates="booked_by")


class EventCategory(StrEnum):
    CONCERT = auto()
    CONFERENCE = auto()
    SPORTS = auto()
    THEATRE = auto()


class Events(TimestampMixin, Base):
    __tablename__ = "events"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    event_code: Mapped[int] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    category: Mapped[EventCategory]
    ticket_price: Mapped[float] = mapped_column(nullable=False)
    venue: Mapped[str] = mapped_column(nullable=False)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    capacity: Mapped[int] = mapped_column()

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey(f"{Users.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped[Users] = relationship(back_populates="events")
    bookings: Mapped[list[Bookings]] = relationship(back_populates="event")

    __table_args__ = (
        Index(
            "uq_events_event_code_active",
            "event_code",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        CheckConstraint("capacity > 0", name="check_capacity_atleast_zero"),
        CheckConstraint("ticket_price > 0", name="check_ticket_price_atleast_zero"),
    )


class BookingStatus(StrEnum):
    CANCELLED = auto()
    CONFIRMED = auto()


class Bookings(TimestampMixin, Base):
    __tablename__ = "bookings"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )

    status: Mapped[BookingStatus] = mapped_column(
        nullable=False, default=BookingStatus.CONFIRMED
    )
    ticket_count: Mapped[int] = mapped_column(nullable=False)
    total_price: Mapped[float] = mapped_column(nullable=False)

    event_id: Mapped[UUID] = mapped_column(
        ForeignKey(f"{Events.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )
    booked_by_id: Mapped[UUID] = mapped_column(
        ForeignKey(f"{Users.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )

    event: Mapped[Events] = relationship(back_populates="bookings")
    booked_by: Mapped[Users] = relationship(back_populates="bookings")

    __table_args__ = (
        CheckConstraint("ticket_count > 0", name="ticket_count_check__atleast_zero"),
    )
