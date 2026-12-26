from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.backend.api.deps import RATE_LIMITED_MESSAGE, limit_analysis_requests
from src.backend.core.config import Settings
from src.backend.core.rate_limit import RateLimiter
from tests.conftest import make_settings

ANALYSES_PATH = "/api/analyses"


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


# --- RateLimiter ---


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def limiter(clock: FakeClock) -> RateLimiter:
    return RateLimiter(limit=2, window_seconds=60, clock=clock)


def test_sinira_kadar_izin_verir_sonra_bekleme_suresi_doner(limiter: RateLimiter, clock: FakeClock) -> None:
    assert limiter.hit("ali") is None
    clock.now += 10
    assert limiter.hit("ali") is None

    clock.now += 5
    assert limiter.hit("ali") == 45  # ilk istek 60 saniyelik pencereden 45 saniye sonra çıkar


def test_pencere_kayinca_yeniden_izin_verir(limiter: RateLimiter, clock: FakeClock) -> None:
    limiter.hit("ali")
    clock.now += 30
    limiter.hit("ali")

    clock.now += 30  # yalnızca ilk istek eskidi
    assert limiter.hit("ali") is None
    assert limiter.hit("ali") == 30


def test_her_anahtar_ayri_sayilir(limiter: RateLimiter) -> None:
    limiter.hit("ali")
    limiter.hit("ali")

    assert limiter.hit("ali") is not None
    assert limiter.hit("veli") is None


def test_sifirlama_yalnizca_verilen_anahtari_etkiler(limiter: RateLimiter) -> None:
    for key in ("ali", "ali", "veli", "veli"):
        limiter.hit(key)

    limiter.reset("ali")
    limiter.reset("hic-istek-yapmamis")

    assert limiter.hit("ali") is None
    assert limiter.hit("veli") is not None


def test_reddedilen_istek_bekleme_suresini_uzatmaz(limiter: RateLimiter, clock: FakeClock) -> None:
    limiter.hit("ali")
    limiter.hit("ali")
    for _ in range(5):
        clock.now += 10
        assert limiter.hit("ali") is not None

    clock.now += 10
    assert limiter.hit("ali") is None


def test_bekleme_suresi_en_az_bir_saniyedir(limiter: RateLimiter, clock: FakeClock) -> None:
    limiter.hit("ali")
    limiter.hit("ali")
    clock.now += 59.99

    assert limiter.hit("ali") == 1


def test_suresi_gecen_anahtarlar_bellekten_silinir(limiter: RateLimiter, clock: FakeClock) -> None:
    for user_id in range(100):
        limiter.hit(user_id)

    clock.now += 61
    limiter.hit("ali")

    assert list(limiter._hits) == ["ali"]


# --- limit_analysis_requests ---


@pytest.fixture
def settings() -> Settings:
    return make_settings(analysis_rate_limit=2, analysis_rate_window_seconds=600)


@pytest.fixture
def app(app: FastAPI) -> FastAPI:
    @app.post("/_test/analiz")
    def analiz(_: Annotated[None, Depends(limit_analysis_requests)]) -> dict[str, bool]:
        return {"ok": True}

    return app


def token_for(client: TestClient, email: str) -> dict[str, str]:
    credentials = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_sinir_asilinca_429_ve_retry_after_doner(client: TestClient) -> None:
    headers = token_for(client, "ali@ornek.com")
    assert [client.post("/_test/analiz", headers=headers).status_code for _ in range(2)] == [200, 200]

    response = client.post("/_test/analiz", headers=headers)

    assert response.status_code == 429
    assert response.json() == {"detail": RATE_LIMITED_MESSAGE}
    assert 1 <= int(response.headers["Retry-After"]) <= 600


def test_bir_kullanicinin_siniri_digerini_etkilemez(client: TestClient) -> None:
    ali, veli = token_for(client, "ali@ornek.com"), token_for(client, "veli@ornek.com")
    for _ in range(3):
        client.post("/_test/analiz", headers=ali)

    assert client.post("/_test/analiz", headers=ali).status_code == 429
    assert client.post("/_test/analiz", headers=veli).status_code == 200


def test_giris_yapmayan_istek_429_degil_401_alir(client: TestClient) -> None:
    assert [client.post("/_test/analiz").status_code for _ in range(4)] == [401] * 4


def test_analiz_ucu_eklendiginde_istek_sinirina_tabidir(client: TestClient, app: FastAPI) -> None:
    """K2-02 `POST /api/analyses`'i sınırsız eklerse bu test kırılır."""
    if "post" not in app.openapi()["paths"].get(ANALYSES_PATH, {}):
        pytest.skip("POST /api/analyses henüz yok (K2-02); eklenince bu test kendiliğinden devreye girer")
    headers = token_for(client, "ali@ornek.com")

    # Boş gövde LLM'e ulaşmadan 422 alır; yine de sayılır.
    statuses = [client.post(ANALYSES_PATH, json={}, headers=headers).status_code for _ in range(3)]

    assert statuses == [422, 422, 429]
