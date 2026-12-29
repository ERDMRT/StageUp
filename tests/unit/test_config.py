from pathlib import Path

import pytest
from pydantic import ValidationError

from src.backend.core.config import Settings
from tests.conftest import TEST_JWT_SECRET, make_settings

ENV_VARS = ("DATABASE_URL", "JWT_SECRET", "GEMINI_API_KEY", "LLM_MODEL", "LOG_LEVEL", "CORS_ORIGINS")
ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Geliştiricinin kendi ortam değişkenleri testleri etkilemesin."""
    for name in ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_ayarlar_ortam_degiskenlerinden_okunur(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@db:5432/stageup")
    monkeypatch.setenv("JWT_SECRET", f"ortamdan-{TEST_JWT_SECRET}")
    monkeypatch.setenv("LLM_MODEL", "ornek-model")

    settings = Settings(_env_file=None)

    assert settings.database_url == "postgresql://u:p@db:5432/stageup"
    assert settings.jwt_secret.get_secret_value() == f"ortamdan-{TEST_JWT_SECRET}"
    assert settings.llm_model == "ornek-model"
    assert settings.gemini_api_key is None
    assert settings.log_level == "INFO"


def test_ayarlar_env_dosyasindan_okunur_ve_bilinmeyen_degiskenler_yok_sayilir(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://u:p@localhost:5432/stageup\n"
        f"JWT_SECRET=dosyadan-{TEST_JWT_SECRET}\n"
        "GEMINI_API_KEY=sahte-anahtar\n"
        "BASKA_BIR_DEGISKEN=1\n",
        encoding="utf-8",
    )

    settings = Settings(_env_file=env_file)

    assert settings.jwt_secret.get_secret_value() == f"dosyadan-{TEST_JWT_SECRET}"
    assert settings.gemini_api_key is not None
    assert settings.gemini_api_key.get_secret_value() == "sahte-anahtar"


def test_ortam_degiskeni_env_dosyasini_ezer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(f"DATABASE_URL=sqlite://\nJWT_SECRET=dosyadan-{TEST_JWT_SECRET}\n", encoding="utf-8")
    monkeypatch.setenv("JWT_SECRET", f"ortamdan-{TEST_JWT_SECRET}")

    assert Settings(_env_file=env_file).jwt_secret.get_secret_value() == f"ortamdan-{TEST_JWT_SECRET}"


@pytest.mark.parametrize("missing", ["DATABASE_URL", "JWT_SECRET"])
def test_zorunlu_degisken_eksikse_uygulama_acilmaz(missing: str, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in {"DATABASE_URL": "sqlite://", "JWT_SECRET": TEST_JWT_SECRET}.items():
        if name != missing:
            monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError) as error:
        Settings(_env_file=None)

    assert [e["loc"] for e in error.value.errors()] == [(missing.lower(),)]


@pytest.mark.parametrize("name", ["DATABASE_URL", "JWT_SECRET"])
def test_zorunlu_degisken_bos_birakilamaz(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    monkeypatch.setenv("JWT_SECRET", TEST_JWT_SECRET)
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
    settings = make_settings(jwt_secret="cok-gizli-jwt" * 3, gemini_api_key="cok-gizli-anahtar")

    assert "cok-gizli" not in repr(settings)
    assert "cok-gizli" not in str(settings.model_dump())


def test_log_seviyesi_kucuk_harfle_de_kabul_edilir() -> None:
    assert make_settings(log_level="debug").log_level == "DEBUG"


def test_gecersiz_log_seviyesi_reddedilir() -> None:
    with pytest.raises(ValidationError):
        make_settings(log_level="gurultulu")


@pytest.mark.parametrize("length", [1, 31])
def test_kisa_jwt_anahtari_reddedilir(length: int) -> None:
    with pytest.raises(ValidationError):
        make_settings(jwt_secret="x" * length)


def test_env_example_ile_uygulama_ayarlari_okunabilir() -> None:
    """README'deki `cp .env.example .env` adımından sonra uygulama ek ayar istemeden açılabilmeli."""
    settings = Settings(_env_file=ROOT / ".env.example")

    assert settings.cors_origins == ["http://localhost:5173"]


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("", []),
        ("https://a.com", ["https://a.com"]),
        (" https://a.com/ , http://localhost:5173 ,", ["https://a.com", "http://localhost:5173"]),
    ],
)
def test_cors_adresleri_virgulle_ayrilir(
    value: str, expected: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("CORS_ORIGINS", value)

    assert make_settings().cors_origins == expected


@pytest.mark.parametrize("value", ["*", "https://*.ornek.com", "ornek.com", "https://ornek.com/yol"])
def test_joker_ya_da_eksik_cors_adresi_reddedilir(value: str) -> None:
    with pytest.raises(ValidationError):
        make_settings(cors_origins=value)
