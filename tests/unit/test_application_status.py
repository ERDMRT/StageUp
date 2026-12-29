from itertools import product

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.models import Application, ApplicationStatus

URL = "/api/applications"
BODY = {"company": "Örnek A.Ş.", "position": "Backend Stajyeri", "applied_at": "2026-12-01"}
MISSING_ID = 999_999

# Beklenen kurallar bilerek koddan alınmaz, burada ayrıca yazılır; tablo yanlışlıkla değişirse test kırılır.
ALLOWED = [
    ("applied", "interview"),
    ("applied", "rejected"),
    ("interview", "offer"),
    ("interview", "rejected"),
]
STATUSES = ["applied", "interview", "offer", "rejected"]
FORBIDDEN = [pair for pair in product(STATUSES, repeat=2) if pair not in ALLOWED]


def sign_up(client: TestClient, email: str) -> dict[str, str]:
    body = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=body)
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ali(client: TestClient) -> dict[str, str]:
    return sign_up(client, "ali@ornek.com")


def create_in_status(client: TestClient, app: FastAPI, headers: dict[str, str], status: str) -> dict:
    """Başlangıç durumu doğrudan veritabanına yazılır; test edilen geçişlere bağımlı kalınmaz."""
    application_id = client.post(URL, json=BODY, headers=headers).json()["id"]
    with app.state.session_factory() as session:
        session.get(Application, application_id).status = ApplicationStatus(status)
        session.commit()
    return client.get(f"{URL}/{application_id}", headers=headers).json()


@pytest.mark.parametrize(("current", "target"), ALLOWED)
def test_izinli_gecis_200_doner_ve_yalnizca_durumu_degistirir(
    client: TestClient, app: FastAPI, ali: dict[str, str], current: str, target: str
) -> None:
    application = create_in_status(client, app, ali, current)

    response = client.patch(f"{URL}/{application['id']}/status", json={"status": target}, headers=ali)

    assert response.status_code == 200
    updated = response.json()
    assert updated | {"updated_at": None} == application | {"status": target, "updated_at": None}
    assert client.get(f"{URL}/{application['id']}", headers=ali).json() == updated


@pytest.mark.parametrize(("current", "target"), FORBIDDEN)
def test_izinsiz_gecis_422_doner_ve_kayit_degismez(
    client: TestClient, app: FastAPI, ali: dict[str, str], current: str, target: str
) -> None:
    application = create_in_status(client, app, ali, current)

    response = client.patch(f"{URL}/{application['id']}/status", json={"status": target}, headers=ali)

    assert response.status_code == 422
    assert client.get(f"{URL}/{application['id']}", headers=ali).json() == application


@pytest.mark.parametrize(
    ("current", "target", "message"),
    [
        ("rejected", "interview", "Ret → Mülakat geçişi yapılamaz. Ret son durumdur, değiştirilemez."),
        ("offer", "rejected", "Teklif → Ret geçişi yapılamaz. Teklif son durumdur, değiştirilemez."),
        (
            "applied",
            "offer",
            "Başvuruldu → Teklif geçişi yapılamaz. Başvuruldu durumundan geçilebilecekler: Mülakat, Ret.",
        ),
    ],
)
def test_izinsiz_gecisin_mesaji_nedeni_aciklar(
    client: TestClient, app: FastAPI, ali: dict[str, str], current: str, target: str, message: str
) -> None:
    application = create_in_status(client, app, ali, current)

    response = client.patch(f"{URL}/{application['id']}/status", json={"status": target}, headers=ali)

    assert response.json() == {"detail": message}


@pytest.mark.parametrize("body", [{}, {"status": None}, {"status": ""}, {"status": "Mülakat"}])
def test_gecersiz_govde_422_doner(client: TestClient, app: FastAPI, ali: dict[str, str], body: dict) -> None:
    application = create_in_status(client, app, ali, "applied")

    response = client.patch(f"{URL}/{application['id']}/status", json=body, headers=ali)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "status"]


def test_token_olmadan_401_doner(client: TestClient) -> None:
    assert client.patch(f"{URL}/1/status", json={"status": "interview"}).status_code == 401


def test_baskasinin_basvurusu_ile_olmayan_basvuru_ayni_404u_doner(
    client: TestClient, app: FastAPI, ali: dict[str, str]
) -> None:
    application = create_in_status(client, app, ali, "applied")
    veli = sign_up(client, "veli@ornek.com")

    for application_id in (application["id"], MISSING_ID):
        response = client.patch(
            f"{URL}/{application_id}/status", json={"status": "interview"}, headers=veli
        )
        assert (response.status_code, response.json()) == (404, {"detail": "Başvuru bulunamadı."})

    assert client.get(f"{URL}/{application['id']}", headers=ali).json() == application
