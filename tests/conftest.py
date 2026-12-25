import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.app import create_app
from src.backend.core.config import Settings

TEST_DATABASE_URL = "sqlite+pysqlite:///:memory:"


def make_settings(**overrides: object) -> Settings:
    """Ortam değişkenlerinden ve `.env` dosyasından bağımsız test ayarları."""
    values = {"database_url": TEST_DATABASE_URL, "jwt_secret": "test-icin-sahte-deger"} | overrides
    return Settings(_env_file=None, **values)


@pytest.fixture(autouse=True)
def restore_root_logger() -> Iterator[None]:
    """`create_app` kök logger'ı kurar; testler birbirini etkilemesin diye her testten sonra geri alınır."""
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    yield
    root.handlers[:] = handlers
    root.setLevel(level)


@pytest.fixture
def settings() -> Settings:
    return make_settings()


@pytest.fixture
def app(settings: Settings) -> FastAPI:
    return create_app(settings)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
