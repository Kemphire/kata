from datetime import UTC, datetime
from uuid import UUID

from api.db.models import Bookings, BookingStatus, Events
from api.exceptions.booking import (
    BookingDoesNotExist,
    BookingNotOwned,
    EventAlreadyStarted,
    InsufficientCapacity,
)
from api.exceptions.event import EventDoesNotExist
from api.repositories.booking import BookingRepoProtocol
from api.repositories.event import EventRepoProtocol


class BookingService:
    def __init__(
        self,
        booking_repo: BookingRepoProtocol,
        event_repo: EventRepoProtocol,
    ):
        self._booking_repo = booking_repo
        self._event_repo = event_repo

    async def book_event(self, event_id: UUID, user_id: UUID, tickets: int) -> Bookings:
        event = await self._get_event_for_update_or_raise(event_id)
        self._ensure_not_started(event)
        await self._ensure_capacity(event, tickets)
        return await self._booking_repo.create(
            event_id=event.id,
            booked_by_id=user_id,
            ticket_count=tickets,
            total_price=self._total_price(event, tickets),
        )

    async def list_bookings(self, user_id: UUID) -> list[Bookings]:
        return await self._booking_repo.list_for_user(user_id)

    async def cancel_booking(self, booking_id: UUID, user_id: UUID) -> Bookings:
        booking = await self._get_booking_or_raise(booking_id)
        self._ensure_owner(booking, user_id)
        self._ensure_not_started(booking.event)
        if booking.status is BookingStatus.CANCELLED:
            return booking
        return await self._booking_repo.update(
            booking,
            status=BookingStatus.CANCELLED,
            deleted_at=datetime.now(UTC),
        )

    async def _get_event_for_update_or_raise(self, event_id: UUID) -> Events:
        event = await self._event_repo.get_for_update(event_id)
        if event is None:
            raise EventDoesNotExist
        return event

    async def _get_booking_or_raise(self, booking_id: UUID) -> Bookings:
        booking = await self._booking_repo.get(booking_id)
        if booking is None:
            raise BookingDoesNotExist
        return booking

    def _ensure_owner(self, booking: Bookings, user_id: UUID) -> None:
        if booking.booked_by_id != user_id:
            raise BookingNotOwned

    def _ensure_not_started(self, event: Events) -> None:
        if event.starts_at <= datetime.now(UTC):
            raise EventAlreadyStarted

    async def _ensure_capacity(self, event: Events, tickets: int) -> None:
        confirmed = await self._booking_repo.confirmed_ticket_count(event.id)
        if confirmed + tickets > event.capacity:
            raise InsufficientCapacity

    def _total_price(self, event: Events, tickets: int) -> float:
        return event.ticket_price * tickets
