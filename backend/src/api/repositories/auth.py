from datetime import datetime
from typing import Protocol
from uuid import UUID

from sqlalchemy import func, select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from api.db.models import Permission, RefreshToken, Role, RolePermission, User, UserRole


class AuthRepoProtocol(Protocol):
    async def get_by_email(self, email: str) -> User | None: ...

    async def get_role_names(self, user_id: UUID) -> list[str]: ...

    async def create(self, name: str, email: str, password_hash: str) -> User: ...

    async def create_refresh_token(
        self, user_id: UUID, token_value_hash: str, expires_at: datetime
    ) -> RefreshToken: ...

    async def get_valid_refresh_tokens_with_user(self, user_id: UUID) -> User | None: ...

    async def get_or_create_role(self, name: str) -> Role: ...

    async def get_or_create_permissions(
        self, pairs: list[tuple[str, str]]
    ) -> list[Permission]: ...

    async def assign_role_to_user(self, user_id: UUID, role_id: UUID) -> None: ...

    async def assign_permissions_to_role(
        self, role_id: UUID, permission_ids: list[UUID]
    ) -> None: ...


class AuthRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return await self._session.scalar(stmt)

    async def get_role_names(self, user_id: UUID) -> list[str]:
        stmt = (
            select(Role.name)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user_id)
        )
        return list(await self._session.scalars(stmt))

    async def create(self, name: str, email: str, password_hash: str) -> User:
        user = User(name=name, email=email, password_hash=password_hash)
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user

    async def create_refresh_token(
        self, user_id: UUID, token_value_hash: str, expires_at: datetime
    ) -> RefreshToken:
        refresh_token = RefreshToken(
            user_id=user_id,
            token_value_hash=token_value_hash,
            expires_at=expires_at,
        )
        self._session.add(refresh_token)
        await self._session.commit()
        await self._session.refresh(refresh_token)
        return refresh_token

    async def get_valid_refresh_tokens_with_user(self, user_id: UUID) -> User | None:
        stmt = (
            select(User)
            .where(User.id == user_id, User.deleted_at.is_(None))
            .options(
                joinedload(
                    User.refresh_tokens.and_(
                        RefreshToken.revoked_at.is_(None),
                        RefreshToken.deleted_at.is_(None),
                        RefreshToken.expires_at > func.now(),
                    )
                )
            )
        )
        return await self._session.scalar(stmt)

    async def get_or_create_role(self, name: str) -> Role:
        stmt = select(Role).where(Role.name == name)
        role = await self._session.scalar(stmt)
        if role is None:
            role = Role(name=name)
            self._session.add(role)
            await self._session.commit()
            await self._session.refresh(role)
        return role

    async def get_or_create_permissions(
        self, pairs: list[tuple[str, str]]
    ) -> list[Permission]:
        existing = await self._session.scalars(
            select(Permission).where(
                tuple_(Permission.resource, Permission.action).in_(pairs)
            )
        )
        existing_pairs = {(p.resource, p.action) for p in existing}

        permissions = list(existing)
        new_permissions: list[Permission] = []
        for resource, action in pairs:
            if (resource, action) not in existing_pairs:
                permission = Permission(resource=resource, action=action)
                self._session.add(permission)
                new_permissions.append(permission)
                permissions.append(permission)
        if new_permissions:
            await self._session.commit()
            for permission in new_permissions:
                await self._session.refresh(permission)
        return permissions

    async def assign_role_to_user(self, user_id: UUID, role_id: UUID) -> None:
        exists = await self._session.scalar(
            select(UserRole).where(
                UserRole.user_id == user_id, UserRole.role_id == role_id
            )
        )
        if exists is not None:
            return
        self._session.add(UserRole(user_id=user_id, role_id=role_id))
        await self._session.commit()

    async def assign_permissions_to_role(
        self, role_id: UUID, permission_ids: list[UUID]
    ) -> None:
        existing_ids = set(
            await self._session.scalars(
                select(RolePermission.permission_id).where(
                    RolePermission.role_id == role_id,
                    RolePermission.permission_id.in_(permission_ids),
                )
            )
        )
        for permission_id in permission_ids:
            if permission_id in existing_ids:
                continue
            self._session.add(
                RolePermission(role_id=role_id, permission_id=permission_id)
            )
        if len(existing_ids) < len(permission_ids):
            await self._session.commit()
