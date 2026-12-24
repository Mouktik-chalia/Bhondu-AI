"""Provider registry, environment detection, and safe JSON payload parsing."""

from __future__ import annotations

import json
import os
import re
from datetime import UTC, datetime
from typing import Any

from bhondu_ai.data_generation.providers.base import (
    BaseGenerationProvider,
    GenerationConfig,
    MalformedResponseError,
    OfflineMockProvider,
)
from bhondu_ai.data_generation.providers.http_providers import (
    AnthropicProvider,
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)

DEFAULT_MODELS: dict[str, str] = {
    "gemini": "gemini-2.0-flash",
    "openai": "gpt-4o-mini",
    "groq": "llama-3.1-8b-instant",
    "anthropic": "claude-3-5-haiku-latest",
    "ollama": "llama3.1:8b",
    "offline_mock": "offline-mock-v1",
}

_PROVIDER_CLASSES: dict[str, type[BaseGenerationProvider]] = {
    "gemini": GeminiProvider,
    "openai": OpenAIProvider,
    "groq": GroqProvider,
    "anthropic": AnthropicProvider,
    "ollama": OllamaProvider,
    "offline_mock": OfflineMockProvider,
}

_ENV_VARS: dict[str, str] = {
    "gemini": "GEMINI_API_KEY",
    "openai": "OPENAI_API_KEY",
    "groq": "GROQ_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "ollama": "OLLAMA_HOST",
}

_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


def get_provider(
    name: str,
    config: GenerationConfig | None = None,
) -> BaseGenerationProvider:
    """Instantiate a generation provider by name."""
    key = name.strip().lower()
    if key not in _PROVIDER_CLASSES:
        supported = ", ".join(sorted(_PROVIDER_CLASSES))
        raise ValueError(f"Unknown provider '{name}'. Supported: {supported}.")
    cfg = config or GenerationConfig(model=DEFAULT_MODELS[key])
    return _PROVIDER_CLASSES[key](cfg)


def detect_all_providers() -> dict[str, Any]:
    """Return configuration status of all supported providers without revealing secrets."""
    statuses: list[dict[str, Any]] = []
    ready: list[str] = []
    for name, env_var in _ENV_VARS.items():
        configured = bool(os.environ.get(env_var))
        if configured:
            ready.append(name)
        statuses.append(
            {
                "provider": name,
                "env_var": env_var,
                "configured": configured,
                "default_model": DEFAULT_MODELS[name],
            }
        )
    return {
        "checked_at": datetime.now(UTC).isoformat(),
        "providers": statuses,
        "ready_providers": ready,
        "any_provider_configured": bool(ready),
        "offline_mode_supported": True,
    }


def parse_json_payload(raw_text: str) -> Any:
    """Parse JSON from raw LLM output, stripping optional Markdown code fences."""
    cleaned = raw_text.strip()
    if not cleaned:
        raise MalformedResponseError("Empty response text from provider.")
    if cleaned.startswith("```"):
        cleaned = _FENCE_RE.sub("", cleaned).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise MalformedResponseError(f"Malformed JSON from provider: {exc}") from exc
