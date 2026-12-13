from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.exc import IntegrityError

from api.db.models import Event
from api.dto.event import EventCreate, EventFilters, EventUpdate
from api.exceptions.event import (
    DuplicateEventCode,
    EventAlreadyStarted,
    EventConstraintViolation,
    EventDoesNotExist,
    EventError,
    EventNotOwned,
)
from api.repositories.booking import BookingRepoProtocol
from api.repositories.event import EventRepoProtocol

UNIQUE_VIOLATION_SQLSTATE = "23505"


class EventService:
    def __init__(
        self,
        event_repo: EventRepoProtocol,
        booking_repo: BookingRepoProtocol,
    ):
        self._event_repo = event_repo
        self._booking_repo = booking_repo

    async def create_event(self, owner_id: UUID, data: EventCreate) -> Event:
        try:
            return await self._event_repo.create(user_id=owner_id, **data.model_dump())
        except IntegrityError as exc:
            raise self._map_integrity_error(exc) from exc

    async def list_events(self) -> list[tuple[Event, int]]:
        return await self._event_repo.list()

    async def search_events(self, filters: EventFilters) -> list[tuple[Event, int]]:
        return await self._event_repo.list(**filters.model_dump(exclude_none=True))

    async def seats_remaining(self, event: Event) -> int:
        booked = await self._booking_repo.confirmed_ticket_count(event.id)
        return max(event.capacity - booked, 0)

    async def update_event(
        self, event_id: UUID, owner_id: UUID, data: EventUpdate
    ) -> Event:
        event = await self._get_active_event_or_raise(event_id)
        self._ensure_owner(event, owner_id)
        try:
            return await self._event_repo.update(
                event, **data.model_dump(exclude_none=True)
            )
        except IntegrityError as exc:
            raise self._map_integrity_error(exc) from exc

    async def delete_event(self, event_id: UUID, owner_id: UUID) -> None:
        event = await self._get_active_event_or_raise(event_id)
        self._ensure_owner(event, owner_id)
        await self._event_repo.delete(event)

    async def add_seats(self, event_id: UUID, owner_id: UUID, seats: int) -> Event:
        event = await self._get_active_event_or_raise(event_id)
        self._ensure_owner(event, owner_id)
        self._ensure_not_started(event)
        return await self._event_repo.update(event, capacity=event.capacity + seats)

    def _ensure_not_started(self, event: Event) -> None:
        if event.starts_at <= datetime.now(UTC):
            raise EventAlreadyStarted

    async def _get_active_event_or_raise(self, event_id: UUID) -> Event:
        event = await self._event_repo.get(event_id)
        if event is None:
            raise EventDoesNotExist
        return event

    def _ensure_owner(self, event: Event, owner_id: UUID) -> None:
        if event.user_id != owner_id:
            raise EventNotOwned

    def _map_integrity_error(self, exc: IntegrityError) -> EventError:
        if self._sqlstate(exc) == UNIQUE_VIOLATION_SQLSTATE:
            return DuplicateEventCode()
        return EventConstraintViolation()

    def _sqlstate(self, exc: IntegrityError) -> str | None:
        orig = exc.orig
        sqlstate = getattr(orig, "sqlstate", None)
        if sqlstate is None:
            sqlstate = getattr(getattr(orig, "diag", None), "sqlstate", None)
        return sqlstate
