"""Kullanıcı tablosuna erişim.

Repository fonksiyonları `flush` eder ama `commit` etmez; işlemi (transaction) çağıran servis bitirir.
Böylece bir servis birden fazla repository çağrısını tek işlemde toplayabilir.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.backend.models import User


def normalize_email(email: str) -> str:
    """E-postalar küçük harfle saklanır ve aranır; `Ali@Ornek.com` ile `ali@ornek.com` aynı kullanıcıdır."""
    return email.strip().lower()


def create(session: Session, *, email: str, password_hash: str, full_name: str | None = None) -> User:
    """Kullanıcıyı ekler. E-posta kayıtlıysa `IntegrityError` fırlatır; çağıran bunu 409'a çevirir."""
    user = User(email=normalize_email(email), password_hash=password_hash, full_name=full_name)
    session.add(user)
    session.flush()
    return user


def get_by_id(session: Session, user_id: int) -> User | None:
    return session.get(User, user_id)


def get_by_email(session: Session, email: str) -> User | None:
    return session.scalar(select(User).where(User.email == normalize_email(email)))
