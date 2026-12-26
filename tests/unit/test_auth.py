import json
import logging
from collections.abc import Iterator
from datetime import timedelta

import pytest
from argon2 import PasswordHasher
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import delete, select, update

from src.backend.api.auth import EMAIL_TAKEN_MESSAGE, INVALID_CREDENTIALS_MESSAGE, TOO_MANY_LOGINS_MESSAGE
from src.backend.api.deps import UNAUTHENTICATED_MESSAGE
from src.backend.app import create_app
from src.backend.core import security
from src.backend.models import Base, User
from tests.conftest import TEST_JWT_SECRET, make_settings

EMAIL = "ali@ornek.com"
PASSWORD = "cok-gizli-sifre-123"
REGISTER_BODY = {"email": EMAIL, "password": PASSWORD, "full_name": "Ali Veli"}


def register(client: TestClient, **overrides: object):
    return client.post("/api/auth/register", json=REGISTER_BODY | overrides)


def login(client: TestClient, email: str = EMAIL, password: str = PASSWORD):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def token(client: TestClient) -> str:
    register(client)
    return login(client).json()["access_token"]


def stored_users(app: FastAPI) -> list[User]:
    with app.state.session_factory() as session:
        return list(session.scalars(select(User)))


# --- POST /api/auth/register ---


def test_kayit_201_doner_ve_kullaniciyi_olusturur(client: TestClient, app: FastAPI) -> None:
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "email", "full_name", "created_at"}
    assert (body["email"], body["full_name"]) == (EMAIL, "Ali Veli")
    assert [user.email for user in stored_users(app)] == [EMAIL]


def test_kayit_sifreyi_hashleyerek_saklar_ve_yanitta_dondurmez(client: TestClient, app: FastAPI) -> None:
    response = register(client)

    (user,) = stored_users(app)
    assert user.password_hash.startswith("$argon2id$")
    assert PASSWORD not in user.password_hash
    assert PASSWORD not in response.text
    assert "password" not in response.text


def test_kayit_e_postayi_kucuk_harfe_cevirir(client: TestClient) -> None:
    assert register(client, email="Ali.VELI@Ornek.com").json()["email"] == "ali.veli@ornek.com"


@pytest.mark.parametrize("full_name", [None, "", "   "])
def test_kayit_ad_soyad_olmadan_yapilabilir(client: TestClient, full_name: str | None) -> None:
    response = register(client, full_name=full_name)

    assert response.status_code == 201
    assert response.json()["full_name"] is None


@pytest.mark.parametrize("second_email", [EMAIL, "ALI@ORNEK.COM", "Ali@Ornek.com"])
def test_ayni_e_posta_ile_ikinci_kayit_409_doner(client: TestClient, app: FastAPI, second_email: str) -> None:
    register(client)

    response = register(client, email=second_email, password="baska-bir-sifre-456")

    assert response.status_code == 409
    assert response.json() == {"detail": EMAIL_TAKEN_MESSAGE}
    assert len(stored_users(app)) == 1
    # İlk kullanıcının şifresi değişmedi.
    assert login(client).status_code == 200


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"email": "e-posta-degil"}, "email"),
        ({"email": ""}, "email"),
        ({"password": "kisa123"}, "password"),
        ({"password": "x" * 129}, "password"),
        ({"full_name": "x" * 121}, "full_name"),
    ],
)
def test_gecersiz_kayit_verisi_422_doner_ve_kullanici_olusmaz(
    client: TestClient, app: FastAPI, override: dict, field: str
) -> None:
    response = register(client, **override)

    assert response.status_code == 422
    assert [error["loc"] for error in response.json()["detail"]] == [["body", field]]
    assert stored_users(app) == []


@pytest.mark.parametrize("missing", ["email", "password"])
def test_kayitta_zorunlu_alan_eksikse_422_doner(client: TestClient, missing: str) -> None:
    body = {key: value for key, value in REGISTER_BODY.items() if key != missing}

    response = client.post("/api/auth/register", json=body)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", missing]


# --- POST /api/auth/login ---


def test_giris_dogru_bilgilerle_token_doner(client: TestClient) -> None:
    user_id = register(client).json()["id"]

    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "token_type", "expires_in"}
    assert (body["token_type"], body["expires_in"]) == ("bearer", 24 * 60 * 60)
    assert security.decode_access_token(body["access_token"], secret=TEST_JWT_SECRET) == user_id


@pytest.mark.parametrize("email", ["ALI@ORNEK.COM", "  ali@ornek.com  "])
def test_giriste_e_postanin_harf_ve_bosluk_farki_onemsizdir(client: TestClient, email: str) -> None:
    register(client)

    assert login(client, email=email).status_code == 200


def test_hatali_sifre_401_doner(client: TestClient) -> None:
    register(client)

    response = login(client, password="yanlis-sifre-999")

    assert response.status_code == 401
    assert response.json() == {"detail": INVALID_CREDENTIALS_MESSAGE}
    assert response.headers["WWW-Authenticate"] == "Bearer"
    assert "access_token" not in response.text


def test_sifre_buyuk_kucuk_harfe_duyarlidir(client: TestClient) -> None:
    register(client)

    assert login(client, password=PASSWORD.upper()).status_code == 401


def test_kayitli_olmayan_e_posta_hatali_sifreyle_ayni_yaniti_alir(client: TestClient) -> None:
    """Yanıt, e-postanın kayıtlı olup olmadığını ele vermez."""
    register(client)

    wrong_password = login(client, password="yanlis-sifre-999")
    unknown_email = login(client, email="yok@ornek.com")

    assert unknown_email.status_code == wrong_password.status_code == 401
    assert unknown_email.json() == wrong_password.json()


@pytest.mark.parametrize(
    "body", [{"email": EMAIL}, {"password": PASSWORD}, {}, {"email": "", "password": ""}]
)
def test_giriste_eksik_ya_da_bos_alan_422_doner(client: TestClient, body: dict) -> None:
    register(client)

    assert client.post("/api/auth/login", json=body).status_code == 422


def test_eski_ayarli_hash_yalnizca_basarili_giriste_yenilenir(client: TestClient, app: FastAPI) -> None:
    register(client)
    weak_hash = PasswordHasher(time_cost=1, memory_cost=8, parallelism=1).hash(PASSWORD)
    with app.state.session_factory() as session:
        session.execute(update(User).values(password_hash=weak_hash))
        session.commit()

    assert login(client, password="yanlis-sifre-999").status_code == 401
    assert stored_users(app)[0].password_hash == weak_hash

    assert login(client).status_code == 200
    renewed = stored_users(app)[0].password_hash
    assert renewed != weak_hash
    assert security.needs_rehash(renewed) is False
    assert login(client).status_code == 200


# --- get_current_user / GET /api/auth/me ---


def test_me_gecerli_token_ile_kullaniciyi_doner(client: TestClient, token: str) -> None:
    response = client.get("/api/auth/me", headers=auth_header(token))

    assert response.status_code == 200
    body = response.json()
    assert (body["email"], body["full_name"]) == (EMAIL, "Ali Veli")
    assert "password" not in response.text


def test_me_her_kullaniciya_kendi_bilgisini_doner(client: TestClient, token: str) -> None:
    register(client, email="veli@ornek.com", full_name="Veli")
    other_token = login(client, email="veli@ornek.com").json()["access_token"]

    assert client.get("/api/auth/me", headers=auth_header(token)).json()["email"] == EMAIL
    assert client.get("/api/auth/me", headers=auth_header(other_token)).json()["email"] == "veli@ornek.com"


def assert_unauthenticated(response) -> None:
    assert response.status_code == 401
    assert response.json() == {"detail": UNAUTHENTICATED_MESSAGE}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_me_token_olmadan_401_doner(client: TestClient) -> None:
    assert_unauthenticated(client.get("/api/auth/me"))


@pytest.mark.parametrize(
    "header",
    ["Bearer token-degil", "Bearer ", "Basic YWxpOnNpZnJl", "token-degil", "Bearer a.b.c"],
)
def test_me_bozuk_authorization_basligi_ile_401_doner(client: TestClient, token: str, header: str) -> None:
    assert_unauthenticated(client.get("/api/auth/me", headers={"Authorization": header}))


def test_me_suresi_dolmus_token_ile_401_doner(client: TestClient) -> None:
    user_id = register(client).json()["id"]
    expired = security.create_access_token(user_id, secret=TEST_JWT_SECRET, expires_in=timedelta(seconds=-1))

    assert_unauthenticated(client.get("/api/auth/me", headers=auth_header(expired)))


def test_me_baska_anahtarla_imzalanmis_token_ile_401_doner(client: TestClient) -> None:
    user_id = register(client).json()["id"]
    forged = security.create_access_token(
        user_id, secret="saldirganin-tahmin-ettigi-baska-bir-anahtar", expires_in=timedelta(hours=1)
    )

    assert_unauthenticated(client.get("/api/auth/me", headers=auth_header(forged)))


def test_me_silinmis_kullanicinin_tokeni_ile_401_doner(client: TestClient, app: FastAPI, token: str) -> None:
    with app.state.session_factory() as session:
        session.execute(delete(User))
        session.commit()

    assert_unauthenticated(client.get("/api/auth/me", headers=auth_header(token)))


# --- gizlilik ---


def test_sifre_ve_token_loglara_yazilmaz(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.DEBUG):
        register(client)
        register(client, password="kisa")  # doğrulama hatası
        access_token = login(client).json()["access_token"]
        login(client, password="yanlis-sifre-999")
        client.get("/api/auth/me", headers=auth_header(access_token))

    assert len(caplog.records) >= 5
    logged = "\n".join(f"{record.getMessage()} {vars(record)}" for record in caplog.records)
    for secret in (PASSWORD, "yanlis-sifre-999", access_token):
        assert secret not in logged


# --- Geçersiz girdi ---


@pytest.mark.parametrize(
    "body",
    [
        {"email": EMAIL, "password": "gizli1"},  # şifre kısa
        {"password": PASSWORD},  # e-posta eksik: hata gövdenin tamamını kapsar
    ],
)
def test_dogrulama_hatasi_girilen_sifreyi_geri_dondurmez(client: TestClient, body: dict) -> None:
    response = client.post("/api/auth/register", json=body)

    assert response.status_code == 422
    assert body["password"] not in response.text
    assert {"type", "loc", "msg"} <= set(response.json()["detail"][0])


@pytest.mark.parametrize("bad_character", [r"\ud800", r"\u0000"], ids=["bozuk-unicode", "nul"])
@pytest.mark.parametrize(
    ("path", "field"),
    [("register", "email"), ("register", "full_name"), ("login", "email")],
)
def test_veritabanina_yazilamayan_karakter_422_doner(
    client: TestClient, path: str, field: str, bad_character: str
) -> None:
    fields = {"email": EMAIL, "password": PASSWORD} | {field: "ali@BOZUKornek.com"}
    body = json.dumps(fields).replace("BOZUK", bad_character)

    response = client.post(f"/api/auth/{path}", content=body, headers={"Content-Type": "application/json"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("path", ["register", "login"])
def test_bozuk_unicode_sifre_422_doner(client: TestClient, path: str) -> None:
    body = rf'{{"email": "{EMAIL}", "password": "{PASSWORD}\ud800"}}'

    response = client.post(f"/api/auth/{path}", content=body, headers={"Content-Type": "application/json"})

    assert response.status_code == 422


# --- Giriş deneme sınırı ---


@pytest.fixture
def limited_client() -> Iterator[TestClient]:
    app = create_app(make_settings(login_rate_limit=3, login_rate_window_seconds=60))
    Base.metadata.create_all(app.state.engine)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def test_cok_fazla_hatali_giris_429_doner_ve_dogru_sifre_de_bekler(limited_client: TestClient) -> None:
    register(limited_client)
    for _ in range(3):
        assert login(limited_client, password="yanlis-sifre").status_code == 401

    response = login(limited_client)

    assert response.status_code == 429
    assert response.json() == {"detail": TOO_MANY_LOGINS_MESSAGE}
    assert 0 < int(response.headers["Retry-After"]) <= 60


def test_basarili_giris_deneme_sayacini_sifirlar(limited_client: TestClient) -> None:
    register(limited_client)
    for _ in range(3):
        login(limited_client, password="yanlis-sifre")
        login(limited_client, password="yanlis-sifre")
        assert login(limited_client).status_code == 200


def test_giris_siniri_e_posta_basinadir_ve_harf_farkiyla_asilamaz(limited_client: TestClient) -> None:
    register(limited_client)
    for email in (EMAIL, EMAIL.upper(), f" {EMAIL} "):
        login(limited_client, email=email, password="yanlis-sifre")

    assert login(limited_client).status_code == 429
    assert login(limited_client, email="veli@ornek.com").status_code == 401


def test_kayitli_olmayan_e_posta_da_sinira_takilir(limited_client: TestClient) -> None:
    statuses = [login(limited_client, email="yok@ornek.com").status_code for _ in range(4)]

    assert statuses == [401, 401, 401, 429]
