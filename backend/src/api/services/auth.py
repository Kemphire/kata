from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
from pydantic import ValidationError

from api.db.models import User
from api.dto.auth import TokenPayload
from api.exceptions.auth import (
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
        access_token_expire_hours: int,
    ):
        self._auth_repo = auth_repo
        self._jwt_secret = jwt_secret
        self._access_token_expire_hours = access_token_expire_hours

    async def signup(self, name: str, email: str, password: str) -> tuple[User, str]:
        if await self._auth_repo.get_by_email(email) is not None:
            raise UserAlreadyExists(email)
        user = await self._auth_repo.create(
            name=name,
            email=email,
            password_hash=self._hash_password(password),
        )
        await self._assign_default_role(user)
        return user, self._create_access_token(user)

    async def _assign_default_role(self, user: User) -> None:
        role = await self._auth_repo.get_or_create_role(DEFAULT_USER_ROLE_NAME)
        await self._auth_repo.assign_role_to_user(user.id, role.id)

        permissions = await self._auth_repo.get_or_create_permissions(
            DEFAULT_USER_ROLE_PERMISSIONS
        )
        await self._auth_repo.assign_permissions_to_role(
            role.id, [permission.id for permission in permissions]
        )

    async def login(self, email: str, password: str) -> str:
        user = await self._auth_repo.get_by_email(email)
        if user is None or not self._verify_password(password, user.password_hash):
            raise UserDoesNotExist(email)
        return self._create_access_token(user)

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

    def _hash_password(self, password: str) -> str:
        return password_hasher.hash(password)

    def _verify_password(self, password: str, password_hash: str) -> bool:
        return password_hasher.verify(password, password_hash)

    def _create_access_token(self, user: User) -> str:
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(hours=self._access_token_expire_hours)
        return jwt.encode(
            payload={
                "sub": str(user.id),
                "name": user.name,
                "email": user.email,
                "iat": int(issued_at.timestamp()),
                "exp": int(expires_at.timestamp()),
            },
            key=self._jwt_secret,
            algorithm="HS256",
        )
