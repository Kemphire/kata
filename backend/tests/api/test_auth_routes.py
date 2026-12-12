import asyncio
import hashlib
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.deps import get_settings

REGISTER_PAYLOAD = {
    "name": "Test User",
    "email": "test@example.com",
    "password": "secret123",
}

LOGIN_PAYLOAD = {
    "email": "test@example.com",
    "password": "secret123",
}


async def test_register_returns_user(
    async_client: AsyncClient,
) -> None:
    response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == REGISTER_PAYLOAD["name"]
    assert body["email"] == REGISTER_PAYLOAD["email"]

    assert body["access_token"]
    assert body["refresh_token"]
    refresh_claims = jwt.decode(
        body["refresh_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )
    assert refresh_claims["sub"] == body["id"]
    assert refresh_claims["typ"] == "refresh"
    assert refresh_claims["refresh_token_value"]


async def test_register_duplicate_email_returns_409(
    async_client: AsyncClient,
) -> None:
    await async_client.post("/auth/register", json=REGISTER_PAYLOAD)

    response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)

    assert response.status_code == 409


async def test_login_returns_valid_access_token(
    async_client: AsyncClient,
) -> None:
    register_response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)

    response = await async_client.post("/auth/login", json=LOGIN_PAYLOAD)

    assert response.status_code == 200
    claims = jwt.decode(
        response.json()["access_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )
    assert claims["sub"] == register_response.json()["id"]
    assert claims["name"] == REGISTER_PAYLOAD["name"]
    assert claims["email"] == REGISTER_PAYLOAD["email"]

    body = response.json()
    assert body["refresh_token"]
    refresh_claims = jwt.decode(
        body["refresh_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )
    assert refresh_claims["sub"] == claims["sub"]
    assert refresh_claims["typ"] == "refresh"
    assert refresh_claims["refresh_token_value"]


async def test_login_with_wrong_password_returns_401(
    async_client: AsyncClient,
) -> None:
    await async_client.post("/auth/register", json=REGISTER_PAYLOAD)

    response = await async_client.post(
        "/auth/login",
        json={**LOGIN_PAYLOAD, "password": "wrong-password"},
    )

    assert response.status_code == 401


async def test_login_with_unknown_email_returns_401(
    async_client: AsyncClient,
) -> None:
    response = await async_client.post("/auth/login", json=LOGIN_PAYLOAD)

    assert response.status_code == 401


def _encode_refresh_token(
    user_id: UUID,
    token_id: str,
    *,
    issued_at: datetime,
    expires_at: datetime,
) -> str:
    return jwt.encode(
        {
            "sub": str(user_id),
            "refresh_token_value": token_id,
            "typ": "refresh",
            "iat": int(issued_at.timestamp()),
            "exp": int(expires_at.timestamp()),
        },
        get_settings().jwt_secret,
        algorithm="HS256",
    )


async def _seed_refresh_token(
    session: AsyncSession,
    user_id: UUID,
    *,
    expires_in_days: int = 30,
) -> str:
    """Insert a valid refresh-token row and return its signed JWT."""
    token_id = str(uuid4())
    expires_at = datetime.now(UTC) + timedelta(days=expires_in_days)
    await session.execute(
        text(
            "INSERT INTO refresh_tokens (user_id, token_value_hash, expires_at) "
            "VALUES (:user_id, :token_value_hash, :expires_at)"
        ),
        {
            "user_id": user_id,
            "token_value_hash": hashlib.sha256(token_id.encode()).hexdigest(),
            "expires_at": expires_at,
        },
    )
    await session.commit()

    return _encode_refresh_token(
        user_id,
        token_id,
        issued_at=datetime.now(UTC),
        expires_at=expires_at,
    )


async def test_refresh_returns_access_token_with_extended_expiry(
    async_client: AsyncClient,
    session: AsyncSession,
) -> None:
    register_response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    old_exp = jwt.decode(
        register_response.json()["access_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )["exp"]
    refresh_token = await _seed_refresh_token(
        session, UUID(register_response.json()["id"])
    )
    # Guarantee the new token is issued in a later second than the old one,
    # so the exp comparison below is deterministic.
    await asyncio.sleep(1)

    response = await async_client.post(
        "/auth/refresh", json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200
    claims = jwt.decode(
        response.json()["access_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )
    assert claims["exp"] > old_exp


async def test_refresh_with_expired_refresh_token_returns_401(
    async_client: AsyncClient,
    session: AsyncSession,
) -> None:
    register_response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    user_id = UUID(register_response.json()["id"])
    token_id = str(uuid4())
    expires_at = datetime.now(UTC) + timedelta(days=30)
    await session.execute(
        text(
            "INSERT INTO refresh_tokens (user_id, token_value_hash, expires_at) "
            "VALUES (:user_id, :token_value_hash, :expires_at)"
        ),
        {
            "user_id": user_id,
            "token_value_hash": hashlib.sha256(token_id.encode()).hexdigest(),
            "expires_at": expires_at,
        },
    )
    await session.commit()
    # The DB row is valid, but the JWT itself has already expired.
    expired_token = _encode_refresh_token(
        user_id,
        token_id,
        issued_at=datetime.now(UTC) - timedelta(days=1),
        expires_at=datetime.now(UTC) - timedelta(minutes=1),
    )

    response = await async_client.post(
        "/auth/refresh", json={"refresh_token": expired_token}
    )

    assert response.status_code == 401


async def test_refresh_returns_new_access_token_while_access_token_is_still_valid(
    async_client: AsyncClient,
    session: AsyncSession,
) -> None:
    await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    login_response = await async_client.post("/auth/login", json=LOGIN_PAYLOAD)
    user_id = UUID(
        jwt.decode(
            login_response.json()["access_token"],
            get_settings().jwt_secret,
            algorithms=["HS256"],
        )["sub"]
    )
    refresh_token = await _seed_refresh_token(session, user_id)

    response = await async_client.post(
        "/auth/refresh", json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200
    claims = jwt.decode(
        response.json()["access_token"],
        get_settings().jwt_secret,
        algorithms=["HS256"],
    )
    assert claims["sub"] == str(user_id)


async def test_refresh_with_deleted_user_returns_401(
    async_client: AsyncClient,
    session: AsyncSession,
) -> None:
    register_response = await async_client.post("/auth/register", json=REGISTER_PAYLOAD)
    user_id = UUID(register_response.json()["id"])
    refresh_token = await _seed_refresh_token(session, user_id)

    await session.execute(
        text("UPDATE users SET deleted_at = :now WHERE id = :id"),
        {"now": datetime.now(UTC), "id": user_id},
    )
    await session.commit()

    response = await async_client.post(
        "/auth/refresh", json={"refresh_token": refresh_token}
    )

    assert response.status_code == 401
