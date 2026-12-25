from pathlib import Path

import pytest
from pydantic import ValidationError

from src.backend.core.config import Settings
from tests.conftest import make_settings

ENV_VARS = ("DATABASE_URL", "JWT_SECRET", "GEMINI_API_KEY", "LLM_MODEL", "LOG_LEVEL")


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Geliştiricinin kendi ortam değişkenleri testleri etkilemesin."""
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_ayarlar_ortam_degiskenlerinden_okunur(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@db:5432/stageup")
    monkeypatch.setenv("JWT_SECRET", "ortamdan-gelen")
    monkeypatch.setenv("LLM_MODEL", "ornek-model")

    settings = Settings(_env_file=None)

    assert settings.database_url == "postgresql://u:p@db:5432/stageup"
    assert settings.jwt_secret.get_secret_value() == "ortamdan-gelen"
    assert settings.llm_model == "ornek-model"
    assert settings.gemini_api_key is None
    assert settings.log_level == "INFO"


def test_ayarlar_env_dosyasindan_okunur_ve_bilinmeyen_degiskenler_yok_sayilir(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://u:p@localhost:5432/stageup\n"
        "JWT_SECRET=dosyadan-gelen\n"
        "GEMINI_API_KEY=sahte-anahtar\n"
        "BASKA_BIR_DEGISKEN=1\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.jwt_secret.get_secret_value() == "dosyadan-gelen"
    assert settings.gemini_api_key is not None
    assert settings.gemini_api_key.get_secret_value() == "sahte-anahtar"


def test_ortam_degiskeni_env_dosyasini_ezer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("DATABASE_URL=sqlite://\nJWT_SECRET=dosyadan\n", encoding="utf-8")
    monkeypatch.setenv("JWT_SECRET", "ortamdan")

    assert Settings(_env_file=env_file).jwt_secret.get_secret_value() == "ortamdan"


@pytest.mark.parametrize("missing", ["DATABASE_URL", "JWT_SECRET"])
def test_zorunlu_degisken_eksikse_uygulama_acilmaz(missing: str, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in {"DATABASE_URL": "sqlite://", "JWT_SECRET": "x"}.items():
        if name != missing:
            monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)

    assert [e["loc"] for e in error.value.errors()] == [(missing.lower(),)]


@pytest.mark.parametrize("name", ["DATABASE_URL", "JWT_SECRET"])
def test_zorunlu_degisken_bos_birakilamaz(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    monkeypatch.setenv("JWT_SECRET", "x")
    monkeypatch.setenv(name, "")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


@pytest.mark.parametrize(
    ("database_url", "expected"),
    [
        ("postgresql://u:p@host:5432/db", "postgresql+psycopg://u:p@host:5432/db"),
        ("postgres://u:p@host/db?sslmode=require", "postgresql+psycopg://u:p@host/db?sslmode=require"),
        ("postgresql+psycopg://u:p@host/db", "postgresql+psycopg://u:p@host/db"),
        ("sqlite+pysqlite:///:memory:", "sqlite+pysqlite:///:memory:"),
    ],
)
def test_postgres_adresi_psycopg_surucusune_cevrilir(database_url: str, expected: str) -> None:
    assert make_settings(database_url=database_url).sqlalchemy_database_url == expected


def test_gizli_degerler_repr_ciktisinda_gorunmez() -> None:
    settings = make_settings(jwt_secret="cok-gizli-jwt", gemini_api_key="cok-gizli-anahtar")

    assert "cok-gizli" not in repr(settings)
    assert "cok-gizli" not in str(settings.model_dump())


def test_log_seviyesi_kucuk_harfle_de_kabul_edilir() -> None:
    assert make_settings(log_level="debug").log_level == "DEBUG"


def test_gecersiz_log_seviyesi_reddedilir() -> None:
    with pytest.raises(ValidationError):
        make_settings(log_level="gurultulu")
