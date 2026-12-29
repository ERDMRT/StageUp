from typing import Any, Protocol

import httpx

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
CONNECT_TIMEOUT_SECONDS = 5.0


class LLMError(Exception):
    """LLM katmanındaki hataların ortak tabanı."""

    retryable = False


class LLMUnavailableError(LLMError):
    """Sağlayıcıya ulaşılamadı veya sağlayıcı hata döndü."""

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


class LLMInvalidResponseError(LLMError):
    """Sağlayıcı yanıt verdi ama yanıt kullanılabilir değil."""

    def __init__(self, message: str, *, retryable: bool = True) -> None:
        super().__init__(message)
        self.retryable = retryable


class LLMClient(Protocol):
    def generate_json(
        self, *, instructions: str, content: str, schema: dict[str, Any], timeout: float
    ) -> str:
        """Şemaya uyması istenen, henüz doğrulanmamış JSON metnini döndürür."""
        ...


class UnconfiguredLLMClient:
    """LLM ayarları eksikken kullanılır; uygulama açılır, yalnızca ilan analizi 503 döner."""

    def generate_json(
        self, *, instructions: str, content: str, schema: dict[str, Any], timeout: float
    ) -> str:
        raise LLMUnavailableError("GEMINI_API_KEY ya da LLM_MODEL tanımlı değil")


class GeminiClient:
    def __init__(self, *, api_key: str, model: str, http_client: httpx.Client | None = None) -> None:
        self._api_key = api_key
        self._model = model
        self._http = http_client or httpx.Client()

    def generate_json(
        self, *, instructions: str, content: str, schema: dict[str, Any], timeout: float
    ) -> str:
        try:
            response = self._http.post(
                f"{GEMINI_BASE_URL}/models/{self._model}:generateContent",
                headers={"x-goog-api-key": self._api_key},
                timeout=httpx.Timeout(timeout, connect=min(CONNECT_TIMEOUT_SECONDS, timeout)),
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
            status = exc.response.status_code
            raise LLMUnavailableError(f"Gemini HTTP {status} döndü", retryable=status >= 500) from exc
        except httpx.TimeoutException as exc:
            raise LLMUnavailableError(f"Gemini zaman aşımı: {type(exc).__name__}") from exc
        except httpx.RequestError as exc:
            raise LLMUnavailableError(
                f"Gemini isteği başarısız: {type(exc).__name__}", retryable=True
            ) from exc

        try:
            body = response.json()
            if body.get("promptFeedback", {}).get("blockReason"):
                # Aynı metin yine engellenir; yeniden denemek yalnızca kotayı harcar.
                raise LLMInvalidResponseError("Gemini ilan metnini engelledi", retryable=False)
            candidate = body["candidates"][0]
            parts = candidate["content"]["parts"]
            text = "".join(part["text"] for part in parts if "text" in part and not part.get("thought"))
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
            raise LLMInvalidResponseError("Gemini yanıtında metin bulunamadı") from exc
        if not text:
            raise LLMInvalidResponseError("Gemini boş yanıt döndü")
        return text
