from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI
from httpx import AsyncClient

from api.db.models import EventCategory, Events, Users

EVENT_POST_PAYLOAD = {
    "event_code": 776,
    "name": "Event 1",
    "category": "concert",
    "ticket_price": 45,
    "venue": "New Delhi",
    "starts_at": datetime.now().isoformat(),
    "capacity": 100,
}

REGISTER_PAYLOAD = {
    "name": "Event Owner",
    "email": "owner@example.com",
    "password": "secret123",
}


async def register_and_get_auth_headers(async_client: AsyncClient) -> dict[str, str]:
    response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def _seed_user(session) -> Users:
    user = Users(
        name="Event Owner", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def _create_event(async_client: AsyncClient, headers: dict[str, str]) -> dict:
    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )
    assert response.status_code == 201
    return response.json()


async def test_create_event_returns_created_event(async_client: AsyncClient) -> None:
    headers = await register_and_get_auth_headers(async_client)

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


async def test_search_events_returns_empty_list(async_client: AsyncClient) -> None:
    response = await async_client.get("/events", params={"name": "Event 1"})

    assert response.status_code == 200
    assert response.json() == []


async def test_update_event_returns_updated_event(async_client: AsyncClient) -> None:
    headers = await register_and_get_auth_headers(async_client)
    created = await _create_event(async_client, headers)

    response = await async_client.put(
        f"/events/{created['id']}",
        json={"name": "Updated Event", "capacity": 50},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Updated Event"
    assert body["capacity"] == 50


async def test_delete_event_returns_204(async_client: AsyncClient) -> None:
    headers = await register_and_get_auth_headers(async_client)
    created = await _create_event(async_client, headers)

    response = await async_client.delete(f"/events/{created['id']}", headers=headers)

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
    async_client: AsyncClient, app: FastAPI
) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        session.add(
            Events(
                event_code=EVENT_POST_PAYLOAD.get("event_code", 776),
                name="Event 1",
                category=EventCategory.CONCERT,
                ticket_price=45.0,
                venue="New Delhi",
                starts_at=datetime.now(UTC),
                capacity=100,
                user_id=user.id,
            )
        )
        await session.commit()

    headers = await register_and_get_auth_headers(async_client)
    response = await async_client.post(
        "/events", json=EVENT_POST_PAYLOAD, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"
