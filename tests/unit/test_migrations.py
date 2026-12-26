import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect

from src.backend.models import Base
from tests.conftest import make_settings

ROOT = Path(__file__).resolve().parents[2]
ALL_TABLES = {"users", "applications", "status_history", "job_analyses", "user_skills"}


def table_names(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names())
    finally:
        engine.dispose()


@pytest.fixture
def database_url(tmp_path: Path) -> str:
    """Varsayılan: geçici SQLite dosyası. `TEST_DATABASE_URL` verilirse o (boş) veritabanı kullanılır."""
    url = os.environ.get("TEST_DATABASE_URL", f"sqlite+pysqlite:///{(tmp_path / 'migration.db').as_posix()}")
    return make_settings(database_url=url).sqlalchemy_database_url


@pytest.fixture
def alembic_config(database_url: str) -> Iterator[Config]:
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    yield config
    command.downgrade(config, "base")


def test_upgrade_head_bos_veritabaninda_tablolari_kurar(alembic_config: Config, database_url: str) -> None:
    command.upgrade(alembic_config, "head")

    assert table_names(database_url) == ALL_TABLES | {"alembic_version"}


def test_migrationlar_modellerle_ayni_semayi_uretir(alembic_config: Config) -> None:
    """Model değişip migration yazılmazsa bu test kırılır (`alembic check`)."""
    command.upgrade(alembic_config, "head")

    command.check(alembic_config)


def test_modeldeki_her_tablo_migrationda_var() -> None:
    assert set(Base.metadata.tables) == ALL_TABLES


def test_downgrade_base_tum_tablolari_kaldirir(alembic_config: Config, database_url: str) -> None:
    command.upgrade(alembic_config, "head")

    command.downgrade(alembic_config, "base")

    assert table_names(database_url) == {"alembic_version"}


def test_upgrade_tekrar_calistirilinca_sorun_cikarmaz(alembic_config: Config, database_url: str) -> None:
    """Container her açılışta `alembic upgrade head` çalıştırır; şema güncelken zararsız olmalı."""
    command.upgrade(alembic_config, "head")
    command.upgrade(alembic_config, "head")

    assert table_names(database_url) == ALL_TABLES | {"alembic_version"}


def test_migration_zinciri_tek_koldan_ilerler() -> None:
    """İki kişi aynı anda migration eklerse iki uç (head) oluşur ve `upgrade head` belirsizleşir."""
    script = ScriptDirectory.from_config(Config(str(ROOT / "alembic.ini")))

    assert len(script.get_heads()) == 1


def test_container_once_migration_sonra_uygulamayi_baslatir() -> None:
    start_script = (ROOT / "scripts" / "start.sh").read_bytes()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")

    assert b"\r" not in start_script, "start.sh LF satır sonuyla kalmalı; CRLF container'da çalışmaz"
    text = start_script.decode("utf-8")
    assert "set -e" in text
    assert 0 < text.index("alembic upgrade head") < text.index("uvicorn src.backend.main:app")
    assert "scripts/start.sh" in dockerfile.split("CMD")[-1]
