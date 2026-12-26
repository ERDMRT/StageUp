import json

import httpx
import pytest

from src.backend.services.llm_client import GeminiClient, LLMInvalidResponseError, LLMUnavailableError


def generate(handler):
    with httpx.Client(transport=httpx.MockTransport(handler)) as http:
        client = GeminiClient(api_key="sahte-anahtar", model="test-model", http_client=http)
        return client.generate_json(instructions="talimat", content="ilan", schema={"type": "object"})


def test_istek_bicimi_ve_yanit_metni():
    def handler(request):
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


@pytest.mark.parametrize("status", [400, 401, 429, 500, 503])
def test_http_hatasi_anahtari_sizdirmaz(status):
    with pytest.raises(LLMUnavailableError, match=str(status)) as error:
        generate(lambda request: httpx.Response(status))
    assert "sahte-anahtar" not in str(error.value)


@pytest.mark.parametrize("exception", [httpx.ReadTimeout, httpx.ConnectError])
def test_ag_hatasi(exception):
    def handler(request):
        raise exception("ağ hatası", request=request)

    with pytest.raises(LLMUnavailableError, match=exception.__name__):
        generate(handler)


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="json değil"),
        httpx.Response(200, json=[]),
        httpx.Response(200, json={"promptFeedback": {"blockReason": "SAFETY"}}),
        httpx.Response(200, json={"candidates": []}),
        httpx.Response(200, json={"candidates": [{"finishReason": "SAFETY"}]}),
        httpx.Response(200, json={"candidates": [{"content": {"parts": []}}]}),
    ],
)
def test_metin_icermeyen_yanit(response):
    with pytest.raises(LLMInvalidResponseError):
        generate(lambda request: response)
