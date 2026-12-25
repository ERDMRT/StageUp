import json

import httpx
import pytest

from src.backend.services.llm_client import GeminiClient, LLMInvalidResponseError, LLMUnavailableError


def generate(handler):
    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        client = GeminiClient(api_key="sahte-anahtar", model="test-model", http_client=http)
        return client.generate_json(
            instructions="talimat", content="ilan", schema={"type": "object"}, timeout=12
        )


def test_istek_bicimi_ve_yanit_metni():
    def handler(request):
        assert request.extensions["timeout"] == {"connect": 5.0, "read": 12, "write": 12, "pool": 12}
        assert request.url.path == "/v1beta/models/test-model:generateContent"
        assert request.headers["x-goog-api-key"] == "sahte-anahtar"
        assert "sahte-anahtar" not in str(request.url)
        body = json.loads(request.content)
        assert body["systemInstruction"]["parts"][0]["text"] == "talimat"
        assert body["contents"][0]["parts"][0]["text"] == "ilan"
        assert body["generationConfig"] == {
            "responseMimeType": "application/json",
            "responseJsonSchema": {"type": "object"},
        }
        parts = [{"text": "düşünce", "thought": True}, {"text": '{"a":'}, {"text": "1}"}]
        return httpx.Response(200, json={"candidates": [{"content": {"parts": parts}}]})

    assert generate(handler) == '{"a":1}'


@pytest.mark.parametrize(
    ("status", "retryable"), [(400, False), (401, False), (429, False), (500, True), (503, True)]
)
def test_http_hatasi_anahtari_sizdirmaz(status, retryable):
    with pytest.raises(LLMUnavailableError, match=str(status)) as error:
        generate(lambda request: httpx.Response(status))
    assert "sahte-anahtar" not in str(error.value)
    assert error.value.retryable is retryable


@pytest.mark.parametrize(
    ("exception", "retryable"),
    [(httpx.ReadTimeout, False), (httpx.ConnectTimeout, False), (httpx.ConnectError, True)],
)
def test_ag_hatasi(exception, retryable):
    def handler(request):
        raise exception("ağ hatası", request=request)

    with pytest.raises(LLMUnavailableError, match=exception.__name__) as error:
        generate(handler)
    assert error.value.retryable is retryable


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="json değil"),
        httpx.Response(200, json=[]),
        httpx.Response(200, json={"candidates": []}),
        httpx.Response(200, json={"candidates": [{"finishReason": "SAFETY"}]}),
        httpx.Response(200, json={"candidates": [{"content": {"parts": []}}]}),
    ],
)
def test_metin_icermeyen_yanit(response):
    with pytest.raises(LLMInvalidResponseError) as error:
        generate(lambda request: response)
    assert error.value.retryable


def test_engellenen_ilan_metni_yeniden_denenemez():
    response = httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}})
    with pytest.raises(LLMInvalidResponseError, match="engelledi") as error:
        generate(lambda request: response)
    assert not error.value.retryable
