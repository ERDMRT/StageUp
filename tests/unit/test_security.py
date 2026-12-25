import base64
import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from src.backend.core import security
from tests.conftest import TEST_JWT_SECRET

OTHER_SECRET = "baska-bir-uygulamanin-kullandigi-jwt-anahtari"
ONE_HOUR = timedelta(hours=1)


def make_token(claims: dict, *, secret: str = TEST_JWT_SECRET, algorithm: str = "HS256") -> str:
    return jwt.encode(claims, secret, algorithm=algorithm)


def valid_claims(**overrides: object) -> dict:
    now = datetime.now(UTC)
    return {"sub": "7", "iat": now, "exp": now + ONE_HOUR} | overrides


# --- şifre ---


def test_sifre_argon2id_ile_hashlenir_ve_duz_metin_saklanmaz() -> None:
    password_hash = security.hash_password("cok-gizli-sifre")

    assert password_hash.startswith("$argon2id$")
    assert "cok-gizli-sifre" not in password_hash


def test_ayni_sifre_her_seferinde_farkli_hash_uretir() -> None:
    assert security.hash_password("ayni-sifre") != security.hash_password("ayni-sifre")


def test_dogru_sifre_dogrulanir_yanlis_sifre_reddedilir() -> None:
    password_hash = security.hash_password("dogru-sifre")

    assert security.verify_password("dogru-sifre", password_hash) is True
    assert security.verify_password("yanlis-sifre", password_hash) is False
    assert security.verify_password("", password_hash) is False


@pytest.mark.parametrize("broken_hash", ["", "hash-degil", "$argon2id$bozuk"])
def test_bozuk_hash_hata_firlatmaz_sifreyi_reddeder(broken_hash: str) -> None:
    assert security.verify_password("herhangi", broken_hash) is False


def test_guncel_ayarlarla_uretilen_hash_yenileme_gerektirmez() -> None:
    assert security.needs_rehash(security.hash_password("sifre")) is False


# --- token ---


def test_token_uretilir_ve_kullanici_kimligine_cozulur() -> None:
    token = security.create_access_token(42, secret=TEST_JWT_SECRET, expires_in=ONE_HOUR)

    assert security.decode_access_token(token, secret=TEST_JWT_SECRET) == 42


def test_token_suresi_ve_algoritmasi_beklendigi_gibidir() -> None:
    token = security.create_access_token(42, secret=TEST_JWT_SECRET, expires_in=timedelta(minutes=30))

    claims = jwt.decode(token, TEST_JWT_SECRET, algorithms=["HS256"])
    assert jwt.get_unverified_header(token)["alg"] == "HS256"
    assert claims["sub"] == "42"
    assert claims["exp"] - claims["iat"] == 30 * 60


def test_suresi_dolmus_token_reddedilir() -> None:
    token = security.create_access_token(42, secret=TEST_JWT_SECRET, expires_in=timedelta(seconds=-1))

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(token, secret=TEST_JWT_SECRET)


def test_baska_anahtarla_imzalanmis_token_reddedilir() -> None:
    token = security.create_access_token(42, secret=OTHER_SECRET, expires_in=ONE_HOUR)

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(token, secret=TEST_JWT_SECRET)


def test_icerigi_degistirilmis_token_reddedilir() -> None:
    header, _, signature = security.create_access_token(
        42, secret=TEST_JWT_SECRET, expires_in=ONE_HOUR
    ).split(".")
    forged_payload = base64.urlsafe_b64encode(json.dumps(valid_claims(sub="1"), default=str).encode())

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(
            f"{header}.{forged_payload.decode().rstrip('=')}.{signature}", secret=TEST_JWT_SECRET
        )


def test_imzasiz_alg_none_token_reddedilir() -> None:
    token = make_token(valid_claims(), secret="", algorithm="none")

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(token, secret=TEST_JWT_SECRET)


def test_baska_algoritmayla_imzalanmis_token_reddedilir() -> None:
    token = make_token(valid_claims(), secret=TEST_JWT_SECRET * 2, algorithm="HS512")

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(token, secret=TEST_JWT_SECRET * 2)


@pytest.mark.parametrize("missing", ["sub", "exp", "iat"])
def test_zorunlu_alani_eksik_token_reddedilir(missing: str) -> None:
    claims = valid_claims()
    del claims[missing]

    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(make_token(claims), secret=TEST_JWT_SECRET)


def test_kullanici_kimligi_sayi_olmayan_token_reddedilir() -> None:
    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(make_token(valid_claims(sub="admin")), secret=TEST_JWT_SECRET)


@pytest.mark.parametrize("garbage", ["", "token-degil", "a.b.c", "Bearer x"])
def test_token_olmayan_metin_reddedilir(garbage: str) -> None:
    with pytest.raises(security.InvalidTokenError):
        security.decode_access_token(garbage, secret=TEST_JWT_SECRET)
