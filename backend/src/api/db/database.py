from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from api.core.config import Settings
from api.core.deps import get_settings


def _build_engine(settings: Settings):
    return create_async_engine(url=str(settings.db_url), echo=settings.debug)

def build_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)

engine: AsyncEngine = _build_engine(get_settings())
