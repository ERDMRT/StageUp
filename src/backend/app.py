from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.backend.api.errors import register_error_handlers
from src.backend.api.health import router as health_router
from src.backend.api.middleware import RequestLoggingMiddleware
from src.backend.api.router import api_router
from src.backend.core.config import Settings, get_settings
from src.backend.core.database import create_db_engine, create_session_factory
from src.backend.core.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Uygulamayı kurar. Testler kendi ayarlarını vererek ortam değişkenlerinden bağımsız çalışır."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    engine = create_db_engine(settings.sqlalchemy_database_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(title="StageUp API", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)

    app.add_middleware(RequestLoggingMiddleware)
    register_error_handlers(app)
    app.include_router(health_router)
    app.include_router(api_router)
    return app
