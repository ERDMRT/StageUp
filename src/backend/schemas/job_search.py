from datetime import date

from pydantic import BaseModel, Field


class JobListing(BaseModel):
    # Jooble kimlikleri JavaScript'in tam sayı sınırını aşar; sayı olarak gönderilse tarayıcıda değişirdi.
    id: str
    title: str
    company: str | None
    location: str | None
    snippet: str = Field(description="İlanın kısa özeti; tam metin değildir")
    source: str | None = Field(description="İlanın yayınlandığı site")
    employment_type: str | None
    link: str
    updated_at: date | None


class JobSearchResponse(BaseModel):
    total: int = Field(description="Sağlayıcıdaki toplam sonuç sayısı; `jobs` yalnızca ilk sayfadır")
    jobs: list[JobListing]


class JobSearchAvailabilityResponse(BaseModel):
    available: bool
