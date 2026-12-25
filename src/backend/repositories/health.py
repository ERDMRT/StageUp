from sqlalchemy import text
from sqlalchemy.orm import Session


def ping(session: Session) -> None:
    """Veritabanına en ucuz sorguyu gönderir. Ulaşılamıyorsa SQLAlchemyError fırlatır."""
    session.execute(text("SELECT 1"))
