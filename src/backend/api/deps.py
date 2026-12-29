from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.backend.core.config import Settings
from src.backend.core.rate_limit import RateLimiter
from src.backend.core.security import InvalidTokenError
from src.backend.models import User
from src.backend.services import auth as auth_service

# auto_error=False: başlık yoksa FastAPI'nin İngilizce 403'ü yerine kendi 401 yanıtımızı döneriz.
_bearer = HTTPBearer(auto_error=False, description="POST /api/auth/login yanıtındaki access_token")

UNAUTHENTICATED_MESSAGE = "Oturum geçersiz ya da süresi dolmuş. Lütfen tekrar giriş yapın."
RATE_LIMITED_MESSAGE = "Çok fazla ilan analizi istediniz. Lütfen bir süre sonra tekrar deneyin."
JOB_SEARCH_RATE_LIMITED_MESSAGE = "Çok fazla ilan araması yaptınız. Lütfen bir süre sonra tekrar deneyin."


def get_session(request: Request) -> Iterator[Session]:
    """İstek başına bir veritabanı oturumu açar ve istek bitince kapatır."""
    with request.app.state.session_factory() as session:
        yield session


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings


SessionDep = Annotated[Session, Depends(get_session)]
SettingsDep = Annotated[Settings, Depends(get_app_settings)]


def get_current_user(
    session: SessionDep,
    settings: SettingsDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    """Korumalı uç noktaların bağımlılığı: `Authorization: Bearer <token>` başlığındaki kullanıcıyı döner.

    Başlık yoksa, token geçersizse, süresi dolmuşsa ya da sahibi silinmişse aynı 401 yanıtı döner.
    """
    unauthenticated = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=UNAUTHENTICATED_MESSAGE,
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthenticated
    try:
        return auth_service.get_user_from_token(session, credentials.credentials, settings)
    except InvalidTokenError:
        raise unauthenticated from None


CurrentUser = Annotated[User, Depends(get_current_user)]


def limit_analysis_requests(request: Request, current_user: CurrentUser) -> None:
    """`POST /api/analyses` için kullanıcı başına istek sınırı; aşılınca 429 ve `Retry-After` döner.

    Kullanımı: `@router.post("", dependencies=[Depends(limit_analysis_requests)])`
    """
    _hit_or_429(request.app.state.analysis_rate_limiter, current_user.id, RATE_LIMITED_MESSAGE)


def limit_job_search_requests(request: Request, current_user: CurrentUser) -> None:
    """`GET /api/jobs` için kullanıcı başına istek sınırı; aşılınca 429 ve `Retry-After` döner."""
    _hit_or_429(request.app.state.job_search_rate_limiter, current_user.id, JOB_SEARCH_RATE_LIMITED_MESSAGE)


def _hit_or_429(limiter: RateLimiter, user_id: int, message: str) -> None:
    retry_after = limiter.hit(user_id)
    if retry_after is not None:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=message,
            headers={"Retry-After": str(retry_after)},
        )
