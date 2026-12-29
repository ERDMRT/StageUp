from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
    field_validator,
    model_validator,
)

from src.backend.core.text import fold_text, remove_null_characters

CleanStr = Annotated[str, BeforeValidator(remove_null_characters)]
# Temizleme sonda durur: sınırların önüne yazılırsa uzunluk, boşluklar atılmadan denetlenir.
NonEmptyStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1), BeforeValidator(remove_null_characters)
]


class JobRequirements(BaseModel):
    """LLM'in ilandan çıkardığı gereksinimler. Tüm alanlar yanıtta bulunmak zorundadır."""

    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)

    position: CleanStr | None
    experience: CleanStr | None
    required_skills: list[NonEmptyStr]
    preferred_skills: list[NonEmptyStr]

    @field_validator("position", "experience")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        return (value or "").strip() or None

    @model_validator(mode="after")
    def remove_duplicate_skills(self) -> "JobRequirements":
        """Tekrarları atar; iki listede de geçen yeteneği zorunlu sayar."""
        seen: set[str] = set()
        for skills in (self.required_skills, self.preferred_skills):
            unique = []
            for skill in skills:
                if (key := fold_text(skill)) not in seen:
                    seen.add(key)
                    unique.append(skill)
            skills[:] = unique
        return self
