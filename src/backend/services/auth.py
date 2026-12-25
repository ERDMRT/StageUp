from dataclasses import dataclass
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.core import security
from src.backend.core.config import Settings
from src.backend.models import User
from src.backend.repositories import users as user_repository


class EmailAlreadyRegisteredError(Exception):
    """Bu e-posta ile kayıtlı bir kullanıcı var."""


class InvalidCredentialsError(Exception):
    """E-posta ya da şifre hatalı. Hangisinin hatalı olduğu bilerek ayırt edilmez."""


@dataclass(frozen=True)
class AccessToken:
    value: str
    expires_in_seconds: int


# Kayıtlı olmayan e-postada da bir hash doğrulaması yapılır; yanıt süresi e-postanın
# kayıtlı olup olmadığını ele vermesin.
_DUMMY_PASSWORD_HASH = security.hash_password("kayitli-olmayan-kullanici")


def register(session: Session, *, email: str, password: str, full_name: str | None = None) -> User:
    if user_repository.get_by_email(session, email) is not None:
        raise EmailAlreadyRegisteredError
    try:
        user = user_repository.create(
            session, email=email, password_hash=security.hash_password(password), full_name=full_name
        )
        session.commit()
    except IntegrityError as exc:
        # Aynı e-posta ile iki istek aynı anda geldiyse kontrolü ikisi de geçer; kısıt ikinciyi durdurur.
        session.rollback()
        raise EmailAlreadyRegisteredError from exc
    return user


def authenticate(session: Session, *, email: str, password: str) -> User:
    user = user_repository.get_by_email(session, email)
    if user is None:
        security.verify_password(password, _DUMMY_PASSWORD_HASH)
        raise InvalidCredentialsError
    if not security.verify_password(password, user.password_hash):
        raise InvalidCredentialsError
    if security.needs_rehash(user.password_hash):
        user.password_hash = security.hash_password(password)
        session.commit()
    return user


def issue_access_token(user: User, settings: Settings) -> AccessToken:
    expires_in = timedelta(minutes=settings.jwt_expire_minutes)
    token = security.create_access_token(
        user.id, secret=settings.jwt_secret.get_secret_value(), expires_in=expires_in
    )
    return AccessToken(value=token, expires_in_seconds=int(expires_in.total_seconds()))


def get_user_from_token(session: Session, token: str, settings: Settings) -> User:
    """Token geçersizse ya da sahibi artık yoksa `InvalidTokenError` fırlatır."""
    user_id = security.decode_access_token(token, secret=settings.jwt_secret.get_secret_value())
    user = user_repository.get_by_id(session, user_id)
    if user is None:
        raise security.InvalidTokenError("kullanıcı bulunamadı")
    return user
