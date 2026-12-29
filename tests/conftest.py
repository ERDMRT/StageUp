import json
import logging
import os
from collections.abc import Iterator

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from src.backend.app import create_app
from src.backend.core.config import Settings
from src.backend.core.database import create_db_engine, create_session_factory
from src.backend.models import Base

TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"
TEST_JWT_SECRET = "yalnizca-testlerde-kullanilan-sahte-jwt-anahtari"  # HS256 için en az 32 bayt


def make_settings(**overrides: object) -> Settings:
    """Ortam değişkenlerinden ve `.env` dosyasından bağımsız test ayarları."""
    values = {"database_url": TEST_DATABASE_URL, "jwt_secret": TEST_JWT_SECRET} | overrides
    return Settings(_env_file=None, **values)


@pytest.fixture(autouse=True)
def block_real_llm(monkeypatch: pytest.MonkeyPatch) -> None:
    """Testler gerçek LLM'e ulaşamaz: geliştiricinin anahtarı okunmaz, httpx ağa çıkarsa test kırılır."""

    def refuse(_: httpx.HTTPTransport, request: httpx.Request) -> httpx.Response:
        raise AssertionError(f"Test gerçek ağa çıkmaya çalıştı: {request.url.host}")

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("JOOBLE_API_KEY", raising=False)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", refuse)


class FakeGemini:
    """Gemini'nin HTTP yanıtlarını taklit eder. `replies` sırayla kullanılır, sonuncusu tekrarlanır.

    Metin: modelin ürettiği yanıt. Sayı: HTTP hata kodu. Hata sınıfı: ağ hatası.
    """

    def __init__(self) -> None:
        self.replies: list[str | int | type[httpx.RequestError]] = []
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        reply = self.replies[min(len(self.requests), len(self.replies) - 1)]
        self.requests.append(request)
        if isinstance(reply, int):
            return httpx.Response(reply)
        if isinstance(reply, str):
            return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": reply}]}}]})
        raise reply("sahte ağ hatası", request=request)

    def reply_with(self, *replies: str | int | type[httpx.RequestError] | dict[str, object]) -> None:
        self.replies = [json.dumps(r) if isinstance(r, dict) else r for r in replies]


@pytest.fixture
def fake_gemini(app: FastAPI) -> Iterator[FakeGemini]:
    """Uygulamanın gerçek Gemini istemcisini sahte bir sunucuya bağlar."""
    fake = FakeGemini()
    app.state.llm_http_client.close()
    app.state.llm_http_client = httpx.Client(transport=httpx.MockTransport(fake))
    yield fake
    app.state.llm_http_client.close()


@pytest.fixture(autouse=True)
def restore_root_logger() -> Iterator[None]:
    """`create_app` kök logger'ı kurar; testler birbirini etkilemesin diye her testten sonra geri alınır."""
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    yield
    root.handlers[:] = handlers
    root.setLevel(level)


def database_url_for_tests() -> str:
    """Varsayılan bellek içi SQLite. `TEST_DATABASE_URL` verilirse aynı testler o veritabanında koşar.

    Örnek: `TEST_DATABASE_URL=postgresql://kullanici:sifre@localhost:5432/test pytest`.
    Verilen veritabanı boş ve yalnızca teste ayrılmış olmalı; testler tabloları oluşturup siler.
    """
    url = os.environ.get("TEST_DATABASE_URL", TEST_DATABASE_URL)
    return make_settings(database_url=url).sqlalchemy_database_url


@pytest.fixture
def db_engine() -> Iterator[Engine]:
    engine = create_db_engine(database_url_for_tests())
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Iterator[Session]:
    """Tabloları kurulmuş boş bir veritabanında oturum. Her test kendi boş şemasıyla başlar."""
    with create_session_factory(db_engine)() as session:
        yield session


@pytest.fixture
def settings() -> Settings:
    return make_settings()


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    """Bellek içi veritabanı ve kurulu tablolarla gerçek uygulama."""
    application = create_app(settings)
    Base.metadata.create_all(application.state.engine)
    return application


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
