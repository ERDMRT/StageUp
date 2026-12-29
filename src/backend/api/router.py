"""`/api` altındaki tüm uç noktalar burada toplanır. Yeni bir router eklerken bu dosyaya bir satır eklenir.

`/health` bilerek bu önekin dışındadır (bkz. docs/02_ARCHITECTURE.md, API Özeti).
"""

from fastapi import APIRouter

from src.backend.api.analyses import router as analyses_router
from src.backend.api.applications import router as applications_router
from src.backend.api.auth import router as auth_router
from src.backend.api.job_search import router as job_search_router
from src.backend.api.skills import router as skills_router

api_router = APIRouter(prefix="/api")
api_router.include_router(skills_router)
api_router.include_router(auth_router)
api_router.include_router(analyses_router)
api_router.include_router(applications_router)
api_router.include_router(job_search_router)
