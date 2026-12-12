from httpx import AsyncClient


async def test_register_returns_access_token(async_client: AsyncClient):
    response = await async_client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "secret123",
        },
    )

    assert response.status_code == 201
    assert "access_token" in response.json()


async def test_login_returns_access_token(async_client: AsyncClient):
    await async_client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "secret123akd",
        },
    )

    response = await async_client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "secret123"},
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
