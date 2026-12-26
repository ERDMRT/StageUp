"""Derlenmiş React arayüzünü API ile aynı adresten sunar (bkz. docs/02_ARCHITECTURE.md, Sistem Mimarisi)."""

from pathlib import Path, PurePosixPath

from fastapi import FastAPI
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from starlette.routing import Match, Mount
from starlette.types import Scope

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


class SinglePageApp(StaticFiles):
    """Dosya yoksa `index.html` döner; böylece `/applications` gibi bir sayfa yenilenince arayüz açılır."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        try:
            return await super().get_response(path, scope)
        except HTTPException as exc:
            # Uzantılı bir yol (ör. assets/eski.js) sayfa değil eksik dosyadır; 404 kalmalı.
            if exc.status_code != 404 or PurePosixPath(path).suffix:
                raise
            return await super().get_response("index.html", scope)


class FrontendMount(Mount):
    """`/api` yollarına hiç karışmaz; olmayan bir API yolu arayüz yerine JSON 404 döner."""

    def matches(self, scope: Scope) -> tuple[Match, Scope]:
        if scope["type"] == "http" and (scope["path"] + "/").startswith("/api/"):
            return Match.NONE, {}
        return super().matches(scope)


def mount_frontend(app: FastAPI, dist: Path = FRONTEND_DIST) -> None:
    """Arayüz derlenmişse sunar. Diğer tüm router'lardan sonra çağrılmalı; kalan bütün yolları karşılar."""
    if (dist / "index.html").is_file():
        app.router.routes.append(FrontendMount("/", app=SinglePageApp(directory=dist, html=True)))
