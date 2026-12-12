import builtins
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import EventCategory, Events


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
    ) -> Events: ...

    async def get(self, event_id: UUID) -> Events | None: ...

    async def get_for_update(self, event_id: UUID) -> Events | None: ...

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
    ) -> builtins.list[Events]: ...

    async def update(self, event: Events, **changes: Any) -> Events: ...

    async def delete(self, event: Events) -> None: ...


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
    ) -> Events:
        event = Events(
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

    async def get(self, event_id: UUID) -> Events | None:
        stmt = select(Events).where(
            Events.id == event_id,
            Events.deleted_at.is_(None),
        )
        return await self._session.scalar(stmt)

    async def get_for_update(self, event_id: UUID) -> Events | None:
        stmt = (
            select(Events)
            .where(
                Events.id == event_id,
                Events.deleted_at.is_(None),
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
    ) -> builtins.list[Events]:
        conditions = [Events.deleted_at.is_(None)]
        if name is not None:
            conditions.append(Events.name.ilike(f"%{name}%"))
        if venue is not None:
            conditions.append(Events.venue.ilike(f"%{venue}%"))
        if category is not None:
            conditions.append(Events.category == category)
        if min_price is not None:
            conditions.append(Events.ticket_price >= min_price)
        if max_price is not None:
            conditions.append(Events.ticket_price <= max_price)
        if starts_after is not None:
            conditions.append(Events.starts_at > starts_after)
        if starts_before is not None:
            conditions.append(Events.starts_at < starts_before)
        stmt = select(Events).where(*conditions).order_by(Events.starts_at)
        return list(await self._session.scalars(stmt))

    async def update(self, event: Events, **changes: Any) -> Events:
        for field, value in changes.items():
            setattr(event, field, value)
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def delete(self, event: Events) -> None:
        event.deleted_at = datetime.now(UTC)
        await self._session.commit()
