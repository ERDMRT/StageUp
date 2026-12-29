"""Uçtan uca API akışları: HTTP isteğinden PostgreSQL'e kadar tüm katmanlar gerçektir."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.backend.models import User
from src.backend.repositories import users as user_repository

PASSWORD = "test-sifresi-1"
APPLICATIONS = "/api/applications"
APPLICATION_BODY = {
    "company": "Örnek A.Ş.",
    "position": "Backend Stajyeri",
    "job_url": "https://ornek.com/ilan/1",
    "applied_at": "2026-12-01",
    "notes": "Kariyer fuarında tanıştık",
}


def sign_up(client: TestClient, email: str) -> dict[str, str]:
    """Kayıt olur, giriş yapar ve korumalı uçlar için başlığı döner."""
    body = {"email": email, "password": PASSWORD}
    assert client.post("/api/auth/register", json=body).status_code == 201
    response = client.post("/api/auth/login", json=body)
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def require_endpoints(app: FastAPI, *endpoints: tuple[str, str]) -> None:
    """Henüz birleşmemiş uçları bekleyen testi atlar; uçlar eklenince test kendiliğinden koşar."""
    paths = app.openapi()["paths"]
    # Yol parametresinin adı ({id}, {application_id}) sözleşmenin parçası değildir.
    existing = {(method, path.split("{")[0], path.split("}")[-1]) for path in paths for method in paths[path]}
    missing = [
        f"{method.upper()} {path}"
        for method, path in endpoints
        if (method, path.split("{")[0], path.split("}")[-1]) not in existing
    ]
    if missing:
        pytest.skip(f"Uçlar henüz yok: {', '.join(missing)}")


def test_saglik_kontrolu_gercek_veritabanina_ulasir(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok", "database": "ok"}


def test_kayit_giris_ve_korumali_uc_akisi(client: TestClient) -> None:
    headers = sign_up(client, "Ali@Ornek.com")

    me = client.get("/api/auth/me", headers=headers)

    assert me.status_code == 200
    assert me.json()["email"] == "ali@ornek.com"
    duplicate = client.post("/api/auth/register", json={"email": "ALI@ornek.com", "password": PASSWORD})
    assert duplicate.status_code == 409


def test_ayni_anda_gelen_ayni_e_postali_kayitlardan_yalnizca_biri_basarili_olur(
    client: TestClient, app: FastAPI, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Ön kontrolü hepsi geçse bile benzersizlik kısıtı diğerlerini durdurur; 500 değil 409 döner."""
    body = {"email": "ali@ornek.com", "password": PASSWORD}
    barrier = Barrier(4, timeout=20)
    original = user_repository.get_by_email

    def get_by_email_then_wait(session: Session, email: str) -> User | None:
        """Dört istek de "e-posta boşta" yanıtını almadan hiçbiri kayda geçemez; yarış şansa kalmaz."""
        user = original(session, email)
        assert user is None
        barrier.wait()
        return user

    monkeypatch.setattr(user_repository, "get_by_email", get_by_email_then_wait)

    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda _: client.post("/api/auth/register", json=body), range(4)))

    assert sorted(response.status_code for response in responses) == [201, 409, 409, 409]
    with app.state.session_factory() as session:
        assert session.scalar(select(func.count()).select_from(User)) == 1


def test_kayit_basvuru_ve_durum_degisikligi_akisi(client: TestClient) -> None:
    headers = sign_up(client, "ali@ornek.com")

    created = client.post(APPLICATIONS, json=APPLICATION_BODY, headers=headers)
    assert created.status_code == 201
    assert created.json()["status"] == "applied"
    url = f"{APPLICATIONS}/{created.json()['id']}"

    for status in ("interview", "rejected"):
        changed = client.patch(f"{url}/status", json={"status": status}, headers=headers)
        assert (changed.status_code, changed.json()["status"]) == (200, status)

    # Ret'ten Mülakat'a dönülemez; durum değişmez.
    invalid = client.patch(f"{url}/status", json={"status": "interview"}, headers=headers)
    assert invalid.status_code == 422
    assert client.get(url, headers=headers).json()["status"] == "rejected"


def test_durum_gecmisi_yalnizca_gecerli_gecisleri_sirayla_tutar(client: TestClient, app: FastAPI) -> None:
    require_endpoints(app, ("get", f"{APPLICATIONS}/{{id}}/history"))  # K3-04
    headers = sign_up(client, "ali@ornek.com")
    url = f"{APPLICATIONS}/{client.post(APPLICATIONS, json=APPLICATION_BODY, headers=headers).json()['id']}"
    for status, expected in (("interview", 200), ("rejected", 200), ("interview", 422)):
        assert client.patch(f"{url}/status", json={"status": status}, headers=headers).status_code == expected

    history = client.get(f"{url}/history", headers=headers)
    assert history.status_code == 200
    assert [(entry["from_status"], entry["to_status"]) for entry in history.json()] == [
        (None, "applied"),
        ("applied", "interview"),
        ("interview", "rejected"),
    ]


def test_baska_kullanicinin_basvurusuna_erisilemez(client: TestClient) -> None:
    ali, veli = sign_up(client, "ali@ornek.com"), sign_up(client, "veli@ornek.com")
    url = f"{APPLICATIONS}/{client.post(APPLICATIONS, json=APPLICATION_BODY, headers=ali).json()['id']}"

    assert client.get(url, headers=veli).status_code == 404
    assert client.get(url, headers=ali).status_code == 200
    assert client.get(APPLICATIONS, headers=veli).json() == []
