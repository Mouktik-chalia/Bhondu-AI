"""Base provider interface, configuration, errors, and offline mock implementation."""

from __future__ import annotations

import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


class ProviderError(RuntimeError):
    """Base error raised by generation providers."""


class RateLimitError(ProviderError):
    """Raised on HTTP 429 or transient provider throttling."""


class MalformedResponseError(ProviderError):
    """Raised when a provider returns invalid JSON or unexpected schema."""


class BudgetExceededError(RuntimeError):
    """Raised when estimated or actual generation spend exceeds configured budget."""


@dataclass(frozen=True)
class GenerationConfig:
    """Provider-agnostic generation configuration."""

    model: str
    temperature: float = 0.85
    max_tokens: int = 2048
    timeout_sec: float = 60.0
    max_retries: int = 3
    backoff_base_sec: float = 1.5
    input_cost_per_1m: float | None = None
    output_cost_per_1m: float | None = None
    seed: int = 42

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float | None:
        if self.input_cost_per_1m is None or self.output_cost_per_1m is None:
            return None
        return round(
            (input_tokens / 1_000_000.0) * self.input_cost_per_1m
            + (output_tokens / 1_000_000.0) * self.output_cost_per_1m,
            6,
        )


@dataclass
class GenerationResult:
    """Structured output returned by any generation provider."""

    provider: str
    model: str
    raw_text: str
    parsed_json: Any = None
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float | None = None
    latency_ms: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    settings: dict[str, Any] = field(default_factory=dict)


class BaseGenerationProvider(ABC):
    """Abstract base class for switchable LLM generation providers."""

    provider_name: str = "base"

    def __init__(self, config: GenerationConfig) -> None:
        self.config = config

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if credentials/endpoint required by this provider are present."""

    @abstractmethod
    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        """Execute a single provider request without retry logic."""

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        sleep_fn: Any = time.sleep,
    ) -> GenerationResult:
        """Execute a generation call with exponential-backoff retries on transient errors."""
        if not self.is_configured():
            raise ProviderError(
                f"Provider '{self.provider_name}' is not configured (missing env var or endpoint)."
            )

        last_exc: Exception | None = None
        attempts = max(1, self.config.max_retries + 1)
        for attempt in range(attempts):
            try:
                return self._send_request(system_prompt, user_prompt)
            except RateLimitError as exc:
                last_exc = exc
            except ProviderError as exc:
                # Retry transient 5xx/network errors, fail immediately on auth/client errors.
                msg = str(exc).lower()
                transient = any(
                    tok in msg for tok in ("timeout", "502", "503", "504", "500", "temporary")
                )
                if not transient:
                    raise
                last_exc = exc
            if attempt < attempts - 1:
                delay = self.config.backoff_base_sec * (2**attempt)
                sleep_fn(delay)

        raise ProviderError(
            f"Provider '{self.provider_name}' failed after {attempts} attempts: {last_exc}"
        ) from last_exc


class OfflineMockProvider(BaseGenerationProvider):
    """Deterministic offline provider for dry-runs and automated unit tests."""

    provider_name = "offline_mock"

    def __init__(
        self,
        config: GenerationConfig | None = None,
        canned_responses: list[str] | None = None,
    ) -> None:
        super().__init__(config or GenerationConfig(model="offline-mock-v1"))
        self._canned = list(canned_responses) if canned_responses is not None else []
        self._idx = 0

    def is_configured(self) -> bool:
        return True

    def _send_request(self, system_prompt: str, user_prompt: str) -> GenerationResult:
        if self._canned:
            raw = self._canned[self._idx % len(self._canned)]
            self._idx += 1
        else:
            raw = json.dumps([])
        return GenerationResult(
            provider=self.provider_name,
            model=self.config.model,
            raw_text=raw,
            input_tokens=max(1, (len(system_prompt) + len(user_prompt)) // 4),
            output_tokens=max(1, len(raw) // 4),
            estimated_cost_usd=0.0,
            latency_ms=0.0,
            settings={
                "temperature": self.config.temperature,
                "max_tokens": self.config.max_tokens,
                "seed": self.config.seed,
            },
        )
