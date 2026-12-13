from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
from pydantic import ValidationError

from api.db.models import User
from api.dto.auth import RefreshTokenPayload, TokenPayload
from api.exceptions.auth import (
    InvalidRefreshToken,
    InvalidToken,
    TokenExpired,
    UserAlreadyExists,
    UserDoesNotExist,
)
from api.repositories.auth import AuthRepoProtocol

password_hasher = PasswordHash((BcryptHasher(),))


DEFAULT_USER_ROLE_NAME = "user"
DEFAULT_USER_ROLE_PERMISSIONS: list[tuple[str, str]] = [
    ("bookings", "create"),
    ("bookings", "read"),
    ("bookings", "update"),
    ("bookings", "delete"),
    ("event", "read"),
]


class AuthService:
    def __init__(
        self,
        auth_repo: AuthRepoProtocol,
        jwt_secret: str,
        access_token_expire_minutes: int,
        refresh_token_expire_days: int,
    ):
        self._auth_repo = auth_repo
        self._jwt_secret = jwt_secret
        self._access_token_expire_minutes = access_token_expire_minutes
        self._refresh_token_expire_days = refresh_token_expire_days

    async def signup(
        self, name: str, email: str, password: str
    ) -> tuple[User, str, str]:
        if await self._auth_repo.get_by_email(email) is not None:
            raise UserAlreadyExists(email)
        user = await self._auth_repo.create(
            name=name,
            email=email,
            password_hash=self._hash_password(password),
        )
        await self._assign_default_role(user)
        access_token = await self._create_access_token(user)
        refresh_token = await self._create_refresh_token(user)
        return user, access_token, refresh_token

    async def _assign_default_role(self, user: User) -> None:
        role = await self._auth_repo.get_or_create_role(DEFAULT_USER_ROLE_NAME)
        await self._auth_repo.assign_role_to_user(user.id, role.id)

        permissions = await self._auth_repo.get_or_create_permissions(
            DEFAULT_USER_ROLE_PERMISSIONS
        )
        await self._auth_repo.assign_permissions_to_role(
            role.id, [permission.id for permission in permissions]
        )

    async def login(self, email: str, password: str) -> tuple[str, str]:
        user = await self._auth_repo.get_by_email(email)
        if user is None or not self._verify_password(password, user.password_hash):
            raise UserDoesNotExist(email)
        access_token = await self._create_access_token(user)
        refresh_token = await self._create_refresh_token(user)
        return access_token, refresh_token

    async def refresh(self, token: str) -> str:
        payload = self._verify_refresh_token(token)
        user = await self._auth_repo.get_valid_refresh_tokens_with_user(payload.sub)
        if user is None:
            raise InvalidRefreshToken
        token_value_hash = self._hash_token_value(payload.refresh_token_value)
        if not any(
            refresh_token.token_value_hash == token_value_hash
            for refresh_token in user.refresh_tokens
        ):
            raise InvalidRefreshToken
        return await self._create_access_token(user)

    def verify_token(self, token: str) -> TokenPayload:
        try:
            claims = jwt.decode(token, key=self._jwt_secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError as exc:
            raise TokenExpired from exc
        except jwt.InvalidTokenError as exc:
            raise InvalidToken from exc
        try:
            return TokenPayload(**claims)
        except ValidationError as exc:
            raise InvalidToken from exc

    def _verify_refresh_token(self, token: str) -> RefreshTokenPayload:
        try:
            claims = jwt.decode(token, key=self._jwt_secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError as exc:
            raise TokenExpired from exc
        except jwt.InvalidTokenError as exc:
            raise InvalidToken from exc
        try:
            return RefreshTokenPayload(**claims)
        except ValidationError as exc:
            raise InvalidToken from exc

    def _hash_token_value(self, token_value: str) -> str:
        return sha256(token_value.encode()).hexdigest()

    async def _create_refresh_token(self, user: User) -> str:
        token_value = str(uuid4())
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(days=self._refresh_token_expire_days)
        await self._auth_repo.create_refresh_token(
            user_id=user.id,
            token_value_hash=self._hash_token_value(token_value),
            expires_at=expires_at,
        )
        return jwt.encode(
            payload={
                "sub": str(user.id),
                "refresh_token_value": token_value,
                "typ": "refresh",
                "iat": int(issued_at.timestamp()),
                "exp": int(expires_at.timestamp()),
            },
            key=self._jwt_secret,
            algorithm="HS256",
        )

    def _hash_password(self, password: str) -> str:
        return password_hasher.hash(password)

    def _verify_password(self, password: str, password_hash: str) -> bool:
        return password_hasher.verify(password, password_hash)

    async def _create_access_token(self, user: User) -> str:
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(minutes=self._access_token_expire_minutes)
        role_names = await self._auth_repo.get_role_names(user.id)
        return jwt.encode(
            payload={
                "sub": str(user.id),
                "name": user.name,
                "email": user.email,
                "roles": role_names,
                "iat": int(issued_at.timestamp()),
                "exp": int(expires_at.timestamp()),
            },
            key=self._jwt_secret,
            algorithm="HS256",
        )
