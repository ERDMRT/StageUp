from pathlib import Path

from pydantic import ValidationError

from src.backend.schemas.job_analysis import JobRequirements
from src.backend.services.llm_client import LLMClient, LLMInvalidResponseError

PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "job_analysis.md"


class JobAnalysisService:
    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm
        self._instructions = PROMPT_PATH.read_text(encoding="utf-8")

    def extract_requirements(self, job_text: str) -> JobRequirements:
        """Yalnızca ilan metnini LLM'e gönderir ve doğrulanmış sonucu döndürür."""
        raw = self._llm.generate_json(
            instructions=self._instructions,
            content=job_text,
            schema=JobRequirements.model_json_schema(),
        )
        try:
            return JobRequirements.model_validate_json(raw)
        except ValidationError as exc:
            raise LLMInvalidResponseError("LLM çıktısı ilan analizi şemasına uymuyor") from exc
