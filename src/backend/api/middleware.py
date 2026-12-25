import logging
import time
from uuid import uuid4

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger("src.backend.request")

REQUEST_ID_HEADER = "X-Request-ID"
QUIET_PATHS = frozenset({"/health"})  # Render birkaç saniyede bir yoklar; INFO seviyesinde log kirletir.


class RequestLoggingMiddleware:
    """Her isteğe kimlik verir, yanıta `X-Request-ID` ekler ve istek bitince tek bir log kaydı yazar.

    Sorgu parametreleri ve gövde loglanmaz; yalnızca metot, yol, durum kodu ve süre yazılır.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid4().hex
        scope.setdefault("state", {})["request_id"] = request_id
        started = time.perf_counter()
        status_code = 500  # Yanıt başlamadan hata fırlarsa istek 500 ile biter.

        async def send_with_request_id(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                MutableHeaders(scope=message)[REQUEST_ID_HEADER] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_with_request_id)
        finally:
            level = logging.DEBUG if scope["path"] in QUIET_PATHS and status_code < 400 else logging.INFO
            logger.log(
                level,
                "İstek tamamlandı",
                extra={
                    "request_id": request_id,
                    "method": scope["method"],
                    "path": scope["path"],
                    "status_code": status_code,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                },
            )
