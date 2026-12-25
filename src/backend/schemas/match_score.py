from pydantic import BaseModel, Field


class MatchResult(BaseModel):
    """İlan ile kullanıcı yeteneklerinin uyumu. Yetenek adları ilandaki yazımıyla döner."""

    score: int | None = Field(ge=0, le=100, description="İlanda yetenek belirtilmemişse null")
    matched_skills: list[str]
    missing_required_skills: list[str]
    missing_preferred_skills: list[str]
