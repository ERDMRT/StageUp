from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

MAX_JOB_TEXT_LENGTH = 20_000
MAX_DB_INTEGER = 2**31 - 1


class AnalysisRequest(BaseModel):
    # İlan metni doğrulama hatalarına (ve loglara) yazılmaz.
    model_config = ConfigDict(hide_input_in_errors=True)

    job_text: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_JOB_TEXT_LENGTH)
    ]
    application_id: Annotated[int | None, Field(gt=0, le=MAX_DB_INTEGER)] = None

    @field_validator("job_text", mode="before")
    @classmethod
    def remove_null_characters(cls, value: object) -> object:
        """PostgreSQL metin sütunları NUL karakterini kabul etmez; kopyalanan metinde bulunabilir."""
        return value.replace("\x00", "") if isinstance(value, str) else value


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int | None
    position: str | None
    experience: str | None
    required_skills: list[str]
    preferred_skills: list[str]
    match_score: int | None = Field(description="İlanda yetenek belirtilmemişse null")
    matched_skills: list[str]
    missing_skills: list[str] = Field(description="Önce zorunlu, sonra tercih edilen eksikler")
    created_at: datetime
