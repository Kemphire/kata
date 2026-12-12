from sqlalchemy.ext.asyncio import AsyncSession

from api.repositories.auth import AuthRepository
from api.services.auth import password_hasher

ADMIN_EMAIL = "test@email.com"
ADMIN_PASSWORD = "12345678"
ADMIN_ROLE_NAME = "admin"
ADMIN_PERMISSIONS: list[tuple[str, str]] = [("*", "*")]


async def seed_admin_user(session: AsyncSession) -> None:
    repo = AuthRepository(session)

    role = await repo.get_or_create_role(ADMIN_ROLE_NAME)
    permissions = await repo.get_or_create_permissions(ADMIN_PERMISSIONS)
    await repo.assign_permissions_to_role(role.id, [p.id for p in permissions])

    user = await repo.get_by_email(ADMIN_EMAIL)
    if user is None:
        user = await repo.create(
            name="Admin",
            email=ADMIN_EMAIL,
            password_hash=password_hasher.hash(ADMIN_PASSWORD),
        )

    await repo.assign_role_to_user(user.id, role.id)
