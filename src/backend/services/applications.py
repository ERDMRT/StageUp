from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy.orm import Session

from src.backend.models import Application, ApplicationStatus, StatusHistory
from src.backend.repositories import applications as application_repository
from src.backend.services.application_status import OPEN_STATUSES, ensure_transition_allowed


class ApplicationNotFoundError(Exception):
    """Başvuru yok ya da başka bir kullanıcıya ait. Hangisi olduğu bilerek ayırt edilmez."""


def list_applications(session: Session, *, user_id: int) -> list[Application]:
    return application_repository.list_for_user(session, user_id)


def list_upcoming(session: Session, *, user_id: int) -> list[Application]:
    """Mülakatı henüz gelmemiş, sonuçlanmamış başvurular. Teklif ve Ret'te bekleyen mülakat kalmaz."""
    return application_repository.list_upcoming_for_user(
        session, user_id=user_id, since=datetime.now(UTC), statuses=OPEN_STATUSES
    )


def get_application(
    session: Session, *, user_id: int, application_id: int, for_update: bool = False
) -> Application:
    application = application_repository.get_for_user(
        session, user_id=user_id, application_id=application_id, for_update=for_update
    )
    if application is None:
        raise ApplicationNotFoundError
    return application


def get_history(session: Session, *, user_id: int, application_id: int) -> list[StatusHistory]:
    """Durum geçmişi, eskiden yeniye."""
    return get_application(session, user_id=user_id, application_id=application_id).history


def create_application(
    session: Session,
    *,
    user_id: int,
    company: str,
    position: str,
    applied_at: date,
    job_url: str | None = None,
    notes: str | None = None,
) -> Application:
    """Yeni başvuru her zaman `applied` durumunda başlar ve geçmişin ilk kaydı yazılır."""
    application = application_repository.add(
        session,
        Application(
            user_id=user_id,
            company=company,
            position=position,
            applied_at=applied_at,
            job_url=job_url,
            notes=notes,
            status=ApplicationStatus.APPLIED,
            history=[StatusHistory(to_status=ApplicationStatus.APPLIED)],
        ),
    )
    session.commit()
    return application


def update_application(
    session: Session, *, user_id: int, application_id: int, changes: dict[str, Any]
) -> Application:
    """`changes` yalnızca `ApplicationUpdateRequest` alanlarını taşır; durum bu yoldan değişmez."""
    application = get_application(session, user_id=user_id, application_id=application_id)
    for field, value in changes.items():
        setattr(application, field, value)
    session.commit()
    return application


def change_status(
    session: Session, *, user_id: int, application_id: int, target: ApplicationStatus
) -> Application:
    """Durumu değiştirir ve geçmişe yazar; izinsiz geçişte `InvalidStatusTransitionError` yükselir.

    Satır kilitlenir: aynı anda gelen iki istek, aynı durumdan iki ayrı geçiş yapamaz.
    """
    application = get_application(
        session, user_id=user_id, application_id=application_id, for_update=True
    )
    ensure_transition_allowed(application.status, target)
    application.history.append(StatusHistory(from_status=application.status, to_status=target))
    application.status = target
    session.commit()
    return application


def delete_application(session: Session, *, user_id: int, application_id: int) -> None:
    """Durum geçmişi başvuruyla birlikte silinir, ilan analizi kalır (veritabanındaki ON DELETE kuralları)."""
    if not application_repository.delete_for_user(session, user_id=user_id, application_id=application_id):
        raise ApplicationNotFoundError
    session.commit()
