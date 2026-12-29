"""Uçtan uca (Playwright) duman testleri için sahte LLM istemcili uygulama sunucusu."""

import json
import os
import sys
from pathlib import Path
from typing import Any

import uvicorn

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.backend.api.analyses import get_job_analyzer  # noqa: E402
from src.backend.api.frontend import mount_frontend  # noqa: E402
from src.backend.app import create_app  # noqa: E402
from src.backend.core.config import Settings  # noqa: E402
from src.backend.models import Base  # noqa: E402
from src.backend.services.job_analysis import JobAnalysisService  # noqa: E402

E2E_DEFAULT_DATABASE_URL = "sqlite+pysqlite:///./e2e_test.db"
E2E_DEFAULT_JWT_SECRET = "yalnizca-testlerde-kullanilan-sahte-jwt-anahtari"

STUB_ANALYSIS_PAYLOAD = {
    "position": "Backend Geliştirici Stajyeri",
    "experience": "En az 3 ay proje deneyimi",
    "required_skills": ["Python", "SQL"],
    "preferred_skills": ["Docker"],
}


class StubLLMClient:
    """Gerçek LLM API'si çağırmadan deterministik JSON yanıtı döndürür."""

    def generate_json(
        self,
        *,
        instructions: str,
        content: str,
        schema: dict[str, Any],
        timeout: float,
    ) -> str:
        return json.dumps(STUB_ANALYSIS_PAYLOAD, ensure_ascii=False)


def build_e2e_app():
    database_url = os.environ.get("DATABASE_URL", E2E_DEFAULT_DATABASE_URL)
    jwt_secret = os.environ.get("JWT_SECRET", E2E_DEFAULT_JWT_SECRET)
    settings = Settings(
        _env_file=None,
        database_url=database_url,
        jwt_secret=jwt_secret,
        llm_model="e2e-stub-model",
    )
    app = create_app(settings)
    if settings.sqlalchemy_database_url.startswith("sqlite"):
        Base.metadata.create_all(app.state.engine)
    app.dependency_overrides[get_job_analyzer] = lambda: JobAnalysisService(StubLLMClient())
    mount_frontend(app)
    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(build_e2e_app(), host="127.0.0.1", port=port, log_level="warning")
