from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from api.db.models import Booking, BookingStatus


class BookingRepoProtocol(Protocol):
    async def create(
        self,
        *,
        event_id: UUID,
        booked_by_id: UUID,
        ticket_count: int,
        total_price: float,
    ) -> Booking: ...

    async def get(self, booking_id: UUID) -> Booking | None: ...

    async def list_for_user(self, user_id: UUID) -> list[Booking]: ...

    async def update(self, booking: Booking, **changes: Any) -> Booking: ...

    async def confirmed_ticket_count(self, event_id: UUID) -> int: ...


class BookingRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(
        self,
        *,
        event_id: UUID,
        booked_by_id: UUID,
        ticket_count: int,
        total_price: float,
    ) -> Booking:
        booking = Booking(
            event_id=event_id,
            booked_by_id=booked_by_id,
            ticket_count=ticket_count,
            total_price=total_price,
        )
        self._session.add(booking)
        await self._session.commit()
        await self._session.refresh(booking, attribute_names=["event", "booked_by"])
        return booking

    async def get(self, booking_id: UUID) -> Booking | None:
        stmt = (
            select(Booking)
            .where(Booking.id == booking_id)
            .options(
                joinedload(Booking.event),
                joinedload(Booking.booked_by),
            )
        )
        return await self._session.scalar(stmt)

    async def list_for_user(self, user_id: UUID) -> list[Booking]:
        stmt = (
            select(Booking)
            .where(Booking.booked_by_id == user_id)
            .options(
                joinedload(Booking.event),
                joinedload(Booking.booked_by),
            )
            .order_by(Booking.created_at.desc())
        )
        return list(await self._session.scalars(stmt))

    async def update(self, booking: Booking, **changes: Any) -> Booking:
        for field, value in changes.items():
            setattr(booking, field, value)
        await self._session.commit()
        await self._session.refresh(
            booking, attribute_names=["event", "booked_by", "updated_at"]
        )
        return booking

    async def confirmed_ticket_count(self, event_id: UUID) -> int:
        stmt = select(func.coalesce(func.sum(Booking.ticket_count), 0)).where(
            Booking.event_id == event_id,
            Booking.status == BookingStatus.CONFIRMED,
            Booking.deleted_at.is_(None),
        )
        count = await self._session.scalar(stmt)

        if not count:
            return 0

        return count
