import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from testcontainers.community.postgres import PostgresContainer

from api.core.config import Settings
from api.db.database import build_engine, build_session_factory
from api.db.models import Base
from api.main import create_app


@pytest.fixture(scope="session")
async def engine() -> AsyncGenerator[AsyncEngine]:
    with PostgresContainer("postgres:19-alpine") as postgres:
        psql_url = postgres.get_connection_url(driver="asyncpg")
        os.environ["DB_URL"] = psql_url

        settings = Settings(db_url=psql_url, debug=False)
        engine = build_engine(settings)

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        yield engine

        await engine.dispose()


@pytest.fixture(scope="module")
async def session_factory(
    engine: AsyncEngine,
) -> AsyncGenerator[async_sessionmaker[AsyncSession]]:
    yield build_session_factory(engine=engine)


@pytest.fixture
async def session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession]:
    async with session_factory() as session:
        yield session


@pytest.fixture(scope="module")
async def app(engine: AsyncEngine, session_factory: async_sessionmaker[AsyncSession]):
    test_app = create_app()
    test_app.state.engine = engine
    test_app.state.session_factory = session_factory

    yield test_app


@pytest.fixture(autouse=True)
async def clean_db(app):
    async with app.state.session_factory() as session:
        tables = ", ".join(f'"{t.name}"' for t in reversed(Base.metadata.sorted_tables))
        await session.execute(text(f"TRUNCATE TABLE {tables} RESTART IDENTITY CASCADE"))
        await session.commit()
    yield


@pytest.fixture
async def async_client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
