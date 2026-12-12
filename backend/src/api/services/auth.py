from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

from api.db.models import Users
from api.exceptions.auth import UserAlreadyExists, UserDoesNotExist
from api.repositories.auth import AuthRepoProtocol

password_hasher = PasswordHash((BcryptHasher(),))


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

    async def signup(self, name: str, email: str, password: str) -> tuple[Users, str]:
        if await self._auth_repo.get_by_email(email) is not None:
            raise UserAlreadyExists(email)
        user = await self._auth_repo.create(
            name=name,
            email=email,
            password_hash=self._hash_password(password),
        )
        return user, self._create_access_token(user.id)

    async def login(self, email: str, password: str) -> str:
        user = await self._auth_repo.get_by_email(email)
        if user is None or not self._verify_password(password, user.password_hash):
            raise UserDoesNotExist(email)
        return self._create_access_token(user.id)

    def _hash_password(self, password: str) -> str:
        return password_hasher.hash(password)

    def _verify_password(self, password: str, password_hash: str) -> bool:
        return password_hasher.verify(password, password_hash)

    def _create_access_token(self, user_id: UUID) -> str:
        issued_at = datetime.now(UTC)
        expires_at = issued_at + timedelta(hours=self._access_token_expire_hours)
        return jwt.encode(
            payload={
                "sub": str(user_id),
                "iat": int(issued_at.timestamp()),
                "exp": int(expires_at.timestamp()),
            },
            key=self._jwt_secret,
            algorithm="HS256",
        )
