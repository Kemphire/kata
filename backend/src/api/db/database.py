from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from api.core.config import Settings


def build_engine(settings: Settings) -> AsyncEngine:
    return create_async_engine(
        url=str(settings.db_url),
        echo=settings.debug,
        pool_size=settings.db_pool_size,
        connect_args={"timeout": 120},
    )


def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)
