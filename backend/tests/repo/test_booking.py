from datetime import UTC, datetime, timedelta
from itertools import count
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Bookings, BookingStatus, Events, Users
from api.repositories.booking import BookingRepository

_event_code_counter = count(1)


@pytest.fixture
def repo(session: AsyncSession) -> BookingRepository:
    return BookingRepository(session)


@pytest.fixture
async def user(session: AsyncSession) -> Users:
    u = Users(
        name="Booking User", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    session.add(u)
    await session.commit()
    await session.refresh(u)
    return u


async def _seed_event(
    session: AsyncSession, user: Users, *, capacity: int = 100
) -> Events:
    event = Events(
        event_code=next(_event_code_counter) + 900,
        name="Booking Event",
        category="concert",
        ticket_price=25.0,
        venue="Pune Arena",
        starts_at=datetime.now(UTC) + timedelta(days=1),
        capacity=capacity,
        user_id=user.id,
    )
    session.add(event)
    await session.commit()
    await session.refresh(event)
    return event


async def _seed_booking(
    repo: BookingRepository, event: Events, user: Users, *, tickets: int = 2
) -> Bookings:

    booking = await repo.create(
        event_id=event.id,
        booked_by_id=user.id,
        ticket_count=tickets,
        total_price=event.ticket_price * tickets,
    )
    assert booking
    return booking


async def test_create_persists_booking(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)

    booking = await _seed_booking(repo, event, user, tickets=3)

    assert booking.id is not None
    assert booking.event_id == event.id
    assert booking.booked_by_id == user.id
    assert booking.ticket_count == 3
    assert booking.total_price == 75.0
    assert booking.status == BookingStatus.CONFIRMED
    assert booking.deleted_at is None

    persisted = await session.get(Bookings, booking.id)
    assert persisted is not None
    assert persisted.ticket_count == 3


async def test_get_returns_booking_by_id(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)
    created = await _seed_booking(repo, event, user)

    fetched = await repo.get(created.id)

    assert fetched is not None
    assert fetched.id == created.id


async def test_get_returns_none_for_unknown_id(repo: BookingRepository) -> None:
    assert await repo.get(uuid4()) is None


async def test_get_returns_cancelled_booking(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)
    created = await _seed_booking(repo, event, user)
    await repo.update(
        created, status=BookingStatus.CANCELLED, deleted_at=datetime.now(UTC)
    )

    fetched = await repo.get(created.id)

    assert fetched is not None
    assert fetched.status == BookingStatus.CANCELLED
    assert fetched.deleted_at is not None


async def test_get_eager_loads_event_and_booked_by(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)
    created = await _seed_booking(repo, event, user)

    fetched = await repo.get(created.id)
    assert fetched

    assert fetched.event.id == event.id
    assert fetched.booked_by.id == user.id


async def test_list_for_user_returns_only_own_bookings(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    other = Users(
        name="Other User", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    session.add(other)
    await session.commit()
    await session.refresh(other)

    event = await _seed_event(session, user)
    mine = await _seed_booking(repo, event, user, tickets=1)
    theirs = await _seed_booking(repo, event, other, tickets=2)

    bookings = await repo.list_for_user(user.id)

    assert [b.id for b in bookings] == [mine.id]
    assert all(b.booked_by_id == user.id for b in bookings)
    assert theirs.booked_by_id == other.id


async def test_update_cancels_booking_and_sets_deleted_at(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)
    booking = await _seed_booking(repo, event, user)

    cancelled = await repo.update(
        booking, status=BookingStatus.CANCELLED, deleted_at=datetime.now(UTC)
    )
    assert cancelled

    assert cancelled.status == BookingStatus.CANCELLED
    assert cancelled.deleted_at is not None

    persisted = await session.get(Bookings, booking.id)
    assert persisted
    assert persisted.status == BookingStatus.CANCELLED
    assert persisted.deleted_at is not None


async def test_confirmed_ticket_count_sums_confirmed_bookings_only(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)
    await _seed_booking(repo, event, user, tickets=2)
    await _seed_booking(repo, event, user, tickets=3)
    cancelled = await _seed_booking(repo, event, user, tickets=5)
    await repo.update(
        cancelled, status=BookingStatus.CANCELLED, deleted_at=datetime.now(UTC)
    )

    assert await repo.confirmed_ticket_count(event.id) == 5


async def test_confirmed_ticket_count_is_zero_for_event_without_bookings(
    repo: BookingRepository, user: Users, session: AsyncSession
) -> None:
    event = await _seed_event(session, user)

    assert await repo.confirmed_ticket_count(event.id) == 0
