from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi import FastAPI
from httpx import AsyncClient
from sqlalchemy.exc import IntegrityError

from api.core.deps import get_settings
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

EVENT_CODE = 776


async def register_and_get_auth_headers(async_client: AsyncClient) -> dict[str, str]:
    response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _make_event(user_id: UUID, event_code: int) -> Events:
    return Events(
        event_code=event_code,
        name="Event 1",
        category=EventCategory.CONCERT,
        ticket_price=45.0,
        venue="New Delhi",
        starts_at=datetime.now(),
        capacity=100,
        user_id=user_id,
    )


async def _seed_user(session) -> Users:
    user = Users(
        name="Event Owner", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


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

    response = await async_client.put(
        f"/events/{uuid4()}",
        json={"name": "Updated Event", "capacity": 50},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Updated Event"
    assert body["capacity"] == 50


async def test_delete_event_returns_204(async_client: AsyncClient) -> None:
    headers = await register_and_get_auth_headers(async_client)

    response = await async_client.delete(f"/events/{uuid4()}", headers=headers)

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


async def test_create_event_with_tampered_token_returns_401(
    async_client: AsyncClient,
) -> None:
    headers = await register_and_get_auth_headers(async_client)
    token = headers["Authorization"].removeprefix("Bearer ")

    response = await async_client.post(
        "/events",
        json=EVENT_POST_PAYLOAD,
        headers={"Authorization": f"Bearer {token}x"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


async def test_create_event_with_expired_token_returns_401(
    async_client: AsyncClient,
) -> None:
    now = datetime.now(UTC)
    expired_token = jwt.encode(
        payload={
            "sub": str(uuid4()),
            "name": REGISTER_PAYLOAD["name"],
            "email": REGISTER_PAYLOAD["email"],
            "iat": int((now - timedelta(hours=2)).timestamp()),
            "exp": int((now - timedelta(hours=1)).timestamp()),
        },
        key=get_settings().jwt_secret,
        algorithm="HS256",
    )

    response = await async_client.post(
        "/events",
        json=EVENT_POST_PAYLOAD,
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Token has expired"


async def test_conflict_on_duplicate_event_code(
    async_client: AsyncClient, app: FastAPI
) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        session.add(_make_event(user.id, event_code=EVENT_CODE))
        await session.commit()

    async with session_factory() as session:
        other_user = await _seed_user(session)
        session.add(_make_event(other_user.id, event_code=EVENT_CODE))
        with pytest.raises(IntegrityError):
            await session.commit()


async def test_distinct_event_codes_can_be_created(app: FastAPI) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        session.add(_make_event(user.id, event_code=777))
        session.add(_make_event(user.id, event_code=778))
        await session.commit()


async def test_deleted_event_code_can_be_reused(app: FastAPI) -> None:
    session_factory = app.state.session_factory

    async with session_factory() as session:
        user = await _seed_user(session)
        event = _make_event(user.id, event_code=EVENT_CODE)
        session.add(event)
        await session.commit()
        event.deleted_at = datetime.now()
        await session.commit()

    async with session_factory() as session:
        other_user = await _seed_user(session)
        session.add(_make_event(other_user.id, event_code=EVENT_CODE))
        await session.commit()
