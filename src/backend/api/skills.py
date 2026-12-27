from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from src.backend.api.deps import CurrentUser, SessionDep
from src.backend.schemas.skills import SkillCreateRequest, SkillResponse
from src.backend.services import skills as skill_service

router = APIRouter(
    prefix="/skills", tags=["yetenek profili"], responses={401: {"description": "Token yok ya da geçersiz"}}
)

SKILL_EXISTS_MESSAGE = "Bu yetenek profilinizde zaten var."
SKILL_NOT_FOUND_MESSAGE = "Yetenek bulunamadı."

# PostgreSQL id sütununun sınırı; daha büyük değer sorguda hataya (500) yol açar.
SkillId = Annotated[int, Path(gt=0, le=2**31 - 1)]


@router.get("")
def list_skills(current_user: CurrentUser, session: SessionDep) -> list[SkillResponse]:
    skills = skill_service.list_skills(session, user_id=current_user.id)
    return [SkillResponse.model_validate(skill) for skill in skills]


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Yetenek zaten var"}},
)
def add_skill(body: SkillCreateRequest, current_user: CurrentUser, session: SessionDep) -> SkillResponse:
    try:
        skill = skill_service.add_skill(session, user_id=current_user.id, name=body.name, level=body.level)
    except skill_service.SkillAlreadyExistsError:
        raise HTTPException(status.HTTP_409_CONFLICT, SKILL_EXISTS_MESSAGE) from None
    return SkillResponse.model_validate(skill)


@router.delete(
    "/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Yetenek bulunamadı"}},
)
def delete_skill(skill_id: SkillId, current_user: CurrentUser, session: SessionDep) -> None:
    try:
        skill_service.delete_skill(session, user_id=current_user.id, skill_id=skill_id)
    except skill_service.SkillNotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, SKILL_NOT_FOUND_MESSAGE) from None
