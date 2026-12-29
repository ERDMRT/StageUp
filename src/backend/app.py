from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.backend.api.errors import register_error_handlers
from src.backend.api.health import router as health_router
from src.backend.api.llm_errors import register_llm_error_handlers
from src.backend.api.middleware import REQUEST_ID_HEADER, RequestLoggingMiddleware
from src.backend.api.router import api_router
from src.backend.core.config import Settings, get_settings
from src.backend.core.database import create_db_engine, create_session_factory
from src.backend.core.logging import configure_logging
from src.backend.core.rate_limit import RateLimiter


def create_app(settings: Settings | None = None) -> FastAPI:
    """Uygulamayı kurar. Testler kendi ayarlarını vererek ortam değişkenlerinden bağımsız çalışır."""
    settings = settings or get_settings()
    configure_logging(settings.log_level)
    engine = create_db_engine(settings.sqlalchemy_database_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        app.state.llm_http_client.close()
        app.state.job_search_http_client.close()
        engine.dispose()

    app = FastAPI(title="StageUp API", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = create_session_factory(engine)

    app.state.llm_http_client = httpx.Client()  # bağlantılar istekler arasında yeniden kullanılır
    app.state.analysis_rate_limiter = RateLimiter(
        limit=settings.analysis_rate_limit, window_seconds=settings.analysis_rate_window_seconds
    )

    app.state.job_search_http_client = httpx.Client()
    app.state.job_search_rate_limiter = RateLimiter(
        limit=settings.job_search_rate_limit, window_seconds=settings.job_search_rate_window_seconds
    )

    app.state.login_rate_limiter = RateLimiter(
        limit=settings.login_rate_limit, window_seconds=settings.login_rate_window_seconds
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=[REQUEST_ID_HEADER, "Retry-After"],
    )
    # Son eklenen en dışta çalışır; CORS'un kendisinin yanıtladığı istekler de loglanır.
    app.add_middleware(RequestLoggingMiddleware)
    register_error_handlers(app)
    register_llm_error_handlers(app)
    app.include_router(health_router)
    app.include_router(api_router)
    return app
