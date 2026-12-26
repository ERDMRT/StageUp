from typing import Any, Protocol

import httpx

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_TIMEOUT_SECONDS = 30.0


class LLMError(Exception):
    """LLM katmanındaki hataların ortak tabanı."""


class LLMUnavailableError(LLMError):
    """Sağlayıcıya ulaşılamadı veya sağlayıcı hata döndü."""


class LLMInvalidResponseError(LLMError):
    """Sağlayıcı yanıt verdi ama yanıt kullanılabilir değil."""


class LLMClient(Protocol):
    def generate_json(self, *, instructions: str, content: str, schema: dict[str, Any]) -> str:
        """Şemaya uyması istenen, henüz doğrulanmamış JSON metnini döndürür."""
        ...


class GeminiClient:
    def __init__(self, *, api_key: str, model: str, http_client: httpx.Client | None = None) -> None:
        self._api_key = api_key
        self._model = model
        self._http = http_client or httpx.Client(timeout=DEFAULT_TIMEOUT_SECONDS)

    def generate_json(self, *, instructions: str, content: str, schema: dict[str, Any]) -> str:
        try:
            response = self._http.post(
                f"{GEMINI_BASE_URL}/models/{self._model}:generateContent",
                headers={"x-goog-api-key": self._api_key},
                json={
                    "systemInstruction": {"parts": [{"text": instructions}]},
                    "contents": [{"role": "user", "parts": [{"text": content}]}],
                    "generationConfig": {
                        "responseMimeType": "application/json",
                        "responseJsonSchema": schema,
                    },
                },
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise LLMUnavailableError(f"Gemini HTTP {exc.response.status_code} döndü") from exc
        except httpx.RequestError as exc:
            raise LLMUnavailableError(f"Gemini isteği başarısız: {type(exc).__name__}") from exc

        try:
            candidate = response.json()["candidates"][0]
            parts = candidate["content"]["parts"]
            text = "".join(part["text"] for part in parts if "text" in part and not part.get("thought"))
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
            raise LLMInvalidResponseError("Gemini yanıtında metin bulunamadı") from exc
        if not text:
            raise LLMInvalidResponseError("Gemini boş yanıt döndü")
        return text
