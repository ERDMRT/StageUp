from datetime import UTC, date, datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    HttpUrl,
    StringConstraints,
    TypeAdapter,
    ValidationError,
)
from pydantic_core import PydanticCustomError

from src.backend.models import ApplicationStatus
from src.backend.schemas.auth import NO_NUL

_http_url = TypeAdapter(HttpUrl)


def _blank_to_none(value: object) -> object:
    """Formda boş bırakılan opsiyonel alan boş metin olarak gelir; veritabanına NULL yazılır."""
    return None if isinstance(value, str) and not value.strip() else value


def _check_http_url(value: str) -> str:
    """Yalnızca http(s) kabul edilir: arayüzde tıklanan bir `javascript:` linki kod çalıştırırdı.

    Link kullanıcının yazdığı haliyle saklanır; `HttpUrl` adresi değiştirebilir (ör. sona `/` ekler).
    """
    try:
        _http_url.validate_python(value)
    except ValidationError:
        raise PydanticCustomError("job_url", "Geçerli bir http ya da https adresi girin.") from None
    return value


def _to_utc(value: datetime) -> datetime:
    try:
        return value.astimezone(UTC)
    except OverflowError:
        raise PydanticCustomError("interview_at", "Geçerli bir tarih girin.") from None


# Uzunluk sınırları veritabanı sütunlarıyla aynıdır (models/application.py).
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200, pattern=NO_NUL)]
JobUrl = Annotated[
    Annotated[
        str,
        StringConstraints(strip_whitespace=True, max_length=2048, pattern=r"^[^\s\x00]*$"),
        AfterValidator(_check_http_url),
    ]
    | None,
    BeforeValidator(_blank_to_none),
]
Notes = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=10_000, pattern=NO_NUL)] | None,
    BeforeValidator(_blank_to_none),
]
# Saat dilimi zorunludur (ör. `Z` ya da `+03:00`); dilimsiz bir saatin hangi an olduğu bilinemez.
InterviewAt = Annotated[
    Annotated[AwareDatetime, AfterValidator(_to_utc)] | None, BeforeValidator(_blank_to_none)
]


class ApplicationCreateRequest(BaseModel):
    company: Name
    position: Name
    job_url: JobUrl = None
    applied_at: date
    notes: Notes = None


class ApplicationUpdateRequest(BaseModel):
    """Kısmi güncelleme: yalnızca gönderilen alanlar değişir. Durum burada yoktur (AGENTS.md kural 4)."""

    # Varsayılan None "gönderilmedi" demektir; zorunlu alanlara açıkça null gönderilirse 422 döner.
    company: Name = None
    position: Name = None
    job_url: JobUrl = None
    applied_at: date = None
    notes: Notes = None
    interview_at: InterviewAt = None


class ApplicationStatusRequest(BaseModel):
    status: ApplicationStatus


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    position: str
    job_url: str | None
    applied_at: date
    notes: str | None
    status: ApplicationStatus
    interview_at: datetime | None
    created_at: datetime
    updated_at: datetime


class StatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_status: ApplicationStatus | None  # başvuru oluşturulurken yazılan ilk kayıtta boş
    to_status: ApplicationStatus
    changed_at: datetime
