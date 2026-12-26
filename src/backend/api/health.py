from fastapi import APIRouter

from src.backend.api.deps import SessionDep
from src.backend.schemas.health import HealthResponse
from src.backend.services.health import check_health

router = APIRouter(tags=["sistem"])


@router.get("/health")
def health(session: SessionDep) -> HealthResponse:
    """Uygulama ve veritabanı bağlantı durumu. Veritabanı kapalıyken de 200 döner."""
    return check_health(session)
