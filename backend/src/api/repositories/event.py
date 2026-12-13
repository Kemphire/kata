import builtins
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Booking, BookingStatus, Event, EventCategory


class EventRepoProtocol(Protocol):
    async def create(
        self,
        *,
        user_id: UUID,
        event_code: int,
        name: str,
        category: EventCategory,
        ticket_price: float,
        venue: str,
        starts_at: datetime,
        capacity: int,
    ) -> Event: ...

    async def get(self, event_id: UUID) -> Event | None: ...

    async def get_for_update(self, event_id: UUID) -> Event | None: ...

    async def list(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: EventCategory | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        starts_after: datetime | None = None,
        starts_before: datetime | None = None,
    ) -> builtins.list[tuple[Event, int]]: ...

    async def update(self, event: Event, **changes: Any) -> Event: ...

    async def delete(self, event: Event) -> None: ...


class EventRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(
        self,
        *,
        user_id: UUID,
        event_code: int,
        name: str,
        category: EventCategory,
        ticket_price: float,
        venue: str,
        starts_at: datetime,
        capacity: int,
    ) -> Event:
        event = Event(
            user_id=user_id,
            event_code=event_code,
            name=name,
            category=category,
            ticket_price=ticket_price,
            venue=venue,
            starts_at=starts_at,
            capacity=capacity,
        )
        self._session.add(event)
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def get(self, event_id: UUID) -> Event | None:
        stmt = select(Event).where(
            Event.id == event_id,
            Event.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def get_for_update(self, event_id: UUID) -> Event | None:
        stmt = (
            select(Event)
            .where(
                Event.id == event_id,
                Event.deleted_at.is_(None),
            )
            .with_for_update()
        )
        return await self._session.scalar(stmt)

    async def list(
        self,
        *,
        name: str | None = None,
        venue: str | None = None,
        category: EventCategory | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        starts_after: datetime | None = None,
        starts_before: datetime | None = None,
    ) -> builtins.list[tuple[Event, int]]:
        conditions: list[Any] = [Event.deleted_at.is_(None)]
        if name is not None:
            conditions.append(Event.name.ilike(f"%{name}%"))
        if venue is not None:
            conditions.append(Event.venue.ilike(f"%{venue}%"))
        if category is not None:
            conditions.append(Event.category == category)
        if min_price is not None:
            conditions.append(Event.ticket_price >= min_price)
        if max_price is not None:
            conditions.append(Event.ticket_price <= max_price)
        if starts_after is not None:
            conditions.append(Event.starts_at > starts_after)
        if starts_before is not None:
            conditions.append(Event.starts_at < starts_before)
        stmt = (
            select(Event, func.coalesce(func.sum(Booking.ticket_count), 0))
            .outerjoin(
                Booking,
                (Booking.event_id == Event.id)
                & (Booking.status == BookingStatus.CONFIRMED)
                & (Booking.deleted_at.is_(None)),
            )
            .where(*conditions)
            .group_by(Event.id)
            .order_by(Event.starts_at)
        )
        rows = await self._session.execute(stmt)
        return [(event, booked) for event, booked in rows]

    async def update(self, event: Event, **changes: Any) -> Event:
        for field, value in changes.items():
            setattr(event, field, value)
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def delete(self, event: Event) -> None:
        event.deleted_at = datetime.now(UTC)
        await self._session.commit()
