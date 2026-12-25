from sqlalchemy import CheckConstraint, ForeignKey, Index, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.backend.models.base import Base, CreatedAtMixin


class JobAnalysis(CreatedAtMixin, Base):
    """Doğrulanmış LLM çıktısı ve analiz anındaki uyum sonucu.

    Analiz başvurudan bağımsız oluşup sonradan bağlanabildiği için sahiplik `user_id` ile tutulur.
    """

    __tablename__ = "job_analyses"
    __table_args__ = (
        CheckConstraint("match_score BETWEEN 0 AND 100", name="match_score_range"),
        Index(None, "user_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    # Bir başvurunun en fazla bir analizi olur. Başvuru silinince analiz kalır, bağlantı boşalır.
    application_id: Mapped[int | None] = mapped_column(
        ForeignKey("applications.id", ondelete="SET NULL"), unique=True
    )
    job_text: Mapped[str] = mapped_column(Text)

    # LLM çıktısı; uzunluğu öngörülemediği için sınırsız metin.
    position: Mapped[str | None] = mapped_column(Text)
    experience: Mapped[str | None] = mapped_column(Text)
    required_skills: Mapped[list[str]]
    preferred_skills: Mapped[list[str]]

    # Uyum skoru hesaplanana kadar boştur (K2-04).
    match_score: Mapped[int | None] = mapped_column(SmallInteger)
    matched_skills: Mapped[list[str] | None]
    missing_skills: Mapped[list[str] | None]

    llm_model: Mapped[str] = mapped_column(String(100))
