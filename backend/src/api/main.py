from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.db.database import build_session_factory, engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    app.state.engine = engine
    app.state.session_factory = build_session_factory(engine)

    yield

    await engine.dispose()

def create_app() -> FastAPI:
    return FastAPI(
        title="Kata API",
        lifespan=lifespan
    )
