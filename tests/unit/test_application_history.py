"""Durum geçmişi (`/history`), mülakat tarihi alanı ve yaklaşan mülakatlar (`/upcoming`)."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Select, event
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import ORMExecuteState

from src.backend.models import Application, ApplicationStatus

URL = "/api/applications"
BODY = {"company": "Örnek A.Ş.", "position": "Backend Stajyeri", "applied_at": "2026-12-01"}
NOT_FOUND = {"detail": "Başvuru bulunamadı."}
MISSING_ID = 999_999


def sign_up(client: TestClient, email: str) -> dict[str, str]:
    body = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=body)
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ali(client: TestClient) -> dict[str, str]:
    return sign_up(client, "ali@ornek.com")


@pytest.fixture
def veli(client: TestClient) -> dict[str, str]:
    return sign_up(client, "veli@ornek.com")


def create(client: TestClient, headers: dict[str, str]) -> int:
    response = client.post(URL, json=BODY, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def change_status(client: TestClient, headers: dict[str, str], application_id: int, status: str) -> int:
    return client.patch(
        f"{URL}/{application_id}/status", json={"status": status}, headers=headers
    ).status_code


def steps(client: TestClient, headers: dict[str, str], application_id: int) -> list[tuple[str | None, str]]:
    response = client.get(f"{URL}/{application_id}/history", headers=headers)
    assert response.status_code == 200, response.text
    return [(entry["from_status"], entry["to_status"]) for entry in response.json()]


def set_interview(client: TestClient, headers: dict[str, str], application_id: int, value: object) -> dict:
    response = client.patch(f"{URL}/{application_id}", json={"interview_at": value}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def from_now(**delta: float) -> str:
    return (datetime.now(UTC) + timedelta(**delta)).isoformat()


def as_utc(value: str) -> datetime:
    """SQLite saat dilimini saklamaz, PostgreSQL saklar; ikisi de UTC olarak karşılaştırılır."""
    parsed = datetime.fromisoformat(value)
    return parsed.astimezone(UTC) if parsed.tzinfo else parsed.replace(tzinfo=UTC)


# --- Ortak: kimlik ve sahiplik ---


@pytest.mark.parametrize("path", [f"{URL}/upcoming", f"{URL}/1/history"])
def test_token_olmadan_401_doner(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 401


def test_gecmiste_baskasinin_basvurusu_ile_olmayan_basvuru_ayni_404u_doner(
    client: TestClient, ali: dict[str, str], veli: dict[str, str]
) -> None:
    application_id = create(client, ali)

    for requested_id in (application_id, MISSING_ID):
        response = client.get(f"{URL}/{requested_id}/history", headers=veli)
        assert (response.status_code, response.json()) == (404, NOT_FOUND)


# --- GET /api/applications/{id}/history ---


def test_yeni_basvurunun_gecmisi_ilk_kayitla_baslar(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)

    [entry] = client.get(f"{URL}/{application_id}/history", headers=ali).json()

    assert set(entry) == {"id", "from_status", "to_status", "changed_at"}
    assert (entry["from_status"], entry["to_status"]) == (None, "applied")
    assert abs(datetime.now(UTC) - as_utc(entry["changed_at"])) < timedelta(minutes=5)


def test_her_gecis_eskiden_yeniye_sirayla_kaydedilir(client: TestClient, ali: dict[str, str]) -> None:
    application_id, other_id = create(client, ali), create(client, ali)

    assert change_status(client, ali, application_id, "interview") == 200
    assert change_status(client, ali, application_id, "offer") == 200

    assert steps(client, ali, application_id) == [
        (None, "applied"),
        ("applied", "interview"),
        ("interview", "offer"),
    ]
    assert steps(client, ali, other_id) == [(None, "applied")]


def test_izinsiz_gecis_gecmise_yazilmaz(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)

    assert change_status(client, ali, application_id, "offer") == 422

    assert steps(client, ali, application_id) == [(None, "applied")]


def test_diger_alanlarin_guncellenmesi_gecmise_yazilmaz(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)

    set_interview(client, ali, application_id, from_now(days=1))

    assert steps(client, ali, application_id) == [(None, "applied")]


def test_durum_degisirken_basvuru_satiri_kilitlenir(
    client: TestClient, app: FastAPI, ali: dict[str, str]
) -> None:
    """Aynı anda gelen iki istek aynı durumdan iki geçiş yazamaz.

    SQLite satır kilidi bilmez; bu yüzden sorgunun PostgreSQL karşılığına bakılır.
    """
    application_id = create(client, ali)
    queries: list[str] = []

    def record(state: ORMExecuteState) -> None:
        if isinstance(state.statement, Select):
            queries.append(str(state.statement.compile(dialect=postgresql.dialect())))

    event.listen(app.state.session_factory, "do_orm_execute", record)

    assert change_status(client, ali, application_id, "interview") == 200
    assert [query for query in queries if "FROM applications" in query and "FOR UPDATE" in query]


# --- Mülakat tarihi alanı ---


def test_mulakat_tarihi_bos_baslar_eklenir_ve_silinir(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)
    assert client.get(f"{URL}/{application_id}", headers=ali).json()["interview_at"] is None

    updated = set_interview(client, ali, application_id, "2027-01-15T14:30:00+03:00")
    assert as_utc(updated["interview_at"]) == datetime(2027, 1, 15, 11, 30, tzinfo=UTC)
    stored = client.get(f"{URL}/{application_id}", headers=ali).json()["interview_at"]
    assert as_utc(stored) == datetime(2027, 1, 15, 11, 30, tzinfo=UTC)

    assert set_interview(client, ali, application_id, None)["interview_at"] is None


def test_formda_bos_birakilan_mulakat_tarihi_null_olur(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)
    set_interview(client, ali, application_id, from_now(days=1))

    assert set_interview(client, ali, application_id, "")["interview_at"] is None


@pytest.mark.parametrize(
    "value",
    [
        "yarın",
        "2027-02-30T10:00:00Z",
        "2027-01-15T14:30:00",  # saat dilimi yok: hangi an olduğu belirsiz
        "0001-01-01T00:00:00+03:00",  # UTC karşılığı gösterilemez
    ],
)
def test_gecersiz_mulakat_tarihi_422_doner_ve_kayit_degismez(
    client: TestClient, ali: dict[str, str], value: str
) -> None:
    application_id = create(client, ali)

    response = client.patch(f"{URL}/{application_id}", json={"interview_at": value}, headers=ali)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][:2] == ["body", "interview_at"]
    assert client.get(f"{URL}/{application_id}", headers=ali).json()["interview_at"] is None


# --- GET /api/applications/upcoming ---


def upcoming_ids(client: TestClient, headers: dict[str, str]) -> list[int]:
    response = client.get(f"{URL}/upcoming", headers=headers)
    assert response.status_code == 200, response.text
    return [application["id"] for application in response.json()]


def test_yaklasan_mulakatlar_tarihe_gore_siralidir(client: TestClient, ali: dict[str, str]) -> None:
    later, sooner = create(client, ali), create(client, ali)
    set_interview(client, ali, later, from_now(days=30))
    set_interview(client, ali, sooner, from_now(hours=1))

    assert upcoming_ids(client, ali) == [sooner, later]


def test_yaklasanlar_basvurunun_tamamini_doner(client: TestClient, ali: dict[str, str]) -> None:
    application_id = create(client, ali)
    set_interview(client, ali, application_id, from_now(days=1))

    assert client.get(f"{URL}/upcoming", headers=ali).json() == [
        client.get(f"{URL}/{application_id}", headers=ali).json()
    ]


def test_tarihi_olmayan_ve_gecmis_mulakatlar_listelenmez(client: TestClient, ali: dict[str, str]) -> None:
    create(client, ali)
    set_interview(client, ali, create(client, ali), from_now(hours=-1))

    assert upcoming_ids(client, ali) == []


def test_baskasinin_mulakati_listelenmez(
    client: TestClient, ali: dict[str, str], veli: dict[str, str]
) -> None:
    set_interview(client, ali, create(client, ali), from_now(days=1))

    assert upcoming_ids(client, veli) == []


@pytest.mark.parametrize(
    ("status", "listed"), [("applied", True), ("interview", True), ("offer", False), ("rejected", False)]
)
def test_sonuclanmis_basvurunun_mulakati_listelenmez(
    client: TestClient, app: FastAPI, ali: dict[str, str], status: str, listed: bool
) -> None:
    application_id = create(client, ali)
    set_interview(client, ali, application_id, from_now(days=1))
    with app.state.session_factory() as session:
        session.get(Application, application_id).status = ApplicationStatus(status)
        session.commit()

    assert upcoming_ids(client, ali) == ([application_id] if listed else [])
