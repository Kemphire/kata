import pytest
from httpx import ASGITransport, AsyncClient
from testcontainers.community.postgres import PostgresContainer

from api.core.config import Settings
from api.db.database import build_engine, build_session_factory
from api.db.models import Base
from api.main import create_app


@pytest.fixture
async def app():
    test_app = create_app()
    with PostgresContainer("postgres:19-alpine") as postgres:
        psql_url = postgres.get_connection_url(driver="asyncpg")
        settings = Settings(db_url=psql_url, debug=False)
        engine = build_engine(settings)

        test_app.state.engine = engine
        test_app.state.session_factory = build_session_factory(engine)

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        yield test_app

        await engine.dispose()


@pytest.fixture
async def async_client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
