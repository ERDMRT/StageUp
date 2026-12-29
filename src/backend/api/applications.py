from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from src.backend.api.deps import CurrentUser, SessionDep
from src.backend.schemas.applications import (
    ApplicationCreateRequest,
    ApplicationResponse,
    ApplicationStatusRequest,
    ApplicationUpdateRequest,
    StatusHistoryResponse,
)
from src.backend.services import applications as application_service
from src.backend.services.application_status import InvalidStatusTransitionError

router = APIRouter(
    prefix="/applications", tags=["başvurular"], responses={401: {"description": "Token yok ya da geçersiz"}}
)

APPLICATION_NOT_FOUND_MESSAGE = "Başvuru bulunamadı."
NOT_FOUND_RESPONSE = {404: {"description": "Başvuru bulunamadı"}}

# PostgreSQL id sütununun sınırı; daha büyük değer sorguda hataya (500) yol açar.
ApplicationId = Annotated[int, Path(gt=0, le=2**31 - 1)]


def _not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, APPLICATION_NOT_FOUND_MESSAGE)


@router.get("")
def list_applications(current_user: CurrentUser, session: SessionDep) -> list[ApplicationResponse]:
    applications = application_service.list_applications(session, user_id=current_user.id)
    return [ApplicationResponse.model_validate(application) for application in applications]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_application(
    body: ApplicationCreateRequest, current_user: CurrentUser, session: SessionDep
) -> ApplicationResponse:
    application = application_service.create_application(
        session, user_id=current_user.id, **body.model_dump()
    )
    return ApplicationResponse.model_validate(application)


# `/{application_id}` yolundan önce tanımlanmalıdır; yoksa "upcoming" bir id sanılır.
@router.get("/upcoming")
def list_upcoming(current_user: CurrentUser, session: SessionDep) -> list[ApplicationResponse]:
    applications = application_service.list_upcoming(session, user_id=current_user.id)
    return [ApplicationResponse.model_validate(application) for application in applications]


@router.get("/{application_id}", responses=NOT_FOUND_RESPONSE)
def get_application(
    application_id: ApplicationId, current_user: CurrentUser, session: SessionDep
) -> ApplicationResponse:
    try:
        application = application_service.get_application(
            session, user_id=current_user.id, application_id=application_id
        )
    except application_service.ApplicationNotFoundError:
        raise _not_found() from None
    return ApplicationResponse.model_validate(application)


@router.patch("/{application_id}", responses=NOT_FOUND_RESPONSE)
def update_application(
    application_id: ApplicationId,
    body: ApplicationUpdateRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> ApplicationResponse:
    try:
        application = application_service.update_application(
            session,
            user_id=current_user.id,
            application_id=application_id,
            changes=body.model_dump(exclude_unset=True),
        )
    except application_service.ApplicationNotFoundError:
        raise _not_found() from None
    return ApplicationResponse.model_validate(application)


@router.patch("/{application_id}/status", responses=NOT_FOUND_RESPONSE)
def change_status(
    application_id: ApplicationId,
    body: ApplicationStatusRequest,
    current_user: CurrentUser,
    session: SessionDep,
) -> ApplicationResponse:
    try:
        application = application_service.change_status(
            session, user_id=current_user.id, application_id=application_id, target=body.status
        )
    except application_service.ApplicationNotFoundError:
        raise _not_found() from None
    except InvalidStatusTransitionError as error:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(error)) from None
    return ApplicationResponse.model_validate(application)


@router.get("/{application_id}/history", responses=NOT_FOUND_RESPONSE)
def get_history(
    application_id: ApplicationId, current_user: CurrentUser, session: SessionDep
) -> list[StatusHistoryResponse]:
    try:
        history = application_service.get_history(
            session, user_id=current_user.id, application_id=application_id
        )
    except application_service.ApplicationNotFoundError:
        raise _not_found() from None
    return [StatusHistoryResponse.model_validate(entry) for entry in history]


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND_RESPONSE)
def delete_application(application_id: ApplicationId, current_user: CurrentUser, session: SessionDep) -> None:
    try:
        application_service.delete_application(
            session, user_id=current_user.id, application_id=application_id
        )
    except application_service.ApplicationNotFoundError:
        raise _not_found() from None
