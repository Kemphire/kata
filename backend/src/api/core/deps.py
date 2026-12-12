from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.core.config import Settings
from api.dto.auth import TokenPayload
from api.exceptions.auth import InvalidToken, TokenExpired
from api.repositories.auth import AuthRepository
from api.repositories.booking import BookingRepository
from api.repositories.event import EventRepository
from api.services.auth import AuthService
from api.services.booking import BookingService
from api.services.event import EventService

bearer_scheme = HTTPBearer(auto_error=False)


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


def get_event_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> EventService:
    return EventService(event_repo=EventRepository(session))


def get_booking_service(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> BookingService:
    return BookingService(
        booking_repo=BookingRepository(session),
        event_repo=EventRepository(session),
    )


async def require_auth(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> TokenPayload:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return auth_service.verify_token(credentials.credentials)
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


CurrentUser = Annotated[TokenPayload, Depends(require_auth)]
