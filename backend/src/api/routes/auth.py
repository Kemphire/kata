from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from api.core.deps import get_auth_service
from api.dto.auth import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RefreshResponse,
    SignupRequest,
    SignupResponse,
)
from api.exceptions.auth import (
    InvalidRefreshToken,
    InvalidToken,
    TokenExpired,
    UserAlreadyExists,
    UserDoesNotExist,
)
from api.services.auth import AuthService

router = APIRouter()

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def signup(
    request: SignupRequest,
    auth_service: AuthServiceDep,
) -> SignupResponse:
    try:
        user, access_token, refresh_token = await auth_service.signup(
            name=request.name, email=request.email, password=request.password
        )
    except UserAlreadyExists as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with this email already exists",
        ) from exc
    return SignupResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post("/login")
async def login(
    request: LoginRequest,
    auth_service: AuthServiceDep,
) -> LoginResponse:
    try:
        access_token, refresh_token = await auth_service.login(
            email=request.email, password=request.password
        )
    except UserDoesNotExist as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        ) from exc
    return LoginResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh")
async def refresh(
    request: RefreshRequest,
    auth_service: AuthServiceDep,
) -> RefreshResponse:
    try:
        access_token = await auth_service.refresh(request.refresh_token)
    except (TokenExpired, InvalidToken, InvalidRefreshToken) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        ) from exc
    return RefreshResponse(access_token=access_token)
