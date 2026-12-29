"""Entegrasyon testleri gerçek PostgreSQL ister; şema modellerden değil Alembic migration'larından kurulur.

Yerelde çalıştırmak için boş, yalnızca teste ayrılmış bir veritabanı verin:
    TEST_DATABASE_URL=postgresql://kullanici:sifre@localhost:5432/stageup_test pytest tests/integration
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.app import create_app
from src.backend.core.config import Settings
from src.backend.models import Base
from tests.conftest import make_settings

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def migrated_settings() -> Iterator[Settings]:
    url = os.environ.get("TEST_DATABASE_URL", "")
    if not url.startswith("postgres"):
        message = "TEST_DATABASE_URL bir PostgreSQL adresi değil; entegrasyon testleri çalıştırılamaz"
        # CI'da sessizce atlanırsa testler çalışıyor sanılır.
        pytest.fail(message) if os.environ.get("CI") else pytest.skip(message)

    settings = make_settings(database_url=url)
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", settings.sqlalchemy_database_url.replace("%", "%%"))
    command.upgrade(config, "head")
    yield settings
    command.downgrade(config, "base")


@pytest.fixture
def app(migrated_settings: Settings) -> Iterator[FastAPI]:
    application = create_app(migrated_settings)
    yield application
    with application.state.engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    application.state.engine.dispose()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
