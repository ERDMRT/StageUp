"""İlan analizi akışı baştan sona: API → servis → gerçek Gemini istemcisi → sahte Gemini sunucusu."""

import json

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from src.backend.core.config import Settings
from src.backend.models import JobAnalysis
from src.backend.services import job_analysis
from src.backend.services.llm_client import GeminiClient
from tests.conftest import FakeGemini, make_settings

VALID = {
    "position": "Backend Stajyeri",
    "experience": "En az 3 ay proje deneyimi",
    "required_skills": ["Python"],
    "preferred_skills": ["Docker"],
}


@pytest.fixture
def settings() -> Settings:
    return make_settings(gemini_api_key="sahte-anahtar", llm_model="test-model")


@pytest.fixture(autouse=True)
def no_retry_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(job_analysis, "RETRY_DELAY_SECONDS", 0.0)


def analyze(client: TestClient) -> httpx.Response:
    credentials = {"email": "ali@ornek.com", "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return client.post(
        "/api/analyses", json={"job_text": "ilan metni"}, headers={"Authorization": f"Bearer {token}"}
    )


def saved_count(app: FastAPI) -> int:
    with app.state.session_factory() as session:
        return session.scalar(select(func.count()).select_from(JobAnalysis))


def test_gecerli_yanit_kaydedilir(app: FastAPI, client: TestClient, fake_gemini: FakeGemini) -> None:
    fake_gemini.reply_with(VALID)
    response = analyze(client)

    assert response.status_code == 201
    assert {key: response.json()[key] for key in VALID} == VALID
    assert saved_count(app) == 1

    (request,) = fake_gemini.requests
    assert request.url.path.endswith("/models/test-model:generateContent")
    assert request.headers["x-goog-api-key"] == "sahte-anahtar"
    assert json.loads(request.content)["contents"][0]["parts"] == [{"text": "ilan metni"}]


@pytest.mark.parametrize("first", ["bozuk {", 503, httpx.ConnectError])
def test_gecici_hata_kullaniciya_yansimaz(
    app: FastAPI, client: TestClient, fake_gemini: FakeGemini, first: str | int | type[httpx.RequestError]
) -> None:
    fake_gemini.reply_with(first, VALID)

    assert analyze(client).status_code == 201
    assert len(fake_gemini.requests) == 2
    assert saved_count(app) == 1


@pytest.mark.parametrize(
    ("reply", "status", "attempts"),
    [
        ("bozuk {", 502, 3),
        ({**VALID, "required_skills": "Python"}, 502, 3),
        (503, 503, 3),
        (httpx.ReadTimeout, 503, 1),
        (httpx.ConnectTimeout, 503, 1),
        (429, 503, 1),
    ],
)
def test_kalici_hata_anlasilir_yanit_doner_ve_kaydedilmez(
    app: FastAPI,
    client: TestClient,
    fake_gemini: FakeGemini,
    reply: str | int | type[httpx.RequestError] | dict[str, object],
    status: int,
    attempts: int,
) -> None:
    fake_gemini.reply_with(reply)
    response = analyze(client)

    assert response.status_code == status
    assert "tekrar deneyin" in response.json()["detail"]
    assert len(fake_gemini.requests) == attempts
    assert saved_count(app) == 0


def test_testler_gercek_apiye_ulasamaz() -> None:
    client = GeminiClient(api_key="sahte-anahtar", model="test-model")
    with pytest.raises(AssertionError, match="generativelanguage.googleapis.com"):
        client.generate_json(instructions="", content="", schema={}, timeout=1)
