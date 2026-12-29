from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.backend.core.text import fold_text
from src.backend.models import SkillLevel, UserSkill
from src.backend.repositories import skills as skill_repository


class SkillAlreadyExistsError(Exception):
    """Kullanıcının profilinde bu yetenek zaten var."""


class SkillNotFoundError(Exception):
    """Yetenek yok ya da başka bir kullanıcıya ait. Hangisi olduğu bilerek ayırt edilmez."""


def normalize_skill_name(name: str) -> str:
    """Büyük/küçük harf ve boşluk farkını yok sayan karşılaştırma anahtarı."""
    # Bazı harfler dönüşürken uzar (ß -> ss); sonuç sütunun 100 karakterlik sınırında kesilir.
    return " ".join(fold_text(name).split())[:100]


def list_skills(session: Session, *, user_id: int) -> list[UserSkill]:
    return skill_repository.list_for_user(session, user_id)


def add_skill(session: Session, *, user_id: int, name: str, level: SkillLevel | None) -> UserSkill:
    skill = UserSkill(user_id=user_id, name=name, normalized_name=normalize_skill_name(name), level=level)
    try:
        # Önceden sorgulanmaz: aynı anda gelen iki istekten ikincisini de benzersizlik kısıtı durdurur.
        skill_repository.add(session, skill)
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise SkillAlreadyExistsError from exc
    return skill


def delete_skill(session: Session, *, user_id: int, skill_id: int) -> None:
    if not skill_repository.delete_for_user(session, user_id=user_id, skill_id=skill_id):
        raise SkillNotFoundError
    session.commit()
