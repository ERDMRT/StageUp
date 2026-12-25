from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.backend.services.llm_client import LLMInvalidResponseError, LLMUnavailableError


def register_llm_error_handlers(app: FastAPI) -> None:
    """LLM hatalarını iç ayrıntı sızdırmadan 502/503 yanıtlarına çevirir."""

    @app.exception_handler(LLMInvalidResponseError)
    def invalid_response(request: Request, exc: LLMInvalidResponseError) -> JSONResponse:
        return JSONResponse(
            status_code=502,
            content={"detail": "İlan analiz edilemedi. Lütfen tekrar deneyin."},
        )

    @app.exception_handler(LLMUnavailableError)
    def unavailable(request: Request, exc: LLMUnavailableError) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"detail": "Analiz servisine şu anda ulaşılamıyor. Lütfen biraz sonra tekrar deneyin."},
        )
