from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Users


class AuthRepoProtocol(Protocol):
    async def get_by_email(self, email: str) -> Users | None: ...

    async def create(self, name: str, email: str, password_hash: str) -> Users: ...


class AuthRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_email(self, email: str) -> Users | None:
        stmt = select(Users).where(Users.email == email)
        return await self._session.scalar(stmt)

    async def create(self, name: str, email: str, password_hash: str) -> Users:
        user = Users(name=name, email=email, password_hash=password_hash)
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user
