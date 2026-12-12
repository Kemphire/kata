from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.core.config import Settings
from api.repositories.auth import AuthRepository
from api.services.auth import AuthService


def get_settings() -> Settings:
    return Settings()


def get_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    return request.app.state.session_factory


async def get_session(
    session_factory: Annotated[
        async_sessionmaker[AsyncSession], Depends(get_session_factory)
    ],
) -> AsyncGenerator[AsyncSession]:
    async with session_factory() as session:
        yield session


def get_auth_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthService:
    return AuthService(
        auth_repo=AuthRepository(session),
        jwt_secret=settings.jwt_secret,
        access_token_expire_hours=settings.access_token_expire_hours,
    )
