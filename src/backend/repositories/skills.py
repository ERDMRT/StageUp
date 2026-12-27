"""Yetenek profiline ait sorgular. `flush` eder ama `commit` etmez; işlemi çağıran servis bitirir."""

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from src.backend.models import UserSkill


def list_for_user(session: Session, user_id: int) -> list[UserSkill]:
    return list(session.scalars(select(UserSkill).where(UserSkill.user_id == user_id).order_by(UserSkill.id)))


def add(session: Session, skill: UserSkill) -> UserSkill:
    """Yeteneği ekler. Kullanıcıda aynı `normalized_name` varsa `IntegrityError` fırlatır."""
    session.add(skill)
    session.flush()
    return skill


def delete_for_user(session: Session, *, user_id: int, skill_id: int) -> bool:
    """Kayıt yoksa ya da başka bir kullanıcıya aitse hiçbir şey silmez ve `False` döner."""
    query = delete(UserSkill).where(UserSkill.id == skill_id, UserSkill.user_id == user_id)
    return session.execute(query).rowcount > 0
