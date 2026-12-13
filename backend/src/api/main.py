from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware

from api.core.deps import get_settings
from api.db.database import build_engine, build_session_factory
from api.db.seed import seed_admin_user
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

    if settings.debug:
        async with app.state.session_factory() as session:
            await seed_admin_user(session)

    yield

    await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Kata API", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", status_code=status.HTTP_200_OK)
    def health():
        return Response(status_code=200)

    app.include_router(auth_router, prefix="/auth")
    app.include_router(event_router, prefix="/events")
    app.include_router(booking_router, prefix="/bookings")
    return app
