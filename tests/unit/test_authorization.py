"""Yetki kenar durumları: token'sız ve süresi dolmuş token ile erişim 401, başkasının kaydı 404 döner."""

import re
from datetime import date, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from src.backend.api.analyses import get_job_analyzer
from src.backend.api.deps import UNAUTHENTICATED_MESSAGE
from src.backend.app import create_app
from src.backend.core.security import create_access_token
from src.backend.models import Application, JobAnalysis, User
from tests.conftest import TEST_JWT_SECRET, make_settings

PASSWORD = "test-sifresi-1"
NOT_FOUND = {"detail": "Başvuru bulunamadı."}
MISSING_ID = 999_999

# Token istemeyen uçlar. Buraya yazılmayan her /api ucu aşağıdaki 401 testlerine kendiliğinden girer.
PUBLIC_ENDPOINTS = {("POST", "/api/auth/register"), ("POST", "/api/auth/login")}


def api_endpoints() -> set[tuple[str, str]]:
    paths = create_app(make_settings()).openapi()["paths"]
    return {
        (method.upper(), path)
        for path, operations in paths.items()
        if path.startswith("/api/")
        for method in operations
    }


ENDPOINTS = api_endpoints()
PROTECTED_ENDPOINTS = sorted(ENDPOINTS - PUBLIC_ENDPOINTS)


def sign_up(client: TestClient, email: str) -> dict[str, str]:
    body = {"email": email, "password": PASSWORD}
    assert client.post("/api/auth/register", json=body).status_code == 201
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ali(client: TestClient) -> dict[str, str]:
    return sign_up(client, "ali@ornek.com")


@pytest.fixture
def veli(client: TestClient) -> dict[str, str]:
    return sign_up(client, "veli@ornek.com")


@pytest.fixture
def ali_id(app: FastAPI, ali: dict[str, str]) -> int:
    with app.state.session_factory() as session:
        return session.scalars(select(User.id).where(User.email == "ali@ornek.com")).one()


@pytest.fixture
def alis_application(app: FastAPI, ali_id: int) -> int:
    with app.state.session_factory() as session:
        application = Application(
            user_id=ali_id, company="Örnek", position="Stajyer", applied_at=date(2026, 12, 1)
        )
        session.add(application)
        session.commit()
        return application.id


def request_endpoint(client: TestClient, method: str, path: str, headers: dict[str, str] | None = None):
    return client.request(method, re.sub(r"\{\w+\}", "1", path), headers=headers)


def assert_unauthenticated(response) -> None:
    assert response.status_code == 401
    assert response.json() == {"detail": UNAUTHENTICATED_MESSAGE}
    assert response.headers["WWW-Authenticate"] == "Bearer"


# --- 401: token yok ya da süresi dolmuş ---


def test_korumali_uclar_listesi_bos_degildir() -> None:
    """Liste şemadan üretilir; şema boş gelirse aşağıdaki testler sessizce atlanmasın."""
    assert PUBLIC_ENDPOINTS <= ENDPOINTS
    assert {
        ("GET", "/api/auth/me"),
        ("GET", "/api/applications"),
        ("DELETE", "/api/applications/{application_id}"),
        ("POST", "/api/analyses"),
    } <= set(PROTECTED_ENDPOINTS)


@pytest.mark.parametrize(("method", "path"), PROTECTED_ENDPOINTS)
def test_token_olmadan_401_doner(client: TestClient, method: str, path: str) -> None:
    assert_unauthenticated(request_endpoint(client, method, path))


@pytest.mark.parametrize(("method", "path"), PROTECTED_ENDPOINTS)
def test_suresi_dolmus_token_ile_401_doner(client: TestClient, ali_id: int, method: str, path: str) -> None:
    expired = create_access_token(ali_id, secret=TEST_JWT_SECRET, expires_in=timedelta(seconds=-1))

    assert_unauthenticated(request_endpoint(client, method, path, {"Authorization": f"Bearer {expired}"}))


def test_suresi_dolmus_token_kaydi_degistiremez(
    client: TestClient, ali: dict[str, str], ali_id: int, alis_application: int
) -> None:
    """Token'ın sahibi kaydın da sahibi olsa bile süresi dolmuş token ile işlem yapılamaz."""
    url = f"/api/applications/{alis_application}"
    before = client.get(url, headers=ali).json()
    expired = create_access_token(ali_id, secret=TEST_JWT_SECRET, expires_in=timedelta(seconds=-1))
    headers = {"Authorization": f"Bearer {expired}"}

    assert_unauthenticated(client.patch(url, json={"company": "Değişti"}, headers=headers))
    assert_unauthenticated(client.delete(url, headers=headers))

    after = client.get(url, headers=ali)
    assert (after.status_code, after.json()) == (200, before)


# --- 404: başkasının kaydı ---


@pytest.mark.parametrize(
    ("method", "body"), [("GET", None), ("PATCH", {"company": "Değişti"}), ("DELETE", None)]
)
def test_baskasinin_basvurusu_404_doner_ve_degismez(
    client: TestClient,
    ali: dict[str, str],
    veli: dict[str, str],
    alis_application: int,
    method: str,
    body: dict | None,
) -> None:
    url = f"/api/applications/{alis_application}"
    before = client.get(url, headers=ali).json()

    others = client.request(method, url, json=body, headers=veli)
    missing = client.request(method, f"/api/applications/{MISSING_ID}", json=body, headers=veli)

    assert (others.status_code, others.json()) == (404, NOT_FOUND)
    assert (missing.status_code, missing.json()) == (404, NOT_FOUND)
    after = client.get(url, headers=ali)
    assert (after.status_code, after.json()) == (200, before)


def test_baskasinin_basvurusu_listede_gorunmez(
    client: TestClient, veli: dict[str, str], alis_application: int
) -> None:
    response = client.get("/api/applications", headers=veli)

    assert (response.status_code, response.json()) == (200, [])


def test_baskasinin_basvurusuna_analiz_eklenemez(
    app: FastAPI, client: TestClient, veli: dict[str, str], alis_application: int
) -> None:
    class UnusedAnalyzer:
        def extract_requirements(self, job_text: str) -> None:
            raise AssertionError("Yetkisiz istek LLM'e gitmemeli")

    app.dependency_overrides[get_job_analyzer] = UnusedAnalyzer

    response = client.post(
        "/api/analyses", json={"job_text": "ilan", "application_id": alis_application}, headers=veli
    )

    assert (response.status_code, response.json()) == (404, NOT_FOUND)
    with app.state.session_factory() as session:
        assert session.scalars(select(JobAnalysis)).all() == []
