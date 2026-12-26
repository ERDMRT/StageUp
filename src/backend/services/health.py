import logging

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.backend.repositories import health as health_repository
from src.backend.schemas.health import HealthResponse

logger = logging.getLogger(__name__)


def check_health(session: Session) -> HealthResponse:
    """Uygulama ayaktaysa `status` her zaman "ok"tur; veritabanı durumu ayrı alanda bildirilir."""
    try:
        health_repository.ping(session)
    except SQLAlchemyError as exc:
        # Hata metni bağlantı adresini içerebilir; yalnızca hata türü loglanır.
        logger.warning("Veritabanına ulaşılamıyor", extra={"error_type": type(exc).__name__})
        return HealthResponse(status="ok", database="down")
    return HealthResponse(status="ok", database="ok")
