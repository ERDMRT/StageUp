import logging
import time
from collections.abc import Callable
from pathlib import Path

from pydantic import ValidationError

from src.backend.schemas.job_analysis import JobRequirements
from src.backend.services.llm_client import (
    LLMClient,
    LLMError,
    LLMInvalidResponseError,
    LLMUnavailableError,
)

logger = logging.getLogger(__name__)

PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "job_analysis.md"
MAX_ATTEMPTS = 3  # ilk istek + en fazla 2 yeniden deneme
# Tüm denemelerin ortak süre bütçesi. Yaklaşık sınırdır: httpx zaman aşımını isteğin toplamına değil,
# her okuma adımına uygular; yanıtı parça parça gönderen bir sunucu süreyi aşabilir.
TOTAL_TIMEOUT_SECONDS = 30.0
RETRY_DELAY_SECONDS = 1.0


class JobAnalysisService:
    def __init__(
        self,
        llm: LLMClient,
        *,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._llm = llm
        self._sleep = sleep
        self._clock = clock
        self._instructions = PROMPT_PATH.read_text(encoding="utf-8")

    def extract_requirements(self, job_text: str) -> JobRequirements:
        """Yalnızca ilan metnini LLM'e gönderir ve doğrulanmış sonucu döndürür.

        Bozuk yanıtlar ve geçici sağlayıcı hataları, süre bütçesi elverdikçe yeniden denenir.
        """
        deadline = self._clock() + TOTAL_TIMEOUT_SECONDS
        attempt = 1
        while True:
            try:
                return self._attempt(job_text, timeout=deadline - self._clock())
            except LLMError as exc:
                # Bozuk yanıt hemen, ulaşılamayan servis kısa bir beklemeyle yeniden denenir.
                delay = RETRY_DELAY_SECONDS * attempt if isinstance(exc, LLMUnavailableError) else 0.0
                will_retry = exc.retryable and attempt < MAX_ATTEMPTS and self._clock() + delay < deadline
                # İlan metni ve ham LLM yanıtı kişisel veri içerebilir; loglanmaz.
                logger.log(
                    logging.WARNING if will_retry else logging.ERROR,
                    "İlan analizi denemesi başarısız (%d/%d, yeniden denenecek: %s): %s: %s",
                    attempt,
                    MAX_ATTEMPTS,
                    "evet" if will_retry else "hayır",
                    type(exc).__name__,
                    exc,
                )
                if not will_retry:
                    raise
            if delay:
                self._sleep(delay)
            attempt += 1

    def _attempt(self, job_text: str, *, timeout: float) -> JobRequirements:
        raw = self._llm.generate_json(
            instructions=self._instructions,
            content=job_text,
            schema=JobRequirements.model_json_schema(),
            timeout=timeout,
        )
        try:
            return JobRequirements.model_validate_json(raw)
        except ValidationError as exc:
            raise LLMInvalidResponseError("LLM çıktısı ilan analizi şemasına uymuyor") from exc
