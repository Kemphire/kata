from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.core.deps import get_settings
from api.db.database import build_engine, build_session_factory
from api.routes.auth import router as auth_router
from api.routes.booking import router as booking_router
from api.routes.event import router as event_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = get_settings()
    engine = build_engine(settings)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    yield

    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Kata API", lifespan=lifespan)

    app.include_router(auth_router, prefix="/auth")
    app.include_router(event_router, prefix="/events")
    app.include_router(booking_router, prefix="/bookings")
    return app
