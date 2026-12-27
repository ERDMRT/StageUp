from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.backend.models import SkillLevel


class SkillCreateRequest(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=100)]
    level: SkillLevel | None = None

    @field_validator("name", mode="before")
    @classmethod
    def tidy_spaces(cls, value: object) -> object:
        """Fazla boşlukları ve PostgreSQL'in kabul etmediği NUL karakterini atar."""
        return " ".join(value.replace("\x00", "").split()) if isinstance(value, str) else value


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str = Field(description="Kullanıcının yazdığı ad")
    level: SkillLevel | None
    created_at: datetime
