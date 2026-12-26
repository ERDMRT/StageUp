import json
import logging
import sys

import pytest

from src.backend.core.logging import JsonFormatter, configure_logging


def make_record(message: str = "mesaj", *, level: int = logging.INFO, **extra: object) -> logging.LogRecord:
    record = logging.LogRecord("test.logger", level, __file__, 1, message, None, None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_log_kaydi_tek_satir_gecerli_json_olur() -> None:
    output = JsonFormatter().format(make_record("Başvuru oluşturuldu"))

    assert "\n" not in output
    payload = json.loads(output)
    assert payload["level"] == "INFO"
    assert payload["logger"] == "test.logger"
    assert payload["message"] == "Başvuru oluşturuldu"
    assert payload["timestamp"].endswith("+00:00")
    # Türkçe karakterler kaçış dizisine çevrilmez; loglar okunabilir kalır.
    assert "Başvuru oluşturuldu" in output


def test_extra_alanlari_ust_duzeye_eklenir() -> None:
    record = make_record(request_id="abc123", status_code=404, duration_ms=12.5)

    payload = json.loads(JsonFormatter().format(record))

    assert payload["request_id"] == "abc123"
    assert payload["status_code"] == 404
    assert payload["duration_ms"] == 12.5
    # LogRecord'un iç alanları çıktıya sızmaz.
    standard = {"timestamp", "level", "logger", "message"}
    assert set(payload) == standard | {"request_id", "status_code", "duration_ms"}


def test_uvicorn_un_renk_kodlu_mesaj_kopyasi_yazilmaz() -> None:
    record = make_record("Uvicorn çalışıyor", color_message="\x1b[1mUvicorn çalışıyor\x1b[0m")

    assert "color_message" not in json.loads(JsonFormatter().format(record))


def test_mesaj_argumanlari_bicimlendirilir() -> None:
    record = logging.LogRecord("test.logger", logging.INFO, __file__, 1, "deneme %d/%d", (2, 3), None)

    assert json.loads(JsonFormatter().format(record))["message"] == "deneme 2/3"


def test_hata_traceback_ile_birlikte_yazilir() -> None:
    try:
        raise ValueError("bozuk değer")
    except ValueError:
        record = logging.LogRecord("test.logger", logging.ERROR, __file__, 1, "hata", None, sys.exc_info())

    payload = json.loads(JsonFormatter().format(record))

    assert payload["level"] == "ERROR"
    assert "Traceback (most recent call last)" in payload["exception"]
    assert "ValueError: bozuk değer" in payload["exception"]


def test_json_a_cevrilemeyen_extra_deger_logu_bozmaz() -> None:
    payload = json.loads(JsonFormatter().format(make_record(nesne=object())))

    assert payload["nesne"].startswith("<object object")


def test_configure_logging_stdout_a_json_yazar(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("INFO")

    logging.getLogger("test.logger").info("çalışıyor", extra={"request_id": "r1"})
    logging.getLogger("test.logger").debug("görünmemeli")

    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["message"] == "çalışıyor"
    assert json.loads(lines[0])["request_id"] == "r1"


def test_configure_logging_tekrar_cagrilinca_kayitlar_ciftlenmez(capsys: pytest.CaptureFixture[str]) -> None:
    foreign_handler = logging.NullHandler()
    logging.getLogger().addHandler(foreign_handler)

    configure_logging("INFO")
    configure_logging("DEBUG")
    logging.getLogger("test.logger").debug("bir kez")

    assert len(capsys.readouterr().out.strip().splitlines()) == 1
    # Başkasının eklediği handler'a dokunulmaz.
    assert foreign_handler in logging.getLogger().handlers


@pytest.mark.parametrize("name", ["httpx", "httpcore"])
def test_http_istemcisinin_istek_loglari_kapatilir(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("DEBUG")

    logging.getLogger(name).info("HTTP Request: GET https://ornek.test/?key=cok-gizli")
    logging.getLogger(name).warning("bağlantı yeniden deneniyor")

    lines = capsys.readouterr().out.strip().splitlines()
    assert [json.loads(line)["message"] for line in lines] == ["bağlantı yeniden deneniyor"]


def test_uvicorn_loglari_json_bicimine_yonlenir(capsys: pytest.CaptureFixture[str]) -> None:
    logging.getLogger("uvicorn.error").addHandler(logging.StreamHandler(sys.stdout))

    configure_logging("INFO")
    logging.getLogger("uvicorn.error").info("Uvicorn başladı")
    logging.getLogger("uvicorn.access").info("GET /health 200")

    lines = capsys.readouterr().out.strip().splitlines()
    assert [json.loads(line)["message"] for line in lines] == ["Uvicorn başladı"]
