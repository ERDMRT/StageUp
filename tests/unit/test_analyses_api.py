import json
import logging
from collections.abc import Callable
from datetime import date

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from src.backend.api.analyses import get_job_analyzer
from src.backend.core.config import Settings
from src.backend.models import Application, JobAnalysis, User, UserSkill
from src.backend.services.job_analysis import JobAnalysisService
from src.backend.services.llm_client import LLMUnavailableError
from tests.conftest import make_settings

PATH = "/api/analyses"
JOB_TEXT = "GIZLI-ILAN Backend stajyeri arıyoruz."
REQUIREMENTS = {
    "position": "Backend Stajyeri",
    "experience": None,
    "required_skills": ["Python", "SQL"],
    "preferred_skills": ["Docker"],
}


class FakeLLM:
    def __init__(self) -> None:
        self.result: str | Exception = json.dumps(REQUIREMENTS)
        self.contents: list[str] = []
        self.during_call: Callable[[], None] = lambda: None

    def generate_json(self, *, content: str, **_: object) -> str:
        self.contents.append(content)
        self.during_call()
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.fixture
def settings() -> Settings:
    return make_settings(llm_model="test-model")


@pytest.fixture
def llm(app: FastAPI) -> FakeLLM:
    fake = FakeLLM()
    app.dependency_overrides[get_job_analyzer] = lambda: JobAnalysisService(fake)
    return fake


def login(client: TestClient, email: str = "ali@ornek.com") -> dict[str, str]:
    credentials = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def user_id(app: FastAPI, email: str = "ali@ornek.com") -> int:
    with app.state.session_factory() as session:
        return session.scalar(select(User.id).where(User.email == email))


def add_application(app: FastAPI, owner_id: int) -> int:
    with app.state.session_factory() as session:
        application = Application(
            user_id=owner_id, company="Örnek", position="Stajyer", applied_at=date(2026, 12, 1)
        )
        session.add(application)
        session.commit()
        return application.id


def saved(app: FastAPI) -> list[JobAnalysis]:
    with app.state.session_factory() as session:
        return list(session.scalars(select(JobAnalysis)))


def test_analiz_skoru_hesaplar_ve_kaydeder(app: FastAPI, client: TestClient, llm: FakeLLM) -> None:
    headers, veli = login(client), login(client, "veli@ornek.com")
    assert veli
    with app.state.session_factory() as session:
        for email, skill in [("ali@ornek.com", "python 3.11"), ("veli@ornek.com", "SQL")]:
            session.add(UserSkill(user_id=user_id(app, email), name=skill, normalized_name=skill.lower()))
        session.commit()

    response = client.post(PATH, json={"job_text": f"  {JOB_TEXT}\x00 "}, headers=headers)

    assert response.status_code == 201
    body = response.json()
    assert {key: body[key] for key in REQUIREMENTS} == REQUIREMENTS
    assert body["match_score"] == 42  # 3 / (3 + 3 + 1); başka kullanıcının SQL'i sayılmaz
    assert body["matched_skills"] == ["Python"]
    assert body["missing_skills"] == ["SQL", "Docker"]
    assert body["application_id"] is None
    assert llm.contents == [JOB_TEXT]  # LLM'e yetenek profili gitmez

    (row,) = saved(app)
    assert (row.id, row.user_id, row.job_text) == (body["id"], user_id(app), JOB_TEXT)
    assert (row.match_score, row.missing_skills, row.llm_model) == (42, ["SQL", "Docker"], "test-model")


def test_ilanda_yetenek_yoksa_skor_bos_doner(app: FastAPI, client: TestClient, llm: FakeLLM) -> None:
    llm.result = json.dumps({**REQUIREMENTS, "required_skills": [], "preferred_skills": []})
    response = client.post(PATH, json={"job_text": JOB_TEXT}, headers=login(client))

    assert response.status_code == 201
    assert response.json()["match_score"] is None
    assert saved(app)[0].match_score is None


def test_basvuruya_baglanir_ve_ikinci_analiz_409_doner(
    app: FastAPI, client: TestClient, llm: FakeLLM
) -> None:
    headers = login(client)
    body = {"job_text": JOB_TEXT, "application_id": add_application(app, user_id(app))}

    first = client.post(PATH, json=body, headers=headers)
    second = client.post(PATH, json=body, headers=headers)

    assert (first.status_code, second.status_code) == (201, 409)
    assert first.json()["application_id"] == body["application_id"]
    assert len(llm.contents) == 1  # kaydedilemeyecek istek LLM'e gitmez


def test_baskasinin_ya_da_olmayan_basvuru_404_doner(app: FastAPI, client: TestClient, llm: FakeLLM) -> None:
    headers = login(client)
    login(client, "veli@ornek.com")
    others = add_application(app, user_id(app, "veli@ornek.com"))

    responses = [
        client.post(PATH, json={"job_text": JOB_TEXT, "application_id": id_}, headers=headers)
        for id_ in (others, 9999)
    ]

    assert [r.status_code for r in responses] == [404, 404]
    assert responses[0].json() == responses[1].json()
    assert llm.contents == []


@pytest.mark.parametrize(("change", "status"), [("sil", 404), ("analiz-et", 409)])
def test_llm_beklenirken_basvuru_degisirse(
    app: FastAPI, client: TestClient, llm: FakeLLM, change: str, status: int
) -> None:
    headers = login(client)
    owner_id = user_id(app)
    application_id = add_application(app, owner_id)

    def change_application() -> None:
        with app.state.session_factory() as session:
            if change == "sil":
                session.delete(session.get(Application, application_id))
            else:
                session.add(
                    JobAnalysis(
                        user_id=owner_id,
                        application_id=application_id,
                        job_text="x",
                        required_skills=[],
                        preferred_skills=[],
                        llm_model="m",
                    )
                )
            session.commit()

    llm.during_call = change_application
    response = client.post(
        PATH, json={"job_text": JOB_TEXT, "application_id": application_id}, headers=headers
    )

    assert response.status_code == status


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"job_text": "   "},
        {"job_text": "\x00"},
        {"job_text": "x" * 20_001},
        {"job_text": "ilan", "application_id": 0},
        {"job_text": "ilan", "application_id": 2**31},
    ],
)
def test_gecersiz_govde_422_doner(client: TestClient, llm: FakeLLM, body: dict[str, object]) -> None:
    assert client.post(PATH, json=body, headers=login(client)).status_code == 422
    assert llm.contents == []


def test_giris_yapmadan_401_doner(client: TestClient, llm: FakeLLM) -> None:
    assert client.post(PATH, json={"job_text": JOB_TEXT}).status_code == 401
    assert llm.contents == []


@pytest.mark.parametrize(
    ("result", "status"), [("json değil", 502), (LLMUnavailableError("GIZLI-AYRINTI"), 503)]
)
def test_llm_hatasinda_hicbir_sey_kaydedilmez(
    app: FastAPI,
    client: TestClient,
    llm: FakeLLM,
    caplog: pytest.LogCaptureFixture,
    result: str | Exception,
    status: int,
) -> None:
    llm.result = result
    with caplog.at_level(logging.INFO):
        response = client.post(PATH, json={"job_text": JOB_TEXT}, headers=login(client))

    assert response.status_code == status
    assert "GIZLI" not in response.text
    assert "GIZLI-ILAN" not in caplog.text
    assert saved(app) == []


def test_llm_ayarlanmamissa_503_doner(client: TestClient) -> None:
    assert client.post(PATH, json={"job_text": JOB_TEXT}, headers=login(client)).status_code == 503


def test_ayarlardan_gemini_istemcisi_kurulur(app: FastAPI) -> None:
    class FakeRequest:
        def __init__(self) -> None:
            self.app = app

    settings = make_settings(gemini_api_key="sahte-anahtar", llm_model="test-model")
    assert isinstance(get_job_analyzer(FakeRequest(), settings), JobAnalysisService)
