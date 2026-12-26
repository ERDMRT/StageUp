"""Uvicorn giriş noktası: `uvicorn src.backend.main:app`."""

from src.backend.api.frontend import mount_frontend
from src.backend.app import create_app

app = create_app()
mount_frontend(app)
