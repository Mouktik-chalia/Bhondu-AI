"""Stdlib HTTPS provider adapters (Gemini, OpenAI, Groq, Anthropic, Ollama).

Security rules:
  - API keys are read from environment variables only at request time.
  - Keys are NEVER logged, printed, or stored in output metadata.
  - HTTPS certificate verification uses certifi when installed.
"""

from __future__ import annotations

import json
import os
import ssl
import time
import urllib.error
import urllib.request
from typing import Any

from bhondu_ai.data_generation.providers.base import (
    BaseGenerationProvider,
    GenerationConfig,
    GenerationResult,
    ProviderError,
    RateLimitError,
)


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def _post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout_sec: float,
) -> tuple[dict[str, Any], float]:
    """Send a JSON POST request using stdlib urllib and return (parsed_json, latency_ms)."""
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    ctx = _ssl_context() if url.startswith("https://") else None
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec, context=ctx) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            raise RateLimitError("HTTP 429 rate limit exceeded.") from exc
        if exc.code in (401, 403):
            raise ProviderError(f"HTTP {exc.code} authentication/authorization failed.") from exc
        raise ProviderError(f"HTTP {exc.code} error from provider endpoint.") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ProviderError(f"Network timeout/error: {exc}") from exc

    latency_ms = round((time.monotonic() - t0) * 1000.0, 2)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ProviderError(f"Provider returned non-JSON HTTP body: {exc}") from exc
    return parsed, latency_ms


class GeminiProvider(BaseGenerationProvider):
    """Google Gemini generateContent API adapter."""

    provider_name = "gemini"
    env_key = "GEMINI_API_KEY"

    def is_configured(self) -> bool:
        return bool(os.environ.get(self.env_key))

    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        api_key = os.environ[self.env_key]
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.config.model}:generateContent"
        )
        payload: dict[str, Any] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": self.config.temperature,
                "maxOutputTokens": self.config.max_tokens,
                "responseMimeType": "application/json",
            },
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }
        data, latency = _post_json(url, payload, headers, self.config.timeout_sec)
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
        raw_text = str(parts[0].get("text", "")) if parts else ""
        usage = data.get("usageMetadata") or {}
        in_tok = int(usage.get("promptTokenCount", 0))
        out_tok = int(usage.get("candidatesTokenCount", 0))
        return GenerationResult(
            provider=self.provider_name,
            model=self.config.model,
            raw_text=raw_text,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=self.config.estimate_cost(in_tok, out_tok),
            latency_ms=latency,
            settings={
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens,
                "response_mime_type": "application/json",
            },
        )


class _OpenAICompatibleProvider(BaseGenerationProvider):
    """Shared adapter for OpenAI-compatible chat/completions endpoints."""

    base_url: str = ""
    env_key: str = ""

    def is_configured(self) -> bool:
        return bool(os.environ.get(self.env_key))

    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        api_key = os.environ[self.env_key]
        payload: dict[str, Any] = {
            "model": self.config.model,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }
        data, latency = _post_json(self.base_url, payload, headers, self.config.timeout_sec)
        choices = data.get("choices") or []
        msg = choices[0].get("message") or {} if choices else {}
        raw_text = str(msg.get("content", ""))
        usage = data.get("usage") or {}
        in_tok = int(usage.get("prompt_tokens", 0))
        out_tok = int(usage.get("completion_tokens", 0))
        return GenerationResult(
            provider=self.provider_name,
            model=self.config.model,
            raw_text=raw_text,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=self.config.estimate_cost(in_tok, out_tok),
            latency_ms=latency,
            settings={
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens,
            },
        )


class OpenAIProvider(_OpenAICompatibleProvider):
    """OpenAI Chat Completions API adapter."""

    provider_name = "openai"
    env_key = "OPENAI_API_KEY"
    base_url = "https://api.openai.com/v1/chat/completions"


class GroqProvider(_OpenAICompatibleProvider):
    """Groq OpenAI-compatible Chat Completions API adapter."""

    provider_name = "groq"
    env_key = "GROQ_API_KEY"
    base_url = "https://api.groq.com/openai/v1/chat/completions"


class AnthropicProvider(BaseGenerationProvider):
    """Anthropic Messages API adapter."""

    provider_name = "anthropic"
    env_key = "ANTHROPIC_API_KEY"

    def is_configured(self) -> bool:
        return bool(os.environ.get(self.env_key))

    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        api_key = os.environ[self.env_key]
        url = "https://api.anthropic.com/v1/messages"
        payload: dict[str, Any] = {
            "model": self.config.model,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        }
        data, latency = _post_json(url, payload, headers, self.config.timeout_sec)
        content = data.get("content") or []
        raw_text = str(content[0].get("text", "")) if content else ""
        usage = data.get("usage") or {}
        in_tok = int(usage.get("input_tokens", 0))
        out_tok = int(usage.get("output_tokens", 0))
        return GenerationResult(
            provider=self.provider_name,
            model=self.config.model,
            raw_text=raw_text,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=self.config.estimate_cost(in_tok, out_tok),
            latency_ms=latency,
            settings={
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens,
            },
        )


class OllamaProvider(BaseGenerationProvider):
    """Local Ollama chat API adapter (no API key required)."""

    provider_name = "ollama"
    env_key = "OLLAMA_HOST"

    def __init__(self, config: GenerationConfig, host: str | None = None) -> None:
        super().__init__(config)
        self.host = (host or os.environ.get(self.env_key) or "").rstrip("/")

    def is_configured(self) -> bool:
        return bool(self.host)

    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        url = f"{self.host}/api/chat"
        payload: dict[str, Any] = {
            "model": self.config.model,
            "stream": False,
            "format": "json",
            "options": {"temperature": self.config.temperature, "seed": self.config.seed},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        data, latency = _post_json(
            url, payload, {"Content-Type": "application/json"}, self.config.timeout_sec
        )
        raw_text = str((data.get("message") or {}).get("content", ""))
        in_tok = int(data.get("prompt_eval_count", 0))
        out_tok = int(data.get("eval_count", 0))
        return GenerationResult(
            provider=self.provider_name,
            model=self.config.model,
            raw_text=raw_text,
            input_tokens=in_tok,
            output_tokens=out_tok,
            estimated_cost_usd=0.0,
            latency_ms=latency,
            settings={
                "temperature": self.config.temperature,
                "seed": self.config.seed,
                "host": self.host,
            },
        )
