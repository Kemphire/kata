from datetime import UTC, datetime, timedelta
from itertools import count
from uuid import uuid4

from helpers import register_user, seed_admin_user, seed_event
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import EventCategory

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


async def test_create_event_returns_created_event(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, _ = await seed_admin_user(async_client, session)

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
    _, user_id = await register_user(async_client)
    base = datetime.now(UTC)
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Later",
        starts_at=base + timedelta(days=3),
    )
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Sooner",
        starts_at=base + timedelta(days=1),
    )

    response = await async_client.get("/events")

    assert response.status_code == 200
    assert [event["name"] for event in response.json()] == ["Sooner", "Later"]


async def test_list_events_includes_seats_remaining(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=100
    )

    book_response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 3}, headers=headers
    )
    response = await async_client.get("/events")

    assert book_response.status_code == 201
    assert response.status_code == 200
    assert response.json()[0]["seats_remaining"] == 97


async def test_list_events_excludes_soft_deleted_events(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    kept = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Kept"
    )
    deleted = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Deleted"
    )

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
    _, user_id = await register_user(async_client)
    match = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Summer Beats"
    )
    await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Winter Gala"
    )

    response = await async_client.get("/events/search", params={"name": "summer"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_venue_case_insensitive(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await register_user(async_client)
    match = await seed_event(
        session, user_id, event_code=next(_event_code_counter), venue="Mumbai Dome"
    )
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Other",
        venue="Delhi Arena",
    )

    response = await async_client.get("/events/search", params={"venue": "mumbai"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_category(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await register_user(async_client)
    match = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Match",
        category=EventCategory.SPORTS,
    )
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Other",
        category=EventCategory.CONFERENCE,
    )

    response = await async_client.get("/events/search", params={"category": "sports"})

    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [str(match.id)]


async def test_search_filters_by_price_range_inclusive(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await register_user(async_client)
    cheap = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Cheap",
        ticket_price=10.0,
    )
    mid = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Mid",
        ticket_price=50.0,
    )
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Pricey",
        ticket_price=100.0,
    )

    response = await async_client.get(
        "/events/search", params={"min_price": 10.0, "max_price": 50.0}
    )

    assert response.status_code == 200
    assert {event["id"] for event in response.json()} == {str(cheap.id), str(mid.id)}


async def test_search_filters_by_date_range(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, user_id = await register_user(async_client)
    base = datetime.now(UTC)
    early = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Early",
        starts_at=base + timedelta(days=1),
    )
    late = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Late",
        starts_at=base + timedelta(days=10),
    )
    await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Outside",
        starts_at=base + timedelta(days=30),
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
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Original Event",
    )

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
    _, owner_id = await register_user(async_client)
    event = await seed_event(
        session, owner_id, event_code=next(_event_code_counter), name="Owned Event"
    )
    other_headers, _ = await seed_admin_user(async_client, session)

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
    _, owner_id = await register_user(async_client)
    event = await seed_event(
        session, owner_id, event_code=next(_event_code_counter), name="Owned Event"
    )
    other_headers, _ = await seed_admin_user(async_client, session)

    response = await async_client.delete(f"/events/{event.id}", headers=other_headers)

    assert response.status_code == 403
    assert response.json()["detail"] == "Not the event owner"


async def test_update_event_with_unknown_id_returns_404(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, _ = await seed_admin_user(async_client, session)

    response = await async_client.put(
        f"/events/{uuid4()}", json={"name": "Ghost Event"}, headers=headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


async def test_delete_event_with_unknown_id_returns_404(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, _ = await seed_admin_user(async_client, session)

    response = await async_client.delete(f"/events/{uuid4()}", headers=headers)

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


async def test_update_deleted_event_returns_404(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Doomed Event"
    )

    delete_response = await async_client.delete(f"/events/{event.id}", headers=headers)
    response = await async_client.put(
        f"/events/{event.id}", json={"name": "Updated Event"}, headers=headers
    )

    assert delete_response.status_code == 204
    assert response.status_code == 404


async def test_update_to_existing_event_code_returns_409(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    first = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Event A"
    )
    second = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Event B"
    )

    response = await async_client.put(
        f"/events/{first.id}", json={"event_code": second.event_code}, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


async def test_delete_event_returns_204(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Event 1"
    )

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
    headers, user_id = await seed_admin_user(async_client, session)
    await seed_event(
        session,
        user_id,
        event_code=int(EVENT_POST_PAYLOAD["event_code"]),
    )

    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


async def test_add_seats_increases_capacity(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Growing Event",
        capacity=100,
    )

    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 50}, headers=headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event.id)
    assert body["capacity"] == 150
    assert body["name"] == "Growing Event"


async def test_add_seats_to_deleted_event_returns_404(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Doomed Event"
    )

    delete_response = await async_client.delete(f"/events/{event.id}", headers=headers)
    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 10}, headers=headers
    )

    assert delete_response.status_code == 204
    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


async def test_add_seats_to_past_event_returns_409(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Past Event",
        starts_at=datetime.now(UTC) - timedelta(hours=2),
    )

    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 10}, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


async def test_add_seats_by_non_owner_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _, owner_id = await register_user(async_client)
    event = await seed_event(
        session, owner_id, event_code=next(_event_code_counter), name="Owned Event"
    )
    other_headers, _ = await seed_admin_user(async_client, session)

    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 10}, headers=other_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Not the event owner"


async def test_create_event_as_admin_returns_created_event(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, _ = await seed_admin_user(async_client, session)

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


async def test_create_event_by_non_admin_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, _ = await register_user(async_client)

    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )

    assert response.status_code == 403


async def test_update_event_as_admin_returns_updated_event(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, admin_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session,
        admin_id,
        event_code=next(_event_code_counter),
        name="Original Event",
    )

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


async def test_update_event_by_non_admin_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Owned Event"
    )

    response = await async_client.put(
        f"/events/{event.id}",
        json={"name": "Updated Event"},
        headers=headers,
    )

    assert response.status_code == 403


async def test_delete_event_as_admin_returns_204(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, admin_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session, admin_id, event_code=next(_event_code_counter), name="Event 1"
    )

    response = await async_client.delete(f"/events/{event.id}", headers=headers)

    assert response.status_code == 204


async def test_delete_event_by_non_admin_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Owned Event"
    )

    response = await async_client.delete(f"/events/{event.id}", headers=headers)

    assert response.status_code == 403


async def test_add_seats_as_admin_increases_capacity(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, admin_id = await seed_admin_user(async_client, session)
    event = await seed_event(
        session,
        admin_id,
        event_code=next(_event_code_counter),
        name="Growing Event",
        capacity=100,
    )

    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 50}, headers=headers
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == str(event.id)
    assert body["capacity"] == 150
    assert body["name"] == "Growing Event"


async def test_add_seats_by_non_admin_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), name="Owned Event"
    )

    response = await async_client.post(
        f"/events/{event.id}/add-seats", json={"seats": 10}, headers=headers
    )

    assert response.status_code == 403
