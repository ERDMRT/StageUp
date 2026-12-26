import pytest

from src.backend.schemas.job_analysis import JobRequirements
from src.backend.services.match_score import SKILL_ALIASES, _compact, calculate_match, skill_key


def match(user_skills, required=(), preferred=()):
    requirements = JobRequirements(
        position=None,
        experience=None,
        required_skills=list(required),
        preferred_skills=list(preferred),
    )
    return calculate_match(requirements, user_skills)


def test_tam_eslesme():
    result = match(["python", "SQL", "docker"], ["Python", "SQL"], ["Docker"])
    assert result.score == 100
    assert result.matched_skills == ["Python", "SQL", "Docker"]
    assert result.missing_required_skills == result.missing_preferred_skills == []


@pytest.mark.parametrize("user_skills", [[], ["", "  "], ["Excel"]])
def test_eslesen_yetenek_yok(user_skills):
    result = match(user_skills, ["Python"], ["Docker"])
    assert result.score == 0
    assert result.matched_skills == []
    assert result.missing_required_skills == ["Python"]
    assert result.missing_preferred_skills == ["Docker"]


def test_zorunlu_yetenek_daha_agirlikli():
    assert match(["Python"], ["Python"], ["Docker"]).score == 75
    assert match(["Docker"], ["Python"], ["Docker"]).score == 25


def test_ilanda_yetenek_yoksa_skor_hesaplanmaz():
    assert match(["Python"]).score is None


def test_yalnizca_tercih_edilen_yetenek_varsa():
    assert match(["Docker"], [], ["Docker", "AWS"]).score == 50


def test_eksik_varken_yuzde_100_gosterilmez():
    skills = [f"yetenek{i}" for i in range(100)]
    assert match(skills, skills, ["Docker"]).score == 99


def test_ilandaki_es_anlamli_tekrar_bir_kez_sayilir():
    result = match(["JavaScript"], ["JS", "JavaScript", "SQL"], ["java script"])
    assert result.score == 50
    assert result.matched_skills == ["JS"]


@pytest.mark.parametrize(
    ("left", "right"),
    [
        ("JS", "JavaScript"),
        ("React.js", "react"),
        ("Node.js", "node"),
        ("Postgres", " PostgreSQL "),
        ("C#", "CSharp"),
        ("scikit-learn", "Scikit Learn"),
        ("Makine Öğrenmesi", "machine learning"),
        ("MAKİNE ÖĞRENMESİ", "ML"),
        ("İletişim", "iletişim"),
        ("LINUX", "lınux"),
        ("Next.js", "Next"),
        ("Express.js", "Express"),
        (".NET", "dotnet"),
        ("REST API", "RESTful API"),
        ("CI/CD", "CI CD"),
        ("Python 3.11", "Python"),
        ("Java 17+", "java"),
    ],
)
def test_ayni_yetenek_farkli_yazim(left, right):
    assert skill_key(left) == skill_key(right)


@pytest.mark.parametrize(
    ("left", "right"),
    [
        ("Java", "JavaScript"),
        ("C", "C++"),
        ("C", "C#"),
        ("SQL", "NoSQL"),
        ("AWS S3", "AWS"),
        ("Microsoft 365", "Microsoft"),
        ("React Native", "React"),
    ],
)
def test_benzer_ama_farkli_yetenekler_eslesmez(left, right):
    assert skill_key(left) != skill_key(right)


def test_es_anlamli_tablosu_tutarli():
    for alias, target in SKILL_ALIASES.items():
        assert _compact(alias) == alias
        assert _compact(target) == target
        assert target not in SKILL_ALIASES
