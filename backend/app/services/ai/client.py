import asyncio
import logging
import time
from typing import Any, Dict, Optional
from fastapi import HTTPException
import httpx

from backend.app.services.ai.validators import clean_json_str

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}
_SHARED_HTTP_CLIENT: Optional[httpx.AsyncClient] = None


def get_shared_http_client(timeout_seconds: float = 30.0) -> httpx.AsyncClient:
    global _SHARED_HTTP_CLIENT
    if _SHARED_HTTP_CLIENT is None or _SHARED_HTTP_CLIENT.is_closed:
        _SHARED_HTTP_CLIENT = httpx.AsyncClient(
            timeout=timeout_seconds,
            limits=httpx.Limits(max_connections=50, max_keepalive_connections=20),
        )
    return _SHARED_HTTP_CLIENT


async def close_shared_http_client() -> None:
    global _SHARED_HTTP_CLIENT
    if _SHARED_HTTP_CLIENT is not None and not _SHARED_HTTP_CLIENT.is_closed:
        await _SHARED_HTTP_CLIENT.aclose()
        _SHARED_HTTP_CLIENT = None


class LLMProviderClient:
    """Unified async HTTP client for Gemini, OpenAI, and mock/heuristic providers with retry and telemetry."""

    def __init__(
        self,
        provider: str,
        model_name: str,
        gemini_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        fallback_provider: Optional[str] = None,
        timeout_seconds: float = 30.0,
        max_retries: int = 2,
    ):
        self.provider = provider
        self.model_name = model_name
        self.gemini_key = gemini_key
        self.openai_key = openai_key
        self.fallback_provider = fallback_provider
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.last_usage: Dict[str, Any] = {}

    async def _post_with_retry(self, url: str, body: Dict[str, Any], headers: Dict[str, str], provider_label: str) -> httpx.Response:
        last_exc: Optional[Exception] = None
        client = get_shared_http_client(self.timeout_seconds)
        for attempt in range(self.max_retries + 1):
            try:
                resp = await client.post(url, json=body, headers=headers, timeout=self.timeout_seconds)
                if resp.status_code in RETRYABLE_STATUS_CODES and attempt < self.max_retries:
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                return resp
            except (httpx.ConnectError, httpx.TimeoutException) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                raise
        raise last_exc  # pragma: no cover

    async def complete_json(self, prompt: str, system_prompt: str) -> Optional[str]:
        try:
            return await self._complete_with_provider(self.provider, prompt, system_prompt)
        except HTTPException as primary_err:
            fb = (self.fallback_provider or "").strip().lower()
            if fb and fb != self.provider and fb in {"gemini", "openai", "mock"}:
                logger.warning("Primary AI provider %s failed (%s); failing over to %s.", self.provider, primary_err.detail, fb)
                res = await self._complete_with_provider(fb, prompt, system_prompt)
                self.last_usage["failover_from"] = self.provider
                return res
            raise

    async def _complete_with_provider(self, provider: str, prompt: str, system_prompt: str) -> Optional[str]:
        start = time.perf_counter()
        if provider == "mock":
            self.last_usage = {
                "provider": "mock",
                "model": "heuristic-engine",
                "latency_ms": round((time.perf_counter() - start) * 1000, 2),
                "total_tokens": 0,
            }
            return None

        logger.debug("Calling LLM provider=%s", provider)

        if provider in ["gemini", "auto"]:
            if not self.gemini_key or not self.gemini_key.startswith("AIza"):
                logger.info("Gemini key is missing or invalid. Falling back to built-in domain engine.")
                self.last_usage = {
                    "provider": "heuristic-fallback",
                    "model": "domain-engine",
                    "latency_ms": round((time.perf_counter() - start) * 1000, 2),
                    "total_tokens": 0,
                }
                return None

            try:
                model = self.model_name or "gemini-1.5-flash"
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_key}"
                headers = {"Content-Type": "application/json"}
                body = {
                    "contents": [
                        {
                            "role": "user",
                            "parts": [
                                {
                                    "text": f"{system_prompt}\n\nTask:\n{prompt}\n\nOutput STRICT valid JSON only without markdown fences."
                                }
                            ],
                        }
                    ],
                    "generationConfig": {
                        "temperature": 0.2,
                        "response_mime_type": "application/json",
                    },
                }
                resp = await self._post_with_retry(url, body, headers, "Google Gemini")
                elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
                if resp.status_code == 200:
                    data = resp.json()
                    usage = data.get("usageMetadata", {})
                    self.last_usage = {
                        "provider": "gemini",
                        "model": model,
                        "latency_ms": elapsed_ms,
                        "prompt_tokens": usage.get("promptTokenCount", 0),
                        "completion_tokens": usage.get("candidatesTokenCount", 0),
                        "total_tokens": usage.get("totalTokenCount", 0),
                    }
                    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    return clean_json_str(raw_text)
                err_detail = resp.text
                try:
                    err_json = resp.json()
                    err_detail = err_json.get("error", {}).get("message", resp.text)
                except Exception:
                    pass
                raise HTTPException(status_code=400, detail=f"Google Gemini API Error ({resp.status_code}): {err_detail}.")
            except httpx.ConnectError:
                raise HTTPException(status_code=503, detail="AI Engine Error: No Internet Connection. Please retry.")
            except httpx.TimeoutException:
                raise HTTPException(status_code=504, detail="AI Engine Error: Google Gemini request timed out.")
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"AI Engine Error: Failed to contact Google Gemini API ({str(e)}).")

        if provider == "openai":
            if not self.openai_key:
                raise HTTPException(status_code=400, detail="AI Engine Error: OpenAI API Key is missing.")
            try:
                url = "https://api.openai.com/v1/chat/completions"
                headers = {
                    "Authorization": f"Bearer {self.openai_key}",
                    "Content-Type": "application/json",
                }
                openai_model = self.model_name if (self.model_name and not self.model_name.startswith("gemini")) else "gpt-4o-mini"
                body = {
                    "model": openai_model,
                    "messages": [
                        {"role": "system", "content": f"{system_prompt}\nReturn STRICT JSON."},
                        {"role": "user", "content": prompt},
                    ],
                    "response_format": {"type": "json_object"},
                    "temperature": 0.2,
                }
                resp = await self._post_with_retry(url, body, headers, "OpenAI")
                elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
                if resp.status_code == 200:
                    data = resp.json()
                    usage = data.get("usage", {})
                    self.last_usage = {
                        "provider": "openai",
                        "model": openai_model,
                        "latency_ms": elapsed_ms,
                        "prompt_tokens": usage.get("prompt_tokens", 0),
                        "completion_tokens": usage.get("completion_tokens", 0),
                        "total_tokens": usage.get("total_tokens", 0),
                    }
                    return clean_json_str(data["choices"][0]["message"]["content"])
                raise HTTPException(status_code=400, detail=f"OpenAI API Error ({resp.status_code}): {resp.text}")
            except httpx.ConnectError:
                raise HTTPException(status_code=503, detail="AI Engine Error: No Internet Connection.")
            except httpx.TimeoutException:
                raise HTTPException(status_code=504, detail="AI Engine Error: OpenAI request timed out.")
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"OpenAI API Error: {str(e)}")

        return None
