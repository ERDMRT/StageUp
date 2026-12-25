from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.models import JobAnalysis
from src.backend.repositories import analyses as analysis_repository
from src.backend.services.job_analysis import JobAnalysisService
from src.backend.services.match_score import calculate_match


class ApplicationNotFoundError(Exception):
    """Başvuru yok ya da başka bir kullanıcıya ait. Hangisi olduğu bilerek ayırt edilmez."""


class ApplicationAlreadyAnalyzedError(Exception):
    """Bir başvurunun en fazla bir analizi olabilir."""


def create_analysis(
    session: Session,
    *,
    user_id: int,
    job_text: str,
    application_id: int | None,
    analyzer: JobAnalysisService,
    llm_model: str,
) -> JobAnalysis:
    """İlanı analiz eder, uyum skorunu hesaplar ve sonucu kaydeder. LLM hatasında hiçbir şey yazılmaz."""
    # Sonucu kaydedilemeyecek istek için LLM kotası harcanmaz.
    _check_application(session, user_id=user_id, application_id=application_id)
    # LLM çağrısı 30 saniye sürebilir; o sırada veritabanı bağlantısı havuza geri verilir.
    session.commit()

    requirements = analyzer.extract_requirements(job_text)

    match = calculate_match(requirements, analysis_repository.list_user_skill_names(session, user_id))
    analysis = JobAnalysis(
        user_id=user_id,
        application_id=application_id,
        job_text=job_text,
        **requirements.model_dump(),
        match_score=match.score,
        matched_skills=match.matched_skills,
        missing_skills=match.missing_required_skills + match.missing_preferred_skills,
        llm_model=llm_model,
    )
    try:
        analysis_repository.add(session, analysis)
        session.commit()
    except IntegrityError:
        # LLM beklenirken başvuru silinmiş ya da başka bir istekle analiz edilmiş olabilir.
        session.rollback()
        _check_application(session, user_id=user_id, application_id=application_id)
        raise
    return analysis


def _check_application(session: Session, *, user_id: int, application_id: int | None) -> None:
    if application_id is None:
        return
    if not analysis_repository.user_owns_application(session, user_id=user_id, application_id=application_id):
        raise ApplicationNotFoundError
    if analysis_repository.application_has_analysis(session, application_id):
        raise ApplicationAlreadyAnalyzedError
