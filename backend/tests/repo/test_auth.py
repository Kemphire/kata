from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.models import Permission, Role, RolePermission, User, UserRole
from api.repositories.auth import AuthRepository


@pytest.fixture
def repo(session: AsyncSession) -> AuthRepository:
    return AuthRepository(session)


async def test_create_persists_user(
    repo: AuthRepository, session: AsyncSession
) -> None:
    email = f"{uuid4()}@example.com"
    user = await repo.create(name="Auth User", email=email, password_hash="hashed")

    assert user.id is not None
    assert user.name == "Auth User"
    assert user.email == email
    assert user.password_hash == "hashed"

    persisted = await session.get(User, user.id)
    assert persisted is not None
    assert persisted.name == "Auth User"
    assert persisted.email == user.email
    assert persisted.password_hash == "hashed"


async def test_get_by_email_returns_user(repo: AuthRepository) -> None:
    created = await repo.create(
        name="Lookup User", email=f"{uuid4()}@example.com", password_hash="hashed"
    )

    fetched = await repo.get_by_email(created.email)

    assert fetched is not None
    assert fetched.id == created.id
    assert fetched.name == "Lookup User"


async def test_get_or_create_role_creates_role(
    repo: AuthRepository, session: AsyncSession
) -> None:
    role = await repo.get_or_create_role("user")

    assert role.id is not None
    assert role.name == "user"

    persisted = await session.get(Role, role.id)
    assert persisted is not None
    assert persisted.name == "user"


async def test_get_or_create_permissions_creates_permissions(
    repo: AuthRepository, session: AsyncSession
) -> None:
    pairs = [("bookings", "create"), ("event", "read")]

    permissions = await repo.get_or_create_permissions(pairs)

    assert {(p.resource, p.action) for p in permissions} == set(pairs)
    for permission in permissions:
        assert permission.id is not None
        persisted = await session.scalar(
            select(Permission).where(
                Permission.resource == permission.resource,
                Permission.action == permission.action,
            )
        )
        assert persisted is not None
        assert persisted.id == permission.id


async def test_assign_role_to_user_persists_user_role(
    repo: AuthRepository, session: AsyncSession
) -> None:
    user = await repo.create(
        name="Role User", email=f"{uuid4()}@example.com", password_hash="hashed"
    )
    role = await repo.get_or_create_role("user")

    await repo.assign_role_to_user(user.id, role.id)

    persisted = await session.get(UserRole, (user.id, role.id))
    assert persisted is not None


async def test_assign_permissions_to_role_persists_role_permissions(
    repo: AuthRepository, session: AsyncSession
) -> None:
    role = await repo.get_or_create_role("user")
    permissions = await repo.get_or_create_permissions(
        [("bookings", "create"), ("event", "read")]
    )

    await repo.assign_permissions_to_role(role.id, [p.id for p in permissions])

    for permission in permissions:
        persisted = await session.get(RolePermission, (role.id, permission.id))
        assert persisted is not None
