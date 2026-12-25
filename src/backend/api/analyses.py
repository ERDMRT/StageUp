from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status

from src.backend.api.deps import CurrentUser, SessionDep, SettingsDep, limit_analysis_requests
from src.backend.schemas.analyses import AnalysisRequest, AnalysisResponse
from src.backend.services import analyses as analysis_service
from src.backend.services.job_analysis import JobAnalysisService
from src.backend.services.llm_client import GeminiClient, UnconfiguredLLMClient

router = APIRouter(prefix="/analyses", tags=["ilan analizi"])

APPLICATION_NOT_FOUND_MESSAGE = "Başvuru bulunamadı."
ALREADY_ANALYZED_MESSAGE = "Bu başvurunun zaten bir ilan analizi var."


def get_job_analyzer(request: Request, settings: SettingsDep) -> JobAnalysisService:
    if settings.gemini_api_key is None or not settings.llm_model:
        return JobAnalysisService(UnconfiguredLLMClient())
    return JobAnalysisService(
        GeminiClient(
            api_key=settings.gemini_api_key.get_secret_value(),
            model=settings.llm_model,
            http_client=request.app.state.llm_http_client,
        )
    )


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_analysis_requests)],
    responses={
        401: {"description": "Token yok ya da geçersiz"},
        404: {"description": "Başvuru bulunamadı"},
        409: {"description": "Başvurunun zaten bir analizi var"},
        429: {"description": "İstek sınırı aşıldı"},
        502: {"description": "LLM yanıtı kullanılamadı"},
        503: {"description": "LLM'e ulaşılamadı"},
    },
)
def create_analysis(
    body: AnalysisRequest,
    current_user: CurrentUser,
    session: SessionDep,
    settings: SettingsDep,
    analyzer: Annotated[JobAnalysisService, Depends(get_job_analyzer)],
) -> AnalysisResponse:
    """İlan metninden gereksinimleri çıkarır, uyum yüzdesini hesaplar ve sonucu kaydeder."""
    try:
        analysis = analysis_service.create_analysis(
            session,
            user_id=current_user.id,
            job_text=body.job_text,
            application_id=body.application_id,
            analyzer=analyzer,
            llm_model=settings.llm_model or "",
        )
    except analysis_service.ApplicationNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, APPLICATION_NOT_FOUND_MESSAGE) from None
    except analysis_service.ApplicationAlreadyAnalyzedError:
        raise HTTPException(status.HTTP_409_CONFLICT, ALREADY_ANALYZED_MESSAGE) from None
    return AnalysisResponse.model_validate(analysis)
