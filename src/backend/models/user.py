from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from src.backend.models.base import Base, CreatedAtMixin


class User(CreatedAtMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Küçük harfe çevrilmiş halde saklanır; çeviriyi repository yapar.
    email: Mapped[str] = mapped_column(String(320), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str | None] = mapped_column(String(120))
