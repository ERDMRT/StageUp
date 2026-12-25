from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.backend.models.base import Base, CreatedAtMixin, enum_values


class SkillLevel(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class UserSkill(CreatedAtMixin, Base):
    __tablename__ = "user_skills"
    # Aynı yetenek ikinci kez eklenemez; karşılaştırma normalize ad üzerinden yapılır.
    __table_args__ = (UniqueConstraint("user_id", "normalized_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))  # kullanıcının yazdığı haliyle
    normalized_name: Mapped[str] = mapped_column(String(100))  # boşlukları atılmış, küçük harf
    level: Mapped[SkillLevel | None] = mapped_column(
        Enum(
            SkillLevel,
            name="level",
            native_enum=False,
            create_constraint=True,
            validate_strings=True,
            length=20,
            values_callable=enum_values,
        )
    )
