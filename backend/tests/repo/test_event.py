from datetime import UTC, datetime, timedelta
from itertools import count
from uuid import uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Booking, BookingStatus, Event, EventCategory, User
from api.repositories.event import EventRepository

_event_code_counter = count(1)


@pytest.fixture
def repo(session: AsyncSession) -> EventRepository:
    return EventRepository(session)


@pytest.fixture
async def user(session: AsyncSession) -> User:
    u = User(name="Event Owner", email=f"{uuid4()}@example.com", password_hash="hashed")
    session.add(u)
    await session.commit()
    await session.refresh(u)
    return u


def _event_kwargs(
    user: User,
    *,
    name: str = "Event 1",
    category: EventCategory = EventCategory.CONCERT,
    ticket_price: float = 45.0,
    venue: str = "New Delhi",
    starts_at: datetime | None = None,
    capacity: int = 100,
) -> dict:
    return {
        "user_id": user.id,
        "event_code": next(_event_code_counter) + 700,
        "name": name,
        "category": category,
        "ticket_price": ticket_price,
        "venue": venue,
        "starts_at": starts_at or datetime.now(UTC) + timedelta(days=1),
        "capacity": capacity,
    }


async def test_create_persists_event(
    repo: EventRepository, user: User, session: AsyncSession
) -> None:
    event = await repo.create(**_event_kwargs(user, name="Launch Party"))

    assert event.id is not None
    assert event.user_id == user.id
    assert event.name == "Launch Party"
    assert event.category == EventCategory.CONCERT
    assert event.ticket_price == 45.0
    assert event.venue == "New Delhi"
    assert event.capacity == 100
    assert event.deleted_at is None

    persisted = await session.get(Event, event.id)
    assert persisted is not None
    assert persisted.name == "Launch Party"


async def test_get_returns_event_by_id(repo: EventRepository, user: User) -> None:
    created = await repo.create(**_event_kwargs(user))

    fetched = await repo.get(created.id)

    assert fetched is not None
    assert fetched.id == created.id


async def test_get_returns_none_for_unknown_id(repo: EventRepository) -> None:
    assert await repo.get(uuid4()) is None


async def test_list_with_booked_counts_returns_confirmed_ticket_totals(
    repo: EventRepository, user: User, session: AsyncSession
) -> None:
    event = await repo.create(**_event_kwargs(user, capacity=100))

    confirmed_1 = Booking(
        event_id=event.id,
        booked_by_id=user.id,
        ticket_count=2,
        total_price=event.ticket_price * 2,
        status=BookingStatus.CONFIRMED,
    )
    confirmed_2 = Booking(
        event_id=event.id,
        booked_by_id=user.id,
        ticket_count=3,
        total_price=event.ticket_price * 3,
        status=BookingStatus.CONFIRMED,
    )
    cancelled = Booking(
        event_id=event.id,
        booked_by_id=user.id,
        ticket_count=5,
        total_price=event.ticket_price * 5,
        status=BookingStatus.CANCELLED,
        deleted_at=datetime.now(UTC),
    )
    session.add_all([confirmed_1, confirmed_2, cancelled])
    await session.commit()

    results = await repo.list_with_booked_counts()

    assert results == [(event, 5)]


async def test_list_returns_all_active_events(
    repo: EventRepository, user: User
) -> None:
    await repo.create(**_event_kwargs(user, name="Event A"))
    await repo.create(**_event_kwargs(user, name="Event B"))

    events = await repo.list()

    assert {e.name for e in events} == {"Event A", "Event B"}


async def test_list_orders_events_by_starts_at(
    repo: EventRepository, user: User
) -> None:
    base = datetime.now(UTC)
    await repo.create(
        **_event_kwargs(user, name="Later", starts_at=base + timedelta(days=3))
    )
    await repo.create(
        **_event_kwargs(user, name="Middle", starts_at=base + timedelta(days=2))
    )
    await repo.create(
        **_event_kwargs(user, name="Sooner", starts_at=base + timedelta(days=1))
    )

    events = await repo.list()

    assert [e.name for e in events] == ["Sooner", "Middle", "Later"]


async def test_list_excludes_soft_deleted_events(
    repo: EventRepository, user: User
) -> None:
    kept = await repo.create(**_event_kwargs(user, name="Kept"))
    deleted = await repo.create(**_event_kwargs(user, name="Deleted"))
    await repo.delete(deleted)

    events = await repo.list()

    assert [e.id for e in events] == [kept.id]


async def test_list_filters_by_name_case_insensitive(
    repo: EventRepository, user: User
) -> None:
    match = await repo.create(**_event_kwargs(user, name="Summer Beats"))
    await repo.create(**_event_kwargs(user, name="Winter Gala"))

    events = await repo.list(name="summer")

    assert [e.id for e in events] == [match.id]


async def test_list_filters_by_name_partial_match(
    repo: EventRepository, user: User
) -> None:
    match = await repo.create(**_event_kwargs(user, name="Open Mic Night"))
    await repo.create(**_event_kwargs(user, name="Rock Fest"))

    events = await repo.list(name="Mic")

    assert [e.id for e in events] == [match.id]


async def test_list_filters_by_venue(repo: EventRepository, user: User) -> None:
    match = await repo.create(**_event_kwargs(user, venue="Mumbai Dome"))
    await repo.create(**_event_kwargs(user, name="Other", venue="Delhi Arena"))

    events = await repo.list(venue="mumbai")

    assert [e.id for e in events] == [match.id]


async def test_list_filters_by_category(repo: EventRepository, user: User) -> None:
    match = await repo.create(**_event_kwargs(user, category=EventCategory.SPORTS))
    await repo.create(
        **_event_kwargs(user, name="Other", category=EventCategory.CONFERENCE)
    )

    events = await repo.list(category=EventCategory.SPORTS)

    assert [e.id for e in events] == [match.id]


async def test_list_filters_by_price_range_inclusive(
    repo: EventRepository, user: User
) -> None:
    cheap = await repo.create(**_event_kwargs(user, name="Cheap", ticket_price=10.0))
    mid = await repo.create(**_event_kwargs(user, name="Mid", ticket_price=50.0))
    await repo.create(**_event_kwargs(user, name="Pricey", ticket_price=100.0))

    events = await repo.list(min_price=10.0, max_price=50.0)

    assert {e.id for e in events} == {cheap.id, mid.id}


async def test_list_filters_by_min_price_only(
    repo: EventRepository, user: User
) -> None:
    await repo.create(**_event_kwargs(user, name="Cheap", ticket_price=10.0))
    pricey = await repo.create(**_event_kwargs(user, name="Pricey", ticket_price=100.0))

    events = await repo.list(min_price=99.0)

    assert [e.id for e in events] == [pricey.id]


async def test_list_filters_by_starts_after_and_starts_before(
    repo: EventRepository, user: User
) -> None:
    base = datetime.now(UTC)
    early = await repo.create(
        **_event_kwargs(user, name="Early", starts_at=base + timedelta(days=1))
    )
    late = await repo.create(
        **_event_kwargs(user, name="Late", starts_at=base + timedelta(days=10))
    )
    await repo.create(
        **_event_kwargs(user, name="Outside", starts_at=base + timedelta(days=30))
    )

    events = await repo.list(
        starts_after=base,
        starts_before=base + timedelta(days=11),
    )

    assert {e.id for e in events} == {early.id, late.id}


async def test_list_returns_empty_when_no_filters_match(
    repo: EventRepository, user: User
) -> None:
    await repo.create(**_event_kwargs(user, name="Real Event"))

    assert await repo.list(name="nonexistent") == []


async def test_update_changes_and_persists_fields(
    repo: EventRepository, user: User, session: AsyncSession
) -> None:
    event = await repo.create(**_event_kwargs(user, capacity=100))

    updated = await repo.update(event, name="Renamed Event", capacity=25)

    assert updated.name == "Renamed Event"
    assert updated.capacity == 25
    assert updated.ticket_price == event.ticket_price

    persisted = await session.get(Event, event.id)
    assert persisted is not None
    assert persisted.name == "Renamed Event"
    assert persisted.capacity == 25


async def test_update_with_no_changes_returns_event(
    repo: EventRepository, user: User
) -> None:
    event = await repo.create(**_event_kwargs(user, name="Unchanged"))

    updated = await repo.update(event)

    assert updated.id == event.id
    assert updated.name == "Unchanged"


async def test_delete_sets_deleted_at(repo: EventRepository, user: User) -> None:
    event = await repo.create(**_event_kwargs(user))

    assert event.deleted_at is None
    await repo.delete(event)

    assert event.deleted_at is not None


async def test_delete_hides_event_from_get_and_list(
    repo: EventRepository, user: User
) -> None:
    event = await repo.create(**_event_kwargs(user))
    await repo.delete(event)

    assert await repo.get(event.id) is None
    assert await repo.list() == []
