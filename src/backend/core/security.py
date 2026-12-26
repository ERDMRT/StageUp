"""Şifre hash'leme ve JWT üretme/doğrulama. Veritabanından ve HTTP'den habersizdir."""

from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

JWT_ALGORITHM = "HS256"

_hasher = PasswordHasher()  # Argon2id, kütüphanenin önerdiği varsayılan maliyet ayarları


class InvalidTokenError(Exception):
    """Token bozuk, süresi dolmuş, imzası geçersiz ya da beklenen alanları taşımıyor."""


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    """Maliyet ayarları yükseltildiyse eski hash'ler bir sonraki başarılı girişte yenilenir."""
    return _hasher.check_needs_rehash(password_hash)


def create_access_token(user_id: int, *, secret: str, expires_in: timedelta) -> str:
    now = datetime.now(UTC)
    claims = {"sub": str(user_id), "iat": now, "exp": now + expires_in}
    return jwt.encode(claims, secret, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str, *, secret: str) -> int:
    """Token geçerliyse kullanıcı kimliğini döner, değilse `InvalidTokenError` fırlatır.

    Algoritma sabittir; token'ın kendi başlığındaki `alg` değerine güvenilmez.
    """
    try:
        claims = jwt.decode(
            token, secret, algorithms=[JWT_ALGORITHM], options={"require": ["exp", "iat", "sub"]}
        )
        return int(claims["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise InvalidTokenError(type(exc).__name__) from exc
