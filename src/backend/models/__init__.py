"""Tüm modeller buradan içe aktarılır; Alembic tabloları ancak bu sayede görür."""

from src.backend.models.application import Application, ApplicationStatus, StatusHistory
from src.backend.models.base import Base
from src.backend.models.job_analysis import JobAnalysis
from src.backend.models.user import User
from src.backend.models.user_skill import SkillLevel, UserSkill

__all__ = [
    "Application",
    "ApplicationStatus",
    "Base",
    "JobAnalysis",
    "SkillLevel",
    "StatusHistory",
    "User",
    "UserSkill",
]
