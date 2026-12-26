"""Başvuru sorguları; hepsi `user_id` ile filtrelenir. `flush` eder, `commit` etmez; işlemi servis bitirir."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.backend.models import Application


def list_for_user(session: Session, user_id: int) -> list[Application]:
    """En yeni başvuru önce; aynı günün başvurularında son eklenen önce."""
    query = (
        select(Application)
        .where(Application.user_id == user_id)
        .order_by(Application.applied_at.desc(), Application.id.desc())
    )
    return list(session.scalars(query))


def get_for_user(session: Session, *, user_id: int, application_id: int) -> Application | None:
    """Kayıt yoksa ya da başka bir kullanıcıya aitse `None` döner."""
    query = select(Application).where(Application.id == application_id, Application.user_id == user_id)
    return session.scalar(query)


def add(session: Session, application: Application) -> Application:
    session.add(application)
    session.flush()
    return application


def delete_for_user(session: Session, *, user_id: int, application_id: int) -> bool:
    """Kayıt yoksa ya da başka bir kullanıcıya aitse hiçbir şey silmez ve `False` döner."""
    query = delete(Application).where(Application.id == application_id, Application.user_id == user_id)
    return session.execute(query).rowcount > 0
