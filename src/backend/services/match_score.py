import re
import unicodedata
from collections.abc import Iterable

from src.backend.schemas.job_analysis import JobRequirements
from src.backend.schemas.match_score import MatchResult

REQUIRED_WEIGHT = 3
PREFERRED_WEIGHT = 1

# Anahtar ve değerler _compact() çıktısı biçimindedir: küçük harf; boşluk, nokta, tire ve eğik çizgi yok.
SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "python3": "python",
    "golang": "go",
    "csharp": "c#",
    "cpp": "c++",
    "html5": "html",
    "css3": "css",
    "reactjs": "react",
    "vuejs": "vue",
    "angularjs": "angular",
    "node": "nodejs",
    "next": "nextjs",
    "express": "expressjs",
    "dotnet": "net",
    "rest": "restapi",
    "restful": "restapi",
    "restfulapi": "restapi",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "k8s": "kubernetes",
    "amazonwebservices": "aws",
    "googlecloud": "gcp",
    "googlecloudplatform": "gcp",
    "sklearn": "scikitlearn",
    "ml": "machinelearning",
    "makineöğrenmesi": "machinelearning",
    "makineöğrenimi": "machinelearning",
}


# Yalnızca boşlukla ayrılmış sürümler atılır (Python 3.11, Java 17); S3 veya Microsoft 365 değişmez.
VERSION_SUFFIX = re.compile(r"\s+v?\d{1,2}(\.\d+)*\+?$", re.IGNORECASE)


def _compact(name: str) -> str:
    # Türkçe İ/ı ile İngilizce I/i aynı sayılır (İletişim = iletişim, LINUX = linux).
    folded = unicodedata.normalize("NFKC", name).replace("İ", "i").casefold().replace("ı", "i")
    return re.sub(r"[\s._/-]+", "", folded)


def skill_key(name: str) -> str:
    """Aynı yeteneğin farklı yazımlarını tek anahtara indirger (JS = JavaScript)."""
    compact = _compact(VERSION_SUFFIX.sub("", name.strip()))
    return SKILL_ALIASES.get(compact, compact)


def _unique_by_key(skills: Iterable[str]) -> dict[str, str]:
    unique: dict[str, str] = {}
    for skill in skills:
        if key := skill_key(skill):
            unique.setdefault(key, skill)
    return unique


def calculate_match(requirements: JobRequirements, user_skills: Iterable[str]) -> MatchResult:
    """Ağırlıklı uyum yüzdesini hesaplar; eksik varken 100 göstermemek için aşağı yuvarlar."""
    owned = {skill_key(skill) for skill in user_skills}
    required = _unique_by_key(requirements.required_skills)
    preferred = _unique_by_key(requirements.preferred_skills)
    preferred = {key: name for key, name in preferred.items() if key not in required}

    total = REQUIRED_WEIGHT * len(required) + PREFERRED_WEIGHT * len(preferred)
    earned = REQUIRED_WEIGHT * len(required.keys() & owned) + PREFERRED_WEIGHT * len(preferred.keys() & owned)

    return MatchResult(
        score=100 * earned // total if total else None,
        matched_skills=[name for key, name in (required | preferred).items() if key in owned],
        missing_required_skills=[name for key, name in required.items() if key not in owned],
        missing_preferred_skills=[name for key, name in preferred.items() if key not in owned],
    )
