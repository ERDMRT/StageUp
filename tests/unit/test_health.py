import logging
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from src.backend.app import create_app
from src.backend.core.database import create_db_engine, create_session_factory
from src.backend.repositories import health as health_repository
from tests.conftest import TEST_DATABASE_URL, make_settings


def unreachable_database_url(tmp_path: Path) -> str:
    """Var olmayan bir klasördeki dosya: motor kurulur ama ilk bağlantı hata verir."""
    return f"sqlite+pysqlite:///{(tmp_path / 'yok' / 'veritabani.db').as_posix()}"


def test_health_veritabani_acikken_200_ve_ok_doner(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_veritabani_kapaliyken_de_200_doner_ve_durumu_bildirir(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    app = create_app(make_settings(database_url=unreachable_database_url(tmp_path)))

    with caplog.at_level(logging.WARNING), TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "down"}

    warnings = [r for r in caplog.records if r.name == "src.backend.services.health"]
    assert len(warnings) == 1
    assert warnings[0].levelno == logging.WARNING
    assert warnings[0].error_type == "OperationalError"
    # Bağlantı adresi şifre içerebilir; loga düşmemeli.
    assert "veritabani.db" not in caplog.text


def test_health_kimlik_dogrulama_istemez_ve_istek_kimligi_doner(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert len(response.headers["X-Request-ID"]) == 32


def test_health_yalnizca_get_kabul_eder(client: TestClient) -> None:
    response = client.post("/health")

    assert response.status_code == 405
    assert response.json() == {"detail": "Method Not Allowed"}


def test_ping_erisilebilir_veritabaninda_hata_vermez() -> None:
    session_factory = create_session_factory(create_db_engine(TEST_DATABASE_URL))

    with session_factory() as session:
        health_repository.ping(session)


def test_ping_erisilemeyen_veritabaninda_hata_firlatir(tmp_path: Path) -> None:
    session_factory = create_session_factory(create_db_engine(unreachable_database_url(tmp_path)))

    with session_factory() as session, pytest.raises(OperationalError):
        health_repository.ping(session)
