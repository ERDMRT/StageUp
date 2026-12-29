from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import StringConstraints

from src.backend.api.deps import SessionDep, SettingsDep, get_current_user, limit_job_search_requests
from src.backend.schemas.job_search import JobSearchAvailabilityResponse, JobSearchResponse
from src.backend.services.job_search import JobSearchUnavailableError, JoobleClient

router = APIRouter(
    prefix="/jobs", tags=["ilan arama"], responses={401: {"description": "Token yok ya da geçersiz"}}
)

UNAVAILABLE_MESSAGE = "İlan aramasına şu anda ulaşılamıyor. Lütfen biraz sonra tekrar deneyin."
NOT_CONFIGURED_MESSAGE = "İlan araması bu ortamda açık değil."

Keywords = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Location = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]


def get_jooble_client(request: Request, settings: SettingsDep) -> JoobleClient | None:
    """Anahtar tanımlı değilse `None`; uygulama açılır, yalnızca ilan araması kapalı kalır."""
    if settings.jooble_api_key is None or not settings.jooble_api_key.get_secret_value():
        return None
    return JoobleClient(
        api_key=settings.jooble_api_key.get_secret_value(),
        http_client=request.app.state.job_search_http_client,
    )


JoobleDep = Annotated[JoobleClient | None, Depends(get_jooble_client)]


@router.get("/availability", dependencies=[Depends(get_current_user)])
def get_availability(client: JoobleDep) -> JobSearchAvailabilityResponse:
    """Arayüz, ilan araması kapalıysa menüde bağlantısını göstermez."""
    return JobSearchAvailabilityResponse(available=client is not None)


@router.get(
    "",
    dependencies=[Depends(limit_job_search_requests)],
    responses={
        429: {"description": "İstek sınırı aşıldı"},
        503: {"description": "İlan araması kapalı ya da sağlayıcıya ulaşılamadı"},
    },
)
def search_jobs(
    client: JoobleDep,
    session: SessionDep,
    keywords: Annotated[Keywords, Query()],
    location: Annotated[Location, Query(description="Boşsa tüm Türkiye")] = "",
) -> JobSearchResponse:
    """Jooble'da ilan arar ve ilk sonuç sayfasını döner. Sonuçlar kaydedilmez."""
    if client is None:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, NOT_CONFIGURED_MESSAGE)
    session.commit()  # dış servis beklenirken veritabanı bağlantısı havuza geri verilir
    try:
        return client.search(keywords=keywords, location=location)
    except JobSearchUnavailableError:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, UNAVAILABLE_MESSAGE) from None
