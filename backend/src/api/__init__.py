import uvicorn

from api.core.deps import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "api.main:create_app",
        reload=settings.debug,
        factory=True,
        root_path="/api"
    )
