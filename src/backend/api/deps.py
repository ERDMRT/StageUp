from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.backend.core.config import Settings
from src.backend.core.security import InvalidTokenError
from src.backend.models import User
from src.backend.services import auth as auth_service

# auto_error=False: başlık yoksa FastAPI'nin İngilizce 403'ü yerine kendi 401 yanıtımızı döneriz.
_bearer = HTTPBearer(auto_error=False, description="POST /api/auth/login yanıtındaki access_token")

UNAUTHENTICATED_MESSAGE = "Oturum geçersiz ya da süresi dolmuş. Lütfen tekrar giriş yapın."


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
