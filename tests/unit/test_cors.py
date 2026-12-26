from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from src.backend.app import create_app
from tests.conftest import make_settings

FRONTEND = "https://stageup.ornek.com"
ALLOW_ORIGIN = "access-control-allow-origin"


@pytest.fixture
def cors_client() -> Iterator[TestClient]:
    with TestClient(create_app(make_settings(cors_origins=FRONTEND))) as client:
        yield client


def preflight(client: TestClient, origin: str, *, method: str = "POST") -> Response:
    return client.options(
        "/api/auth/login",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )


def test_izinli_adres_on_kontrolden_gecer(cors_client: TestClient) -> None:
    response = preflight(cors_client, FRONTEND)

    assert response.status_code == 200
    assert response.headers[ALLOW_ORIGIN] == FRONTEND


@pytest.mark.parametrize("method", ["GET", "POST", "PATCH", "DELETE"])
def test_apinin_kullandigi_metotlara_izin_verilir(cors_client: TestClient, method: str) -> None:
    assert preflight(cors_client, FRONTEND, method=method).status_code == 200


@pytest.mark.parametrize(
    "origin",
    [
        "https://kotu-site.com",
        "http://stageup.ornek.com",  # https değil
        "https://stageup.ornek.com.kotu-site.com",
        "https://alt.stageup.ornek.com",
        "null",
    ],
)
def test_baska_adresler_reddedilir(cors_client: TestClient, origin: str) -> None:
    response = preflight(cors_client, origin)

    assert response.status_code == 400
    assert ALLOW_ORIGIN not in response.headers
    assert ALLOW_ORIGIN not in cors_client.get("/health", headers={"Origin": origin}).headers


def test_izinli_adres_yaniti_ve_istek_kimligini_okuyabilir(cors_client: TestClient) -> None:
    response = cors_client.get("/health", headers={"Origin": FRONTEND})

    assert response.headers[ALLOW_ORIGIN] == FRONTEND
    assert "X-Request-ID" in response.headers["access-control-expose-headers"]


def test_ayar_verilmezse_hicbir_adrese_izin_verilmez(client: TestClient) -> None:
    assert ALLOW_ORIGIN not in client.get("/health", headers={"Origin": FRONTEND}).headers
    assert preflight(client, FRONTEND).status_code == 400
