import logging
import os
from collections.abc import Iterator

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
