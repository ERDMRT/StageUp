import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.api.errors import UNEXPECTED_ERROR_MESSAGE
from src.backend.core.logging import JsonFormatter

REQUEST_LOGGER = "src.backend.request"


@pytest.fixture
def app(app: FastAPI) -> FastAPI:
    """Gerçek uygulamaya yalnızca bu testlerde kullanılan iki uç nokta ekler."""

    @app.get("/_test/patla")
    def patla() -> None:
        raise RuntimeError("gizli-ic-ayrinti")

    @app.get("/_test/sayi/{sayi}")
    def sayi(sayi: int) -> dict[str, int]:
        return {"sayi": sayi}

    return app


def test_beklenmeyen_hata_500_doner_ve_ic_ayrinti_sizdirmaz(client: TestClient) -> None:
    response = client.get("/_test/patla")

    assert response.status_code == 500
    assert response.json() == {"detail": UNEXPECTED_ERROR_MESSAGE}
    assert "gizli-ic-ayrinti" not in response.text
    assert "RuntimeError" not in response.text


def test_beklenmeyen_hata_istek_kimligi_ve_traceback_ile_loglanir(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/_test/patla")

    errors = [r for r in caplog.records if r.name == "src.backend.api.errors"]
    assert len(errors) == 1
    record = errors[0]
    assert record.levelno == logging.ERROR
    assert record.exc_info is not None and record.exc_info[0] is RuntimeError
    assert (record.method, record.path) == ("GET", "/_test/patla")
    # Kullanıcının gördüğü kimlik ile logdaki kimlik aynı; hata bildirimi logla eşleştirilebilir.
    assert record.request_id == response.headers["X-Request-ID"]

    requests = [r for r in caplog.records if r.name == REQUEST_LOGGER]
    assert [r.status_code for r in requests] == [500]
    assert requests[0].request_id == record.request_id


def test_olmayan_yol_404_ve_detail_govdesi_doner(client: TestClient) -> None:
    response = client.get("/boyle-bir-yol-yok")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_dogrulama_hatasi_422_ve_alan_bazli_detail_doner(client: TestClient) -> None:
    response = client.get("/_test/sayi/abc")

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail[0]["loc"] == ["path", "sayi"]


def test_her_istek_bir_kez_ve_sorgu_parametresi_olmadan_loglanir(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/_test/sayi/7?token=cok-gizli")

    assert response.status_code == 200
    requests = [r for r in caplog.records if r.name == REQUEST_LOGGER]
    assert len(requests) == 1
    record = requests[0]
    assert (record.method, record.path, record.status_code) == ("GET", "/_test/sayi/7", 200)
    assert record.duration_ms >= 0
    assert record.request_id == response.headers["X-Request-ID"]
    assert "cok-gizli" not in JsonFormatter().format(record)


def test_basarili_health_istegi_info_seviyesinde_loglanmaz(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        client.get("/health")

    assert [r for r in caplog.records if r.name == REQUEST_LOGGER] == []


def test_her_istek_ayri_kimlik_alir(client: TestClient) -> None:
    first = client.get("/health").headers["X-Request-ID"]
    second = client.get("/health").headers["X-Request-ID"]

    assert first != second
