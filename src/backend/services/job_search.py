import html
import logging
import re
from datetime import date

import httpx
from pydantic import BaseModel, ValidationError

from src.backend.schemas.job_search import JobListing, JobSearchResponse

logger = logging.getLogger(__name__)

JOOBLE_BASE_URL = "https://tr.jooble.org/api"  # anahtar ülkeye özeldir; bu adres Türkiye ilanlarını verir
TIMEOUT_SECONDS = 10.0
MAX_NAME_LENGTH = 200  # başvurudaki şirket ve pozisyon sınırı (schemas/applications.py)


class JobSearchUnavailableError(Exception):
    """İlan arama kapalı, sağlayıcıya ulaşılamadı ya da yanıtı kullanılamadı."""


class _JoobleJob(BaseModel):
    id: int | str
    title: str
    link: str
    company: str = ""
    location: str = ""
    snippet: str = ""
    source: str = ""
    type: str = ""
    updated: str = ""


class _JoobleResponse(BaseModel):
    totalCount: int
    jobs: list[_JoobleJob]


class JoobleClient:
    def __init__(self, *, api_key: str, http_client: httpx.Client) -> None:
        self._api_key = api_key
        self._http = http_client

    def search(self, *, keywords: str, location: str) -> JobSearchResponse:
        """İlk sonuç sayfasını döner. Kullanıcıya ait hiçbir bilgi gönderilmez, yalnızca arama metni gider."""
        try:
            response = self._http.post(
                f"{JOOBLE_BASE_URL}/{self._api_key}",
                json={"keywords": keywords, "location": location},
                timeout=TIMEOUT_SECONDS,
            )
        except httpx.RequestError as exc:
            raise _unavailable(type(exc).__name__) from None
        # `raise_for_status` kullanılmaz: Jooble anahtarı adreste ister, httpx de adresi hata metnine yazar.
        if response.status_code != httpx.codes.OK:
            raise _unavailable(f"HTTP {response.status_code}")
        try:
            result = _JoobleResponse.model_validate_json(response.content)
        except ValidationError:
            raise _unavailable("beklenmeyen yanıt biçimi") from None
        return JobSearchResponse(
            total=result.totalCount, jobs=[_to_listing(job) for job in result.jobs if _is_usable(job)]
        )


def _unavailable(reason: str) -> JobSearchUnavailableError:
    logger.error("İlan araması başarısız: %s", reason)
    return JobSearchUnavailableError(reason)


def _is_usable(job: _JoobleJob) -> bool:
    """Arayüzde tıklanan bir `javascript:` linki kod çalıştırırdı; başlıksız ilan da panoya eklenemez."""
    return job.link.startswith(("https://", "http://")) and bool(_clean(job.title))


def _to_listing(job: _JoobleJob) -> JobListing:
    return JobListing(
        id=str(job.id),
        title=_clean(job.title)[:MAX_NAME_LENGTH],
        company=_clean(job.company)[:MAX_NAME_LENGTH] or None,
        location=_clean(job.location) or None,
        snippet=_clean(job.snippet),
        source=_clean(job.source) or None,
        employment_type=_clean(job.type) or None,
        link=job.link,
        updated_at=_parse_date(job.updated),
    )


def _clean(text: str) -> str:
    """Eşleşen kelimeler `<b>` içinde gelir; etiketleri, HTML kodlarını ve fazla boşlukları temizler."""
    return " ".join(html.unescape(re.sub(r"<[^<>]*>", "", text)).split())


def _parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None
