from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, MetaData, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Kısıt ve indeks adları elle verilmez; Alembic'in ürettiği migration'lar her ortamda aynı adı kullanır.
NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

# PostgreSQL'de jsonb, bellek içi SQLite testlerinde düz JSON.
JSONList = JSON().with_variant(JSONB(), "postgresql")


class Base(DeclarativeBase):
    """Tüm SQLAlchemy modellerinin ortak tabanı. Alembic şemayı buradaki metadata'dan okur."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    type_annotation_map = {datetime: DateTime(timezone=True), list[str]: JSONList}

    def __repr__(self) -> str:
        """Yalnızca birincil anahtarı yazar; e-posta, şifre hash'i gibi alanlar loglara sızmaz."""
        identity = ", ".join(f"{c.name}={getattr(self, c.name)!r}" for c in self.__table__.primary_key)
        return f"<{type(self).__name__} {identity}>"


def enum_values(enum_class: Any) -> list[str]:
    """`Enum` sütunu veritabanına üye adını değil değerini (`applied`, `beginner`) yazsın diye."""
    return [member.value for member in enum_class]


class CreatedAtMixin:
    # sort_order: mixin sütunu tabloda kendi sütunlarından sonra gelsin.
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), sort_order=100)
