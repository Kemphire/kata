from datetime import datetime
from enum import StrEnum, auto
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class EventCategory(StrEnum):
    CONCERT = auto()
    CONFERENCE = auto()
    SPORTS = auto()
    THEATRE = auto()


class BookingStatus(StrEnum):
    CANCELLED = auto()
    CONFIRMED = auto()


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )

    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)

    events: Mapped[list[Event]] = relationship(back_populates="user")
    bookings: Mapped[list[Booking]] = relationship(back_populates="booked_by")
    roles: Mapped[list[Role]] = relationship(
        secondary="user_roles",
        back_populates="users",
    )
    refresh_tokens: Mapped[list[RefreshToken]] = relationship(back_populates="user")


class RefreshToken(TimestampMixin, Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_value_hash: Mapped[str] = mapped_column(nullable=False, unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    user: Mapped[User] = relationship(back_populates="refresh_tokens")


class Role(TimestampMixin, Base):
    __tablename__ = "roles"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(unique=True)

    users: Mapped[list[User]] = relationship(
        secondary="user_roles",
        back_populates="roles",
    )

    permissions: Mapped[list[Permission]] = relationship(
        secondary="role_permissions",
        back_populates="roles",
    )


class UserRole(TimestampMixin, Base):
    __tablename__ = "user_roles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id"),
        primary_key=True,
    )

    role_id: Mapped[UUID] = mapped_column(
        ForeignKey("roles.id"),
        primary_key=True,
    )


class Permission(TimestampMixin, Base):
    __tablename__ = "permissions"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=text("gen_random_uuid()")
    )

    resource: Mapped[str]
    action: Mapped[str]

    roles: Mapped[list[Role]] = relationship(
        secondary="role_permissions",
        back_populates="permissions",
    )


class RolePermission(TimestampMixin, Base):
    __tablename__ = "role_permissions"

    role_id: Mapped[UUID] = mapped_column(
        ForeignKey("roles.id"),
        primary_key=True,
    )

    permission_id: Mapped[UUID] = mapped_column(
        ForeignKey("permissions.id"),
        primary_key=True,
    )


class Event(TimestampMixin, Base):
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
        ForeignKey(f"{User.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="events")
    bookings: Mapped[list[Booking]] = relationship(back_populates="event")

    __table_args__ = (
        Index(
            "uq_events_event_code_active",
            "event_code",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        CheckConstraint("capacity > 0", name="check_capacity_more_than_zero"),
        CheckConstraint("ticket_price > 0", name="check_ticket_price_more_than_zero"),
    )


class Booking(TimestampMixin, Base):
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
        ForeignKey(f"{Event.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )
    booked_by_id: Mapped[UUID] = mapped_column(
        ForeignKey(f"{User.__tablename__}.id", ondelete="CASCADE"), nullable=False
    )

    event: Mapped[Event] = relationship(back_populates="bookings")
    booked_by: Mapped[User] = relationship(back_populates="bookings")

    __table_args__ = (
        CheckConstraint("ticket_count > 0", name="ticket_count_check_more_than_zero"),
    )
