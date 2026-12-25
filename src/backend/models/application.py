from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.backend.models.base import Base, CreatedAtMixin, enum_values


class ApplicationStatus(StrEnum):
    APPLIED = "applied"  # Başvuruldu
    INTERVIEW = "interview"  # Mülakat
    OFFER = "offer"  # Teklif
    REJECTED = "rejected"  # Ret


def status_column_type(constraint_name: str) -> Enum:
    """Durumu metin olarak saklar ve izinli değerleri CHECK kısıtıyla veritabanında da korur.

    PostgreSQL'in yerel ENUM tipi kullanılmaz; yeni durum eklemek ek bir tip migration'ı gerektirirdi.
    """
    return Enum(
        ApplicationStatus,
        name=constraint_name,
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        length=20,
        values_callable=enum_values,
    )


class Application(CreatedAtMixin, Base):
    __tablename__ = "applications"
    __table_args__ = (
        Index(None, "user_id", "status"),  # kanban panosu
        Index(None, "user_id", "interview_at"),  # yaklaşan mülakatlar
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    company: Mapped[str] = mapped_column(String(200))
    position: Mapped[str] = mapped_column(String(200))
    job_url: Mapped[str | None] = mapped_column(String(2048))
    applied_at: Mapped[date]
    notes: Mapped[str | None] = mapped_column(Text)
    # Durum yalnızca services/ içindeki durum makinesi üzerinden değiştirilir (AGENTS.md kural 4).
    status: Mapped[ApplicationStatus] = mapped_column(
        status_column_type("status"),
        default=ApplicationStatus.APPLIED,
        server_default=ApplicationStatus.APPLIED.value,
    )
    interview_at: Mapped[datetime | None]
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now(), sort_order=101
    )

    history: Mapped[list["StatusHistory"]] = relationship(
        back_populates="application",
        order_by="StatusHistory.changed_at, StatusHistory.id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class StatusHistory(Base):
    __tablename__ = "status_history"
    __table_args__ = (Index(None, "application_id", "changed_at"),)  # zaman çizelgesi

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id", ondelete="CASCADE"))
    # Başvuru oluşturulurken yazılan ilk kayıtta boştur.
    from_status: Mapped[ApplicationStatus | None] = mapped_column(status_column_type("from_status"))
    to_status: Mapped[ApplicationStatus] = mapped_column(status_column_type("to_status"))
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())

    application: Mapped[Application] = relationship(back_populates="history")
