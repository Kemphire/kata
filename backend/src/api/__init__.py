import sys

import uvicorn

from api.core.deps import get_settings


def main() -> None:
    settings = get_settings()
    port = int(sys.argv[1] if len(sys.argv) > 1 else 8000)

    uvicorn.run(
        "api.main:create_app",
        reload=settings.debug,
        factory=True,
        root_path="/api",
        port=port,
    )
