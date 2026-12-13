from datetime import UTC, datetime, timedelta
from itertools import count

from helpers import register_user, seed_event
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

_event_code_counter = count(1)


async def test_book_more_tickets_than_capacity_returns_error(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=5
    )

    response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 6}, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough capacity"


async def test_book_more_tickets_than_remaining_capacity_returns_error(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=10
    )
    other_headers, _ = await register_user(async_client)

    first = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 7}, headers=other_headers
    )
    response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 4}, headers=headers
    )

    assert first.status_code == 201
    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough capacity"


async def test_book_past_event_returns_error(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        starts_at=datetime.now(UTC) - timedelta(hours=2),
    )

    response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 1}, headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


async def test_book_future_event_returns_created(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        starts_at=datetime.now(UTC) + timedelta(days=1),
    )

    response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 2}, headers=headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["tickets"] == 2
    assert body["status"] == "confirmed"


async def test_book_returns_enriched_booking(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    starts_at = datetime.now(UTC) + timedelta(days=1)
    event = await seed_event(
        session,
        user_id,
        event_code=next(_event_code_counter),
        name="Summer Beats",
        venue="Mumbai Dome",
        ticket_price=50.0,
        starts_at=starts_at,
        capacity=100,
    )

    response = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 3}, headers=headers
    )

    assert response.status_code == 201
    body = response.json()

    assert body["id"]
    assert body["tickets"] == 3
    assert body["total_price"] == 150.0
    assert body["status"] == "confirmed"
    assert body["created_at"]
    assert body["updated_at"]
    assert body["deleted_at"] is None

    assert body["event"]["id"] == str(event.id)
    assert body["event"]["event_code"] == event.event_code
    assert body["event"]["name"] == "Summer Beats"
    assert body["event"]["venue"] == "Mumbai Dome"
    assert body["event"]["starts_at"] == starts_at.isoformat()
    assert body["event"]["ticket_price"] == 50.0
    # The nested event must carry its remaining seats (100 − 3).
    assert body["event"]["seats_remaining"] == 97

    assert body["booked_by"]["id"] == str(user_id)
    assert body["booked_by"]["name"]


async def test_list_bookings_fills_remaining_seats(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    _headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=50
    )
    other_headers, _ = await register_user(async_client)
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 5}, headers=other_headers
    )
    assert booked.status_code == 201

    response = await async_client.get("/bookings/me", headers=other_headers)

    assert response.status_code == 200
    (booking,) = response.json()
    assert booking["event"]["id"] == str(event.id)
    assert booking["event"]["seats_remaining"] == 45


async def test_cancel_booking_fills_remaining_seats(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=50
    )
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 5}, headers=headers
    )
    assert booked.status_code == 201
    booking_id = booked.json()["id"]

    response = await async_client.post(f"/bookings/{booking_id}/cancel", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "cancelled"
    # Cancelled seats go back on sale.
    assert body["event"]["seats_remaining"] == 50


async def test_cancel_booking_after_event_starts_returns_error(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(session, user_id, event_code=next(_event_code_counter))
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 1}, headers=headers
    )

    event.starts_at = datetime.now(UTC) - timedelta(hours=1)
    session.add(event)
    await session.commit()

    booking_id = booked.json()["id"]
    response = await async_client.post(
        f"/bookings/{booking_id}/cancel", headers=headers
    )

    assert booked.status_code == 201
    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


async def test_cancel_booking_by_non_owner_returns_403(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    owner_headers, owner_id = await register_user(async_client)
    event = await seed_event(session, owner_id, event_code=next(_event_code_counter))
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 1}, headers=owner_headers
    )
    other_headers, _ = await register_user(async_client)

    booking_id = booked.json()["id"]
    response = await async_client.post(
        f"/bookings/{booking_id}/cancel", headers=other_headers
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Not the booking owner"


async def test_cancel_booking_twice_returns_booking_without_error(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(session, user_id, event_code=next(_event_code_counter))
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 2}, headers=headers
    )
    booking_id = booked.json()["id"]

    first = await async_client.post(f"/bookings/{booking_id}/cancel", headers=headers)
    second = await async_client.post(f"/bookings/{booking_id}/cancel", headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["id"] == booking_id
    assert second.json()["status"] == "cancelled"
    assert second.json()["deleted_at"] is not None


async def test_housefull_event_allows_new_booking_after_cancellation(
    async_client: AsyncClient, session: AsyncSession
) -> None:
    headers, user_id = await register_user(async_client)
    event = await seed_event(
        session, user_id, event_code=next(_event_code_counter), capacity=2
    )
    booked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 2}, headers=headers
    )

    other_headers, _ = await register_user(async_client)
    rejected = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 2}, headers=other_headers
    )

    booking_id = booked.json()["id"]
    cancelled = await async_client.post(
        f"/bookings/{booking_id}/cancel", headers=headers
    )
    rebooked = await async_client.post(
        f"/events/{event.id}/book", json={"tickets": 2}, headers=other_headers
    )

    assert booked.status_code == 201
    assert rejected.status_code == 409
    assert cancelled.status_code == 200
    assert rebooked.status_code == 201
    assert rebooked.json()["tickets"] == 2
    assert rebooked.json()["status"] == "confirmed"
    assert rebooked.json()["id"] != booking_id
