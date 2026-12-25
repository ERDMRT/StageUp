import json
import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.backend.api.llm_errors import register_llm_error_handlers
from src.backend.services.job_analysis import TOTAL_TIMEOUT_SECONDS, JobAnalysisService
from src.backend.services.llm_client import LLMInvalidResponseError, LLMUnavailableError

VALID = json.dumps({"position": None, "experience": None, "required_skills": ["SQL"], "preferred_skills": []})
BROKEN = '{"position": "GIZLI-YANIT"'


class FakeClock:
    def __init__(self):
        self.now = 100.0
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


class ScriptedLLM:
    """Sıradaki sonucu döndürür; her çağrı `duration` saniye sürer."""

    def __init__(self, clock, *results, duration=0.0):
        self.clock, self.results, self.duration = clock, list(results), duration
        self.timeouts = []

    def generate_json(self, *, timeout, **kwargs):
        self.timeouts.append(timeout)
        self.clock.now += self.duration
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def build(*results, duration=0.0):
    clock = FakeClock()
    llm = ScriptedLLM(clock, *results, duration=duration)
    return JobAnalysisService(llm, sleep=clock.sleep, clock=clock), llm, clock


def temporary_error():
    return LLMUnavailableError("Gemini HTTP 503 döndü", retryable=True)


def test_bozuk_json_iki_yeniden_denemeyle_duzelebilir():
    service, llm, clock = build(BROKEN, BROKEN, VALID)
    assert service.extract_requirements("ilan").required_skills == ["SQL"]
    assert len(llm.timeouts) == 3
    assert clock.sleeps == []


def test_bozuk_json_en_fazla_iki_kez_yeniden_denenir():
    service, llm, _ = build(BROKEN, BROKEN, BROKEN, VALID)
    with pytest.raises(LLMInvalidResponseError):
        service.extract_requirements("ilan")
    assert len(llm.timeouts) == 3


def test_gecici_saglayici_hatasi_beklenerek_yeniden_denenir():
    service, _, clock = build(temporary_error(), temporary_error(), VALID)
    assert service.extract_requirements("ilan").required_skills == ["SQL"]
    assert clock.sleeps == [1.0, 2.0]


def test_kalici_hata_ve_zaman_asimi_yeniden_denenmez():
    service, llm, _ = build(LLMUnavailableError("Gemini zaman aşımı: ReadTimeout"), VALID)
    with pytest.raises(LLMUnavailableError):
        service.extract_requirements("ilan")
    assert len(llm.timeouts) == 1


def test_engellenen_ilan_yeniden_denenmez():
    service, llm, _ = build(LLMInvalidResponseError("engellendi", retryable=False), VALID)
    with pytest.raises(LLMInvalidResponseError):
        service.extract_requirements("ilan")
    assert len(llm.timeouts) == 1


def test_denemeler_ortak_sure_butcesini_paylasir():
    service, llm, _ = build(BROKEN, BROKEN, VALID, duration=16)
    with pytest.raises(LLMInvalidResponseError):
        service.extract_requirements("ilan")
    assert llm.timeouts == [TOTAL_TIMEOUT_SECONDS, TOTAL_TIMEOUT_SECONDS - 16]


def test_hatalar_icerik_sizdirmadan_loglanir(caplog):
    service, _, _ = build(BROKEN, BROKEN, BROKEN)
    with caplog.at_level(logging.WARNING), pytest.raises(LLMInvalidResponseError) as error:
        service.extract_requirements("GIZLI-ILAN")
    assert [r.levelname for r in caplog.records] == ["WARNING", "WARNING", "ERROR"]
    assert "LLMInvalidResponseError" in caplog.text
    assert "GIZLI" not in caplog.text
    assert "GIZLI" not in str(error.value.__cause__)


@pytest.mark.parametrize(
    ("results", "status", "message"),
    [
        ([BROKEN] * 3, 502, "İlan analiz edilemedi"),
        ([LLMUnavailableError("GIZLI-AYRINTI")], 503, "ulaşılamıyor"),
    ],
)
def test_hatalar_anlasilir_http_yanitina_cevrilir(results, status, message):
    service, _, _ = build(*results)
    app = FastAPI()
    register_llm_error_handlers(app)

    @app.get("/analiz")
    def analyze():
        return service.extract_requirements("ilan")

    response = TestClient(app).get("/analiz")
    assert response.status_code == status
    assert message in response.json()["detail"]
    assert "GIZLI" not in response.text
