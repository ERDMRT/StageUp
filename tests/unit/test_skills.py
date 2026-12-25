import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from src.backend.api.deps import UNAUTHENTICATED_MESSAGE
from src.backend.api.skills import SKILL_EXISTS_MESSAGE, SKILL_NOT_FOUND_MESSAGE
from src.backend.models import UserSkill
from src.backend.services.skills import normalize_skill_name


def sign_in(client: TestClient, email: str) -> dict[str, str]:
    credentials = {"email": email, "password": "test-sifresi-1"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def ali(client: TestClient) -> dict[str, str]:
    return sign_in(client, "ali@ornek.com")


@pytest.fixture
def veli(client: TestClient) -> dict[str, str]:
    return sign_in(client, "veli@ornek.com")


def add(client: TestClient, headers: dict[str, str], name: object, **extra: object):
    return client.post("/api/skills", json={"name": name, **extra}, headers=headers)


def names(client: TestClient, headers: dict[str, str]) -> list[str]:
    return [skill["name"] for skill in client.get("/api/skills", headers=headers).json()]


# --- ekleme ve listeleme ---


def test_yeni_kullanicinin_yetenek_listesi_bostur(client: TestClient, ali: dict[str, str]) -> None:
    response = client.get("/api/skills", headers=ali)

    assert response.status_code == 200
    assert response.json() == []


def test_yetenek_eklenir_ve_listelenir(client: TestClient, ali: dict[str, str]) -> None:
    response = add(client, ali, "Python", level="advanced")

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"id", "name", "level", "created_at"}
    assert (body["name"], body["level"]) == ("Python", "advanced")
    assert client.get("/api/skills", headers=ali).json() == [body]


def test_seviye_verilmeyebilir(client: TestClient, ali: dict[str, str]) -> None:
    assert add(client, ali, "SQL").json()["level"] is None


def test_liste_eklenme_sirasindadir(client: TestClient, ali: dict[str, str]) -> None:
    for name in ("SQL", "Docker", "Python"):
        add(client, ali, name)

    assert names(client, ali) == ["SQL", "Docker", "Python"]


def test_ad_yazildigi_gibi_gosterilir_karsilastirma_anahtari_ayri_saklanir(
    client: TestClient, app: FastAPI, ali: dict[str, str]
) -> None:
    assert add(client, ali, "  Machine \t Learning ").json()["name"] == "Machine Learning"

    with app.state.session_factory() as session:
        (skill,) = session.scalars(select(UserSkill))
        assert (skill.name, skill.normalized_name) == ("Machine Learning", "machine learning")


# --- tekrar ekleme: 409 ---


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("Python", "Python"),
        ("Python", "PYTHON"),
        ("Python", "  python  "),
        ("Machine Learning", "machine   learning"),
        ("İletişim", "iletişim"),
        ("LINUX", "linux"),
    ],
)
def test_ayni_yetenek_ikinci_kez_eklenince_409_doner(
    client: TestClient, ali: dict[str, str], first: str, second: str
) -> None:
    add(client, ali, first)

    response = add(client, ali, second)

    assert response.status_code == 409
    assert response.json() == {"detail": SKILL_EXISTS_MESSAGE}
    assert names(client, ali) == [first]


def test_farkli_kullanicilar_ayni_yetenegi_ekleyebilir(
    client: TestClient, ali: dict[str, str], veli: dict[str, str]
) -> None:
    assert add(client, ali, "Python").status_code == 201
    assert add(client, veli, "Python").status_code == 201


def test_benzer_yetenekler_ayri_sayilir(client: TestClient, ali: dict[str, str]) -> None:
    for name in ("C", "C++", "C#", "Java", "JavaScript"):
        assert add(client, ali, name).status_code == 201


# --- doğrulama: 422 ---


@pytest.mark.parametrize("name", ["", "   ", "\x00", "x" * 101, None, 5])
def test_gecersiz_ad_422_doner_ve_kaydedilmez(client: TestClient, ali: dict[str, str], name: object) -> None:
    response = add(client, ali, name)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "name"]
    assert names(client, ali) == []


def test_gecersiz_seviye_422_doner(client: TestClient, ali: dict[str, str]) -> None:
    response = add(client, ali, "Python", level="uzman")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "level"]


def test_ad_100_karakter_olabilir(client: TestClient, ali: dict[str, str]) -> None:
    assert add(client, ali, "x" * 100).status_code == 201


def test_karsilastirma_anahtari_sutun_sinirini_asmaz() -> None:
    assert len(normalize_skill_name("ß" * 100)) == 100


# --- silme ---


def test_yetenek_silinir_ve_yeniden_eklenebilir(client: TestClient, ali: dict[str, str]) -> None:
    skill_id = add(client, ali, "Python").json()["id"]
    add(client, ali, "SQL")

    response = client.delete(f"/api/skills/{skill_id}", headers=ali)

    assert response.status_code == 204
    assert response.content == b""
    assert names(client, ali) == ["SQL"]
    assert add(client, ali, "Python").status_code == 201


def test_olmayan_yetenek_silinince_404_doner(client: TestClient, ali: dict[str, str]) -> None:
    response = client.delete("/api/skills/999", headers=ali)

    assert response.status_code == 404
    assert response.json() == {"detail": SKILL_NOT_FOUND_MESSAGE}


@pytest.mark.parametrize("skill_id", ["abc", 0, -1, 2**31])
def test_gecersiz_id_ile_silme_422_doner(client: TestClient, ali: dict[str, str], skill_id: object) -> None:
    assert client.delete(f"/api/skills/{skill_id}", headers=ali).status_code == 422


# --- yetki ---


def test_baskasinin_yetenegi_gorulmez_ve_silinemez(
    client: TestClient, ali: dict[str, str], veli: dict[str, str]
) -> None:
    skill_id = add(client, ali, "Python").json()["id"]

    response = client.delete(f"/api/skills/{skill_id}", headers=veli)

    assert response.status_code == 404
    assert response.json() == {"detail": SKILL_NOT_FOUND_MESSAGE}
    assert names(client, veli) == []
    assert names(client, ali) == ["Python"]


@pytest.mark.parametrize(("method", "path"), [("GET", ""), ("POST", ""), ("DELETE", "/1")])
def test_token_olmadan_401_doner(client: TestClient, method: str, path: str) -> None:
    response = client.request(method, f"/api/skills{path}")

    assert response.status_code == 401
    assert response.json() == {"detail": UNAUTHENTICATED_MESSAGE}
