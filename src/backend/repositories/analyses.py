"""İlan analizine ait sorgular. `flush` eder ama `commit` etmez; işlemi çağıran servis bitirir."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.backend.models import Application, JobAnalysis, UserSkill


def add(session: Session, analysis: JobAnalysis) -> JobAnalysis:
    """Analizi ekler. Başvurunun zaten bir analizi varsa `IntegrityError` fırlatır."""
    session.add(analysis)
    session.flush()
    return analysis


def user_owns_application(session: Session, *, user_id: int, application_id: int) -> bool:
    query = select(Application.id).where(Application.id == application_id, Application.user_id == user_id)
    return session.scalar(query) is not None


def application_has_analysis(session: Session, application_id: int) -> bool:
    query = select(JobAnalysis.id).where(JobAnalysis.application_id == application_id)
    return session.scalar(query) is not None


def list_user_skill_names(session: Session, user_id: int) -> list[str]:
    return list(session.scalars(select(UserSkill.name).where(UserSkill.user_id == user_id)))
