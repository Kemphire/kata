from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Event, EventCategory, Role, Permission, UserRole


async def register_user(async_client: AsyncClient) -> tuple[dict[str, str], UUID]:
    payload = {
        "name": "Test User",
        "email": f"{uuid4()}@example.com",
        "password": "secret123",
    }
    response = await async_client.post("/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    headers = {"Authorization": f"Bearer {body['access_token']}"}
    return headers, UUID(body["id"])


async def seed_event(
    session: AsyncSession,
    user_id: UUID,
    *,
    event_code: int,
    name: str = "Event 1",
    category: EventCategory = EventCategory.CONCERT,
    ticket_price: float = 45.0,
    venue: str = "New Delhi",
    starts_at: datetime | None = None,
    capacity: int = 100,
) -> Event:
    event = Event(
        event_code=event_code,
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

async def seed_admin_user(
    async_client: AsyncClient, session: AsyncSession
) -> tuple[dict[str, str], UUID]:
    headers, user_id = await register_user(async_client)

    role = Role(name="admin")
    role.permissions.append(Permission(resource="*", action="*"))
    session.add(role)
    await session.flush()

    session.add(UserRole(user_id=user_id, role_id=role.id))
    await session.commit()

    return headers, user_id
