from typing import Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

CONNECT_TIMEOUT_SECONDS = 5


def create_db_engine(url: str) -> Engine:
    """Veritabanı motorunu kurar. Bağlantı ilk sorguda açılır; burada veritabanına gidilmez."""
    # Hata mesajlarına sorgu parametreleri (e-posta, şifre hash'i vb.) yazılmasın; bu mesajlar loga gider.
    options: dict[str, Any] = {"hide_parameters": True}
    if url.startswith("sqlite"):
        # Yalnızca testler için: bellek içi veritabanı tek bağlantıda yaşar, istekler ayrı thread'de çalışır.
        options |= {"connect_args": {"check_same_thread": False}, "poolclass": StaticPool}
    else:
        # Neon boşta kalan veritabanını uyutur; kopmuş bağlantı kullanılmadan önce sınanır.
        options |= {"pool_pre_ping": True, "connect_args": {"connect_timeout": CONNECT_TIMEOUT_SECONDS}}
    return create_engine(url, **options)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)
