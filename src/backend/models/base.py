from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Tüm SQLAlchemy modellerinin ortak tabanı. Alembic şemayı buradaki metadata'dan okur."""
