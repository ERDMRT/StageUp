from datetime import date

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from src.backend.models import Application, ApplicationStatus, JobAnalysis, StatusHistory, User

URL = "/api/applications"
PASSWORD = "test-sifresi-1"
BODY = {
    "company": "Örnek A.Ş.",
    "position": "Backend Stajyeri",
    "job_url": "https://ornek.com/ilan/1",
    "applied_at": "2026-12-01",
    "notes": "Kariyer fuarında tanıştık",
}
REQUIRED_BODY = {key: BODY[key] for key in ("company", "position", "applied_at")}
NOT_FOUND = {"detail": "Başvuru bulunamadı."}
MISSING_ID = 999_999

INVALID_FIELDS = [
    ("company", ""),
    ("company", "   "),
    ("company", None),
    ("company", "a" * 201),
    ("company", "nul\x00karakteri"),
    ("position", ""),
    ("position", None),
    ("position", "a" * 201),
    ("position", "nul\x00karakteri"),
    ("applied_at", "dün"),
    ("applied_at", "2026-02-30"),
    ("applied_at", None),
    ("job_url", "ornek"),
    ("job_url", "javascript:alert(1)"),
    ("job_url", "ftp://ornek.com/ilan"),
    ("job_url", "https://ornek.com/nul\x00karakteri"),
    ("job_url", "https://ornek.com/" + "a" * 2048),
    ("notes", "nul\x00karakteri"),
    ("notes", "a" * 10_001),
]


def sign_up(client: TestClient, email: str) -> dict[str, str]:
    body = {"email": email, "password": PASSWORD}
    client.post("/api/auth/register", json=body)
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ali(client: TestClient) -> dict[str, str]:
    return sign_up(client, "ali@ornek.com")


@pytest.fixture
def veli(client: TestClient) -> dict[str, str]:
    return sign_up(client, "veli@ornek.com")


def create(client: TestClient, headers: dict[str, str], **overrides: object) -> dict:
    response = client.post(URL, json=BODY | overrides, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


# --- Ortak: kimlik ve sahiplik ---


@pytest.mark.parametrize(
    ("method", "path"),
    [("GET", URL), ("POST", URL), ("GET", f"{URL}/1"), ("PATCH", f"{URL}/1"), ("DELETE", f"{URL}/1")],
)
def test_token_olmadan_401_doner(client: TestClient, method: str, path: str) -> None:
    assert client.request(method, path).status_code == 401


@pytest.mark.parametrize(("method", "body"), [("GET", None), ("PATCH", {"company": "X"}), ("DELETE", None)])
def test_baskasinin_basvurusu_ile_olmayan_basvuru_ayni_404u_doner(
    client: TestClient, ali: dict[str, str], veli: dict[str, str], method: str, body: dict | None
) -> None:
    application = create(client, ali)

    for application_id in (application["id"], MISSING_ID):
        response = client.request(method, f"{URL}/{application_id}", json=body, headers=veli)
        assert (response.status_code, response.json()) == (404, NOT_FOUND)

    assert client.get(f"{URL}/{application['id']}", headers=ali).json() == application


@pytest.mark.parametrize("application_id", ["abc", "0", "-1", str(2**31)])
def test_gecersiz_id_422_doner(client: TestClient, ali: dict[str, str], application_id: str) -> None:
    assert client.get(f"{URL}/{application_id}", headers=ali).status_code == 422


# --- POST /api/applications ---


def test_olusturma_201_ve_basvuruyu_doner(client: TestClient, ali: dict[str, str]) -> None:
    created = create(client, ali)

    assert set(created) == {*BODY, "id", "status", "interview_at", "created_at", "updated_at"}
    assert {key: created[key] for key in BODY} == BODY
    assert created["status"] == "applied"


def test_olusturma_token_sahibine_yazar(client: TestClient, app: FastAPI, ali: dict[str, str]) -> None:
    created = create(client, ali, user_id=MISSING_ID)

    with app.state.session_factory() as session:
        owner = session.scalar(
            select(User.email).join(Application, Application.user_id == User.id).where(
                Application.id == created["id"]
            )
        )
    assert owner == "ali@ornek.com"


def test_ilan_linki_ve_not_opsiyoneldir(client: TestClient, ali: dict[str, str]) -> None:
    response = client.post(URL, json=REQUIRED_BODY, headers=ali)

    assert response.status_code == 201
    assert (response.json()["job_url"], response.json()["notes"]) == (None, None)


def test_bos_birakilan_opsiyonel_alanlar_null_olur(client: TestClient, ali: dict[str, str]) -> None:
    created = create(client, ali, job_url=" ", notes="")

    assert (created["job_url"], created["notes"]) == (None, None)


def test_metinlerin_basindaki_ve_sonundaki_bosluklar_atilir(client: TestClient, ali: dict[str, str]) -> None:
    created = create(client, ali, company="  Örnek A.Ş. ", job_url=" https://ornek.com ")

    assert (created["company"], created["job_url"]) == ("Örnek A.Ş.", "https://ornek.com")


def test_yeni_basvurunun_durumu_istekle_belirlenemez(client: TestClient, ali: dict[str, str]) -> None:
    assert create(client, ali, status="offer")["status"] == "applied"


@pytest.mark.parametrize("missing", list(REQUIRED_BODY))
def test_zorunlu_alan_eksikse_422_doner(client: TestClient, ali: dict[str, str], missing: str) -> None:
    body = {key: value for key, value in BODY.items() if key != missing}

    response = client.post(URL, json=body, headers=ali)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", missing]


@pytest.mark.parametrize(("field", "value"), INVALID_FIELDS)
def test_olusturmada_gecersiz_alan_422_doner_ve_kayit_acilmaz(
    client: TestClient, ali: dict[str, str], field: str, value: object
) -> None:
    response = client.post(URL, json=BODY | {field: value}, headers=ali)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][:2] == ["body", field]
    assert client.get(URL, headers=ali).json() == []


# --- GET /api/applications ve /api/applications/{id} ---


def test_liste_yalnizca_kendi_basvurularini_yeniden_eskiye_doner(
    client: TestClient, ali: dict[str, str], veli: dict[str, str]
) -> None:
    old = create(client, ali, applied_at="2026-11-01")
    new = create(client, ali, applied_at="2026-12-05")
    new_later = create(client, ali, applied_at="2026-12-05")
    create(client, veli)

    response = client.get(URL, headers=ali)

    assert response.status_code == 200
    assert response.json() == [new_later, new, old]


def test_tek_basvuru_doner(client: TestClient, ali: dict[str, str]) -> None:
    created = create(client, ali)

    response = client.get(f"{URL}/{created['id']}", headers=ali)

    assert (response.status_code, response.json()) == (200, created)


# --- PATCH /api/applications/{id} ---


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("company", "Yeni Şirket"),
        ("position", "Veri Stajyeri"),
        ("job_url", "https://yeni.com/ilan"),
        ("job_url", None),
        ("applied_at", "2026-12-10"),
        ("notes", "Yeni not"),
        ("notes", None),
    ],
)
def test_guncelleme_yalnizca_gonderilen_alani_degistirir(
    client: TestClient, ali: dict[str, str], field: str, value: object
) -> None:
    created = create(client, ali)

    response = client.patch(f"{URL}/{created['id']}", json={field: value}, headers=ali)

    assert response.status_code == 200
    expected = {key: item for key, item in (created | {field: value}).items() if key != "updated_at"}
    assert {key: item for key, item in response.json().items() if key != "updated_at"} == expected
    assert client.get(f"{URL}/{created['id']}", headers=ali).json() == response.json()


def test_guncelleme_durumu_degistirmez(client: TestClient, ali: dict[str, str]) -> None:
    """Durum yalnızca durum makinesinden geçer (AGENTS.md kural 4)."""
    created = create(client, ali)

    response = client.patch(f"{URL}/{created['id']}", json={"status": "offer"}, headers=ali)

    assert (response.status_code, response.json()["status"]) == (200, "applied")


@pytest.mark.parametrize(("field", "value"), INVALID_FIELDS)
def test_guncellemede_gecersiz_alan_422_doner_ve_kayit_degismez(
    client: TestClient, ali: dict[str, str], field: str, value: object
) -> None:
    created = create(client, ali)

    response = client.patch(f"{URL}/{created['id']}", json={field: value}, headers=ali)

    assert response.status_code == 422
    assert client.get(f"{URL}/{created['id']}", headers=ali).json() == created


# --- DELETE /api/applications/{id} ---


def test_silme_204_doner_ve_yalnizca_o_basvuruyu_siler(client: TestClient, ali: dict[str, str]) -> None:
    deleted, kept = create(client, ali), create(client, ali)

    response = client.delete(f"{URL}/{deleted['id']}", headers=ali)

    assert (response.status_code, response.content) == (204, b"")
    assert client.get(f"{URL}/{deleted['id']}", headers=ali).status_code == 404
    assert client.get(URL, headers=ali).json() == [kept]


def test_silme_gecmisi_siler_analizi_korur(client: TestClient, app: FastAPI, ali: dict[str, str]) -> None:
    with app.state.session_factory() as session:
        user_id = session.scalar(select(User.id))
        application = Application(
            user_id=user_id, company="Örnek", position="Stajyer", applied_at=date(2026, 12, 1)
        )
        application.history.append(StatusHistory(to_status=ApplicationStatus.APPLIED))
        session.add(application)
        session.flush()
        analysis = JobAnalysis(
            user_id=user_id,
            application_id=application.id,
            job_text="ilan",
            required_skills=[],
            preferred_skills=[],
            llm_model="sahte",
        )
        session.add(analysis)
        session.commit()
        application_id = application.id

    assert client.delete(f"{URL}/{application_id}", headers=ali).status_code == 204

    with app.state.session_factory() as session:
        assert session.scalar(select(func.count()).select_from(StatusHistory)) == 0
        assert session.scalars(select(JobAnalysis)).one().application_id is None
