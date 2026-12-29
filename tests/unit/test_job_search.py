import json
import logging
from collections.abc import Iterator

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.api.deps import JOB_SEARCH_RATE_LIMITED_MESSAGE
from src.backend.api.job_search import NOT_CONFIGURED_MESSAGE, UNAVAILABLE_MESSAGE
from src.backend.core.config import Settings
from tests.conftest import make_settings

PATH = "/api/jobs"
KEY = "sahte-jooble-anahtari"
JOB = {
    "id": -8261895618115861951,
    "title": "Yazılım <b>Stajyeri</b>",
    "company": "Örnek A.Ş.",
    "location": "İstanbul",
    "snippet": "&nbsp;...Python bilen\r\n <b>STAJYER</b> arıyoruz &amp; bekliyoruz...",
    "salary": "",
    "source": "ornek.com",
    "type": "Staj",
    "link": "https://tr.jooble.org/jdp/1",
    "updated": "2026-12-28T00:00:00.0000000",
}


class FakeJooble:
    def __init__(self) -> None:
        self.reply: httpx.Response | type[httpx.RequestError] = self.page(JOB)
        self.requests: list[httpx.Request] = []

    @staticmethod
    def page(*jobs: dict[str, object], total: int = 428) -> httpx.Response:
        return httpx.Response(200, json={"totalCount": total, "jobs": list(jobs)})

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if isinstance(self.reply, httpx.Response):
            return self.reply
        raise self.reply(f"{request.url} adresine ulaşılamadı", request=request)


@pytest.fixture
def settings() -> Settings:
    return make_settings(jooble_api_key=KEY, job_search_rate_limit=3)


@pytest.fixture
def jooble(app: FastAPI) -> Iterator[FakeJooble]:
    fake = FakeJooble()
    app.state.job_search_http_client.close()
    app.state.job_search_http_client = httpx.Client(transport=httpx.MockTransport(fake))
    yield fake
    app.state.job_search_http_client.close()


def login(client: TestClient, email: str = "ali@ornek.com") -> dict[str, str]:
    credentials = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_ilanlar_temizlenerek_doner(client: TestClient, jooble: FakeJooble) -> None:
    response = client.get(
        PATH, params={"keywords": " yazılım stajyeri ", "location": "İstanbul"}, headers=login(client)
    )

    assert response.status_code == 200
    assert response.json() == {
        "total": 428,
        "jobs": [
            {
                "id": "-8261895618115861951",
                "title": "Yazılım Stajyeri",
                "company": "Örnek A.Ş.",
                "location": "İstanbul",
                "snippet": "...Python bilen STAJYER arıyoruz & bekliyoruz...",
                "source": "ornek.com",
                "employment_type": "Staj",
                "link": "https://tr.jooble.org/jdp/1",
                "updated_at": "2026-12-28",
            }
        ],
    }


def test_jooble_a_yalnizca_arama_metni_gider(client: TestClient, jooble: FakeJooble) -> None:
    client.get(PATH, params={"keywords": "python"}, headers=login(client))

    (request,) = jooble.requests
    assert request.method == "POST"
    assert str(request.url) == f"https://tr.jooble.org/api/{KEY}"
    assert json.loads(request.content) == {"keywords": "python", "location": ""}
    assert "authorization" not in request.headers


def test_bos_alanlar_ve_bozuk_tarih_sonucu_bozmaz(client: TestClient, jooble: FakeJooble) -> None:
    jooble.reply = jooble.page(
        {"id": 1, "title": "x" * 300, "link": "https://a.com", "company": " ", "updated": "dün"}
    )

    (job,) = client.get(PATH, params={"keywords": "python"}, headers=login(client)).json()["jobs"]

    assert (job["company"], job["location"], job["source"], job["updated_at"]) == (None,) * 4
    assert len(job["title"]) == 200


@pytest.mark.parametrize("change", [{"link": "javascript:alert(1)"}, {"link": ""}, {"title": "<b> </b>"}])
def test_guvensiz_linkli_ya_da_basliksiz_ilan_atlanir(
    client: TestClient, jooble: FakeJooble, change: dict[str, str]
) -> None:
    jooble.reply = jooble.page(JOB | change, JOB)

    jobs = client.get(PATH, params={"keywords": "python"}, headers=login(client)).json()["jobs"]

    assert [job["link"] for job in jobs] == [JOB["link"]]


def test_sonuc_yoksa_bos_liste_doner(client: TestClient, jooble: FakeJooble) -> None:
    jooble.reply = jooble.page(total=0)

    response = client.get(PATH, params={"keywords": "zzqxw"}, headers=login(client))

    assert (response.status_code, response.json()) == (200, {"total": 0, "jobs": []})


@pytest.mark.parametrize(
    "reply",
    [
        httpx.Response(403),
        httpx.Response(429),
        httpx.Response(500),
        httpx.Response(302, headers={"Location": "https://ornek.com"}),
        httpx.Response(200, text="<html>json değil</html>"),
        httpx.Response(200, json={"jobs": None}),
        httpx.ConnectError,
        httpx.ReadTimeout,
    ],
)
def test_saglayici_hatasi_503_doner_ve_anahtari_sizdirmaz(
    client: TestClient,
    jooble: FakeJooble,
    reply: httpx.Response | type[httpx.RequestError],
    caplog: pytest.LogCaptureFixture,
) -> None:
    jooble.reply = reply
    headers = login(client)

    with caplog.at_level(logging.INFO):
        response = client.get(PATH, params={"keywords": "gizli-arama"}, headers=headers)

    assert (response.status_code, response.json()) == (503, {"detail": UNAVAILABLE_MESSAGE})
    assert "İlan araması başarısız" in caplog.text
    assert KEY not in caplog.text
    assert "gizli-arama" not in caplog.text


@pytest.mark.parametrize(
    "params", [{}, {"keywords": "  "}, {"keywords": "x" * 101}, {"keywords": "a", "location": "x" * 101}]
)
def test_gecersiz_arama_422_doner(client: TestClient, jooble: FakeJooble, params: dict[str, str]) -> None:
    assert client.get(PATH, params=params, headers=login(client)).status_code == 422
    assert jooble.requests == []


def test_istek_siniri_kullanici_basinadir(client: TestClient, jooble: FakeJooble) -> None:
    ali, veli = login(client), login(client, "veli@ornek.com")
    codes = [client.get(PATH, params={"keywords": "a"}, headers=ali).status_code for _ in range(3)]

    blocked = client.get(PATH, params={"keywords": "a"}, headers=ali)

    assert codes == [200, 200, 200]
    assert (blocked.status_code, blocked.json()) == (429, {"detail": JOB_SEARCH_RATE_LIMITED_MESSAGE})
    assert int(blocked.headers["Retry-After"]) >= 1
    assert client.get(PATH, params={"keywords": "a"}, headers=veli).status_code == 200
    assert len(jooble.requests) == 4


def test_anahtar_varken_arama_aciktir(client: TestClient) -> None:
    assert client.get(f"{PATH}/availability", headers=login(client)).json() == {"available": True}


class TestAnahtarYokken:
    @pytest.fixture(params=[None, ""])
    def settings(self, request: pytest.FixtureRequest) -> Settings:
        return make_settings(jooble_api_key=request.param)

    def test_arama_kapalidir_ve_istek_gonderilmez(self, client: TestClient, jooble: FakeJooble) -> None:
        headers = login(client)

        response = client.get(PATH, params={"keywords": "python"}, headers=headers)

        assert (response.status_code, response.json()) == (503, {"detail": NOT_CONFIGURED_MESSAGE})
        assert client.get(f"{PATH}/availability", headers=headers).json() == {"available": False}
        assert jooble.requests == []
