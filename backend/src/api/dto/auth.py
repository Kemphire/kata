from typing import Literal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=8)


class SignupResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    access_token: str
    refresh_token: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str


class RefreshRequest(BaseModel):
    refresh_token: str


class RefreshResponse(BaseModel):
    access_token: str


class TokenPayload(BaseModel):
    sub: UUID
    name: str
    email: EmailStr
    roles: list[str] = Field(default=[])
    iat: int
    exp: int


class RefreshTokenPayload(BaseModel):
    sub: UUID
    refresh_token_value: str
    typ: Literal["refresh"]
    iat: int
    exp: int
