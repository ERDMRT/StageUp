"""Başvuru sorguları; hepsi `user_id` ile filtrelenir. `flush` eder, `commit` etmez; işlemi servis bitirir."""

from collections.abc import Collection
from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.backend.models import Application, ApplicationStatus


def list_for_user(session: Session, user_id: int) -> list[Application]:
    """En yeni başvuru önce; aynı günün başvurularında son eklenen önce."""
    query = (
        select(Application)
        .where(Application.user_id == user_id)
        .order_by(Application.applied_at.desc(), Application.id.desc())
    )
    return list(session.scalars(query))


def list_upcoming_for_user(
    session: Session, *, user_id: int, since: datetime, statuses: Collection[ApplicationStatus]
) -> list[Application]:
    """Mülakatı `since` anında ya da sonrasında olanlar; en yakın mülakat önce."""
    query = (
        select(Application)
        .where(
            Application.user_id == user_id,
            Application.interview_at >= since,
            Application.status.in_(statuses),
        )
        .order_by(Application.interview_at, Application.id)
    )
    return list(session.scalars(query))


def get_for_user(
    session: Session, *, user_id: int, application_id: int, for_update: bool = False
) -> Application | None:
    """Kayıt yoksa ya da başka bir kullanıcıya aitse `None` döner.

    `for_update` satırı işlem bitene kadar kilitler; aynı kaydı değiştirecek diğer istek bekler.
    """
    query = select(Application).where(Application.id == application_id, Application.user_id == user_id)
    if for_update:
        query = query.with_for_update()
    return session.scalar(query)


def add(session: Session, application: Application) -> Application:
    session.add(application)
    session.flush()
    return application


def delete_for_user(session: Session, *, user_id: int, application_id: int) -> bool:
    """Kayıt yoksa ya da başka bir kullanıcıya aitse hiçbir şey silmez ve `False` döner."""
    query = delete(Application).where(Application.id == application_id, Application.user_id == user_id)
    return session.execute(query).rowcount > 0
