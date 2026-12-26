from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.api.frontend import mount_frontend

INDEX = "<!doctype html><title>StageUp</title>"


@pytest.fixture
def dist(tmp_path: Path) -> Path:
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text(INDEX, encoding="utf-8")
    (tmp_path / "assets" / "app.js").write_text("console.log('merhaba')", encoding="utf-8")
    return tmp_path


@pytest.fixture
def frontend_client(app: FastAPI, dist: Path) -> TestClient:
    app.add_api_route("/api/deneme", lambda: {"ok": True}, methods=["POST"])
    mount_frontend(app, dist)
    return TestClient(app)


@pytest.mark.parametrize("path", ["/", "/applications", "/applications/12", "/apiler"])
def test_sayfa_yollari_arayuzu_doner(frontend_client: TestClient, path: str) -> None:
    response = frontend_client.get(path)

    assert response.status_code == 200
    assert response.text == INDEX


def test_derlenmis_dosya_sunulur(frontend_client: TestClient) -> None:
    response = frontend_client.get("/assets/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]


@pytest.mark.parametrize("path", ["/api", "/api/olmayan", "/assets/eski.js"])
def test_olmayan_api_yolu_ve_dosya_404_doner(frontend_client: TestClient, path: str) -> None:
    response = frontend_client.get(path)

    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}


def test_api_yolunda_yanlis_metot_405_doner(frontend_client: TestClient) -> None:
    assert frontend_client.get("/api/deneme").status_code == 405
    assert frontend_client.post("/api/deneme").json() == {"ok": True}


def test_saglik_kontrolu_arayuzden_etkilenmez(frontend_client: TestClient) -> None:
    assert frontend_client.get("/health").json()["status"] == "ok"


@pytest.mark.parametrize("path", ["/../gizli.txt", "/%2e%2e/gizli.txt", "/..%2fgizli.txt"])
def test_dist_disindaki_dosya_sunulmaz(frontend_client: TestClient, dist: Path, path: str) -> None:
    (dist.parent / "gizli.txt").write_text("gizli", encoding="utf-8")

    response = frontend_client.get(path)

    assert "gizli" not in response.text


def test_arayuz_derlenmemisse_uygulama_yine_calisir(app: FastAPI, tmp_path: Path) -> None:
    mount_frontend(app, tmp_path / "yok")
    client = TestClient(app)

    assert client.get("/health").status_code == 200
    assert client.get("/").status_code == 404
