"""Uvicorn giriş noktası: `uvicorn src.backend.main:app`."""

from src.backend.app import create_app

app = create_app()
