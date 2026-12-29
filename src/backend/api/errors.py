import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.backend.api.middleware import REQUEST_ID_HEADER

logger = logging.getLogger(__name__)

UNEXPECTED_ERROR_MESSAGE = "Beklenmeyen bir hata oluştu. Lütfen daha sonra tekrar deneyin."


def register_error_handlers(app: FastAPI) -> None:
    """Doğrulama hatalarını 422, yakalanmayan hataları loglayıp iç ayrıntı sızdırmadan 500 ile yanıtlar.

    `HTTPException` FastAPI'nin kendi yakalayıcısında kalır; tüm hatalar `{"detail": ...}` biçimindedir.
    """

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        # FastAPI varsayılan olarak girilen değeri de (`input`) döner: şifre yanıtta geri giderdi ve bozuk
        # Unicode içeren değer JSON'a yazılamadığı için yanıt 500'e dönerdi.
        errors = [{key: value for key, value in error.items() if key != "input"} for error in exc.errors()]
        return JSONResponse(status_code=422, content={"detail": jsonable_encoder(errors)})

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        logger.error(
            "Beklenmeyen hata",
            exc_info=exc,
            extra={"request_id": request_id, "method": request.method, "path": request.url.path},
        )
        headers = {REQUEST_ID_HEADER: request_id} if request_id else None
        return JSONResponse(status_code=500, content={"detail": UNEXPECTED_ERROR_MESSAGE}, headers=headers)
