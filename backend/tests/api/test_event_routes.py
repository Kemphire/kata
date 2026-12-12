from datetime import UTC, datetime, timedelta
from itertools import count
from uuid import UUID, uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import EventCategory, Events

EVENT_POST_PAYLOAD = {
    "event_code": 776,
    "name": "Event 1",
    "category": "concert",
    "ticket_price": 45,
    "venue": "New Delhi",
    "starts_at": datetime.now(UTC).isoformat(),
    "capacity": 100,
}

REGISTER_PAYLOAD = {
    "name": "Event Owner",
    "email": "owner@example.com",
    "password": "secret123",
}

_event_code_counter = count(1)


async def _register_user(
    async_client: AsyncClient,
) -> tuple[dict[str, str], UUID]:
    payload = {**REGISTER_PAYLOAD, "email": f"{uuid4()}@example.com"}
    response = await async_client.post("/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    headers = {"Authorization": f"Bearer {body['access_token']}"}
    return headers, UUID(body["id"])


async def _seed_event(
    session: AsyncSession,
    user_id: UUID,
    *,
    name: str = "Event 1",
    category: EventCategory = EventCategory.CONCERT,
    ticket_price: float = 45.0,
    venue: str = "New Delhi",
    starts_at: datetime | None = None,
    capacity: int = 100,
    event_code: int | None = None,
) -> Events:
    event = Events(
        event_code=event_code if event_code is not None else next(_event_code_counter),
        name=name,
        category=category,
        ticket_price=ticket_price,
        venue=venue,
        starts_at=starts_at or datetime.now(UTC) + timedelta(days=1),
        capacity=capacity,
        user_id=user_id,
    )
    session.add(event)
    await session.commit()
    await session.refresh(event)
    return event


async def test_create_event_returns_created_event(async_client: AsyncClient) -> None:
    headers, _ = await _register_user(async_client)

    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["event_code"] == EVENT_POST_PAYLOAD["event_code"]
    assert body["name"] == EVENT_POST_PAYLOAD["name"]
    assert body["category"] == EVENT_POST_PAYLOAD["category"]
    assert body["ticket_price"] == EVENT_POST_PAYLOAD["ticket_price"]
    assert body["venue"] == EVENT_POST_PAYLOAD["venue"]
    assert body["capacity"] == EVENT_POST_PAYLOAD["capacity"]
    assert body["id"]


async def test_list_events_returns_empty_list(async_client: AsyncClient) -> None:
    response = await async_client.get("/events")

    assert response.status_code == 200
    assert response.json() == []


async def test_list_events_returns_active_events_ordered_by_starts_at(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    base = datetime.now(UTC)
    await _seed_event(
        session, user_id, name="Later", starts_at=base + timedelta(days=3)
    )
    await _seed_event(
        session, user_id, name="Sooner", starts_at=base + timedelta(days=1)
    )

    response = await async_client.get("/events")

    assert response.status_code == 200
    assert [event["name"] for event in response.json()] == ["Sooner", "Later"]


async def test_list_events_excludes_soft_deleted_events(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    kept = await _seed_event(session, user_id, name="Kept")
    deleted = await _seed_event(session, user_id, name="Deleted")

    delete_response = await async_client.delete(
        f"/events/{deleted.id}", headers=headers
    )
    response = await async_client.get("/events")

    assert delete_response.status_code == 204
    assert [event["id"] for event in response.json()] == [str(kept.id)]


async def test_search_events_returns_empty_list(async_client: AsyncClient) -> None:
    response = await async_client.get("/events", params={"name": "Event 1"})

    assert response.status_code == 200
    assert response.json() == []


async def test_search_filters_by_name_case_insensitive_partial(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    match = await _seed_event(session, user_id, name="Summer Beats")
    await _seed_event(session, user_id, name="Winter Gala")

    response = await async_client.get("/events/search", params={"name": "summer"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_venue_case_insensitive(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    match = await _seed_event(session, user_id, venue="Mumbai Dome")
    await _seed_event(session, user_id, name="Other", venue="Delhi Arena")

    response = await async_client.get("/events/search", params={"venue": "mumbai"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_category(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    match = await _seed_event(
        session, user_id, name="Match", category=EventCategory.SPORTS
    )
    await _seed_event(session, user_id, name="Other", category=EventCategory.CONFERENCE)

    response = await async_client.get("/events/search", params={"category": "sports"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_price_range_inclusive(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    cheap = await _seed_event(session, user_id, name="Cheap", ticket_price=10.0)
    mid = await _seed_event(session, user_id, name="Mid", ticket_price=50.0)
    await _seed_event(session, user_id, name="Pricey", ticket_price=100.0)

    response = await async_client.get(
        "/events/search", params={"min_price": 10.0, "max_price": 50.0}
    )

    assert response.status_code == 200
    assert {event["id"] for event in response.json()} == {str(cheap.id), str(mid.id)}


async def test_search_filters_by_date_range(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await _register_user(async_client)
    base = datetime.now(UTC)
    early = await _seed_event(
        session, user_id, name="Early", starts_at=base + timedelta(days=1)
    )
    late = await _seed_event(
        session, user_id, name="Late", starts_at=base + timedelta(days=10)
    )
    await _seed_event(
        session, user_id, name="Outside", starts_at=base + timedelta(days=30)
    )

    response = await async_client.get(
        "/events/search",
        params={
            "starts_after": base.isoformat(),
            "starts_before": (base + timedelta(days=11)).isoformat(),
        },
    )

    assert response.status_code == 200
    assert {event["id"] for event in response.json()} == {str(early.id), str(late.id)}


async def test_update_event_returns_updated_event(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    event = await _seed_event(session, user_id, name="Original Event")

    response = await async_client.put(
        f"/events/{event.id}",
        json={"name": "Updated Event", "capacity": 50},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Updated Event"
    assert body["capacity"] == 50
    assert body["event_code"] == event.event_code


async def test_update_event_by_non_owner_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, owner_id = await _register_user(async_client)
    event = await _seed_event(session, owner_id, name="Owned Event")
    other_headers, _ = await _register_user(async_client)

    response = await async_client.put(
        f"/events/{event.id}",
        json={"name": "Hijacked Event"},
        headers=other_headers,
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Not the event owner"


async def test_delete_event_by_non_owner_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, owner_id = await _register_user(async_client)
    event = await _seed_event(session, owner_id, name="Owned Event")
    other_headers, _ = await _register_user(async_client)

    response = await async_client.delete(f"/events/{event.id}", headers=other_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not the event owner"


async def test_update_event_with_unknown_id_returns_404(
    async_client: AsyncClient,
) -> None:
    headers, _ = await _register_user(async_client)

    response = await async_client.put(
        f"/events/{uuid4()}", json={"name": "Ghost Event"}, headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


async def test_delete_event_with_unknown_id_returns_404(
    async_client: AsyncClient,
) -> None:
    headers, _ = await _register_user(async_client)

    response = await async_client.delete(f"/events/{uuid4()}", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


async def test_update_deleted_event_returns_404(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    event = await _seed_event(session, user_id, name="Doomed Event")

    delete_response = await async_client.delete(f"/events/{event.id}", headers=headers)
    response = await async_client.put(
        f"/events/{event.id}", json={"name": "Updated Event"}, headers=headers
    )

    assert delete_response.status_code == 204
    assert response.status_code == 404


async def test_update_to_existing_event_code_returns_409(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    first = await _seed_event(session, user_id, name="Event A")
    second = await _seed_event(session, user_id, name="Event B")

    response = await async_client.put(
        f"/events/{first.id}", json={"event_code": second.event_code}, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


async def test_delete_event_returns_204(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    event = await _seed_event(session, user_id, name="Event 1")

    response = await async_client.delete(f"/events/{event.id}", headers=headers)

    assert response.status_code == 204


async def test_create_event_without_token_returns_401(
    async_client: AsyncClient,
) -> None:
    response = await async_client.post("/events", json=EVENT_POST_PAYLOAD)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


async def test_create_event_with_malformed_header_returns_401(
    async_client: AsyncClient,
) -> None:
    response = await async_client.post(
        "/events",
        json=EVENT_POST_PAYLOAD,
        headers={"Authorization": "Basic dXNlcjpwYXNz"},
    )

    assert response.status_code == 401


async def test_conflict_on_duplicate_event_code(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await _register_user(async_client)
    await _seed_event(
        session, user_id, event_code=int(EVENT_POST_PAYLOAD["event_code"])
    )

    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
