from collections.abc import AsyncGenerator, Awaitable, Callable
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import joinedload

from api.core.config import Settings
from api.db.models import Role, User
from api.exceptions.auth import InvalidToken, TokenExpired
from api.repositories.auth import AuthRepository
from api.repositories.booking import BookingRepository
from api.repositories.event import EventRepository
from api.services.auth import AuthService
from api.services.booking import BookingService
from api.services.event import EventService

bearer_scheme = HTTPBearer()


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
        access_token_expire_minutes=settings.access_token_expire_minutes,
        refresh_token_expire_days=settings.refresh_token_expire_days,
    )


def get_event_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> EventService:
    return EventService(
        event_repo=EventRepository(session),
        booking_repo=BookingRepository(session),
    )


def get_booking_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> BookingService:
    return BookingService(
        booking_repo=BookingRepository(session),
        event_repo=EventRepository(session),
    )


async def require_auth(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> User:
    try:
        token_payload = auth_service.verify_token(credentials.credentials)
        stmt = (
            select(User)
            .where(User.id == token_payload.sub)
            .options(
                joinedload(User.roles).joinedload(Role.permissions),
            )
        )

        user = await session.scalar(stmt)

        if not user:
            raise InvalidToken
        return user
    except TokenExpired as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except InvalidToken as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def require_permission(
    resource: str, action: str
) -> Callable[[CurrentUser], Awaitable[User]]:
    async def dependency(user: CurrentUser) -> User:
        permissions = {
            (permission.resource, permission.action)
            for role in user.roles
            for permission in role.permissions
        }

        if ("*", "*") in permissions:
            return user

        if (resource, action) not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return dependency


CurrentUser = Annotated[User, Depends(require_auth)]
