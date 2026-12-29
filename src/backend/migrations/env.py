"""Alembic'in çalışma ortamı: hangi veritabanına bağlanacağını ve hedef şemayı buradan öğrenir."""

from alembic import context
from sqlalchemy import create_engine, pool

from src.backend.core.config import get_settings
from src.backend.core.logging import configure_logging
from src.backend.models import Base

config = context.config
target_metadata = Base.metadata


def database_url() -> str:
    """Testler adresi `sqlalchemy.url` ile verir; verilmemişse uygulamanın DATABASE_URL ayarı kullanılır."""
    return config.get_main_option("sqlalchemy.url") or get_settings().sqlalchemy_database_url


def run_migrations_offline() -> None:
    """`alembic upgrade head --sql`: veritabanına bağlanmadan SQL çıktısı üretir."""
    context.configure(
        url=database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(database_url(), poolclass=pool.NullPool, hide_parameters=True)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


configure_logging("INFO")

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
