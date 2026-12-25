import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

# LogRecord'un kendi alanları; bunların dışındaki her şey `extra=` ile eklenmiş bağlamdır.
_STANDARD_ATTRS = frozenset(vars(logging.makeLogRecord({}))) | {"message", "asctime", "taskName"}
# Uvicorn'un terminal renk kodlu mesaj kopyası; JSON logda işe yaramaz.
_IGNORED_EXTRAS = frozenset({"color_message"})


class JsonFormatter(logging.Formatter):
    """Her log kaydını tek satırlık JSON olarak yazar; `extra=` ile verilen alanlar üst düzeye eklenir."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in vars(record).items():
            if key not in _STANDARD_ATTRS and key not in _IGNORED_EXTRAS and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


class _JsonStreamHandler(logging.StreamHandler):
    """`configure_logging` tekrar çağrıldığında kendi kurduğu handler'ı tanıyabilsin diye ayrı tip."""


def configure_logging(level: str = "INFO") -> None:
    """Kök logger'ı standart çıktıya JSON yazacak şekilde kurar. Tekrar çağrılması güvenlidir.

    Yalnızca daha önce kendi eklediği handler'ı değiştirir; başkasının eklediklerine (ör. pytest) dokunmaz.
    """
    handler = _JsonStreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    for existing in list(root.handlers):
        if isinstance(existing, _JsonStreamHandler):
            root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(level)

    # Uvicorn kendi biçimiyle yazmasın; kayıtları kök logger'a bıraksın.
    for name in ("uvicorn", "uvicorn.error"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True

    # httpx her isteğin tam adresini INFO ile yazar; sorgu parametresindeki gizli değerler loga düşmesin.
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)

    # İstekleri kendi ara katmanımız süre ve istek kimliğiyle logluyor; ikinci kayıt gereksiz.
    access_logger = logging.getLogger("uvicorn.access")
    access_logger.handlers.clear()
    access_logger.propagate = False
