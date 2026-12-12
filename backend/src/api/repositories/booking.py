from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from api.db.models import Bookings, BookingStatus


class BookingRepoProtocol(Protocol):
    async def create(
        self,
        *,
        event_id: UUID,
        booked_by_id: UUID,
        ticket_count: int,
        total_price: float,
    ) -> Bookings: ...

    async def get(self, booking_id: UUID) -> Bookings | None: ...

    async def list_for_user(self, user_id: UUID) -> list[Bookings]: ...

    async def update(self, booking: Bookings, **changes: Any) -> Bookings: ...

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
    ) -> Bookings | None:
        booking = Bookings(
            event_id=event_id,
            booked_by_id=booked_by_id,
            ticket_count=ticket_count,
            total_price=total_price,
        )
        self._session.add(booking)
        await self._session.commit()
        return await self.get(booking.id)

    async def get(self, booking_id: UUID) -> Bookings | None:
        stmt = (
            select(Bookings)
            .where(Bookings.id == booking_id)
            .options(
                joinedload(Bookings.event),
                joinedload(Bookings.booked_by),
            )
        )
        return await self._session.scalar(stmt)

    async def list_for_user(self, user_id: UUID) -> list[Bookings]:
        stmt = (
            select(Bookings)
            .where(Bookings.booked_by_id == user_id)
            .options(
                joinedload(Bookings.event),
                joinedload(Bookings.booked_by),
            )
            .order_by(Bookings.created_at.desc())
        )
        return list(await self._session.scalars(stmt))

    async def update(self, booking: Bookings, **changes: Any) -> Bookings | None:
        for field, value in changes.items():
            setattr(booking, field, value)
        await self._session.commit()
        return await self.get(booking.id)

    async def confirmed_ticket_count(self, event_id: UUID) -> int:
        stmt = select(func.coalesce(func.sum(Bookings.ticket_count), 0)).where(
            Bookings.event_id == event_id,
            Bookings.status == BookingStatus.CONFIRMED,
            Bookings.deleted_at.is_(None),
        )
        count = await self._session.scalar(stmt)

        if not count:
            return 0

        return count
