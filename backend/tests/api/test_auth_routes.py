import jwt
from httpx import AsyncClient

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
