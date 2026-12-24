"""Switchable LLM generation provider interfaces and registry."""

from bhondu_ai.data_generation.providers.base import (
    BaseGenerationProvider,
    BudgetExceededError,
    GenerationConfig,
    GenerationResult,
    MalformedResponseError,
    OfflineMockProvider,
    ProviderError,
    RateLimitError,
)
from bhondu_ai.data_generation.providers.http_providers import (
    AnthropicProvider,
    GeminiProvider,
    GroqProvider,
    OllamaProvider,
    OpenAIProvider,
)
from bhondu_ai.data_generation.providers.registry import (
    DEFAULT_MODELS,
    detect_all_providers,
    get_provider,
    parse_json_payload,
)

__all__ = [
    "AnthropicProvider",
    "BaseGenerationProvider",
    "BudgetExceededError",
    "DEFAULT_MODELS",
    "GeminiProvider",
    "GenerationConfig",
    "GenerationResult",
    "GroqProvider",
    "MalformedResponseError",
    "OfflineMockProvider",
    "OllamaProvider",
    "OpenAIProvider",
    "ProviderError",
    "RateLimitError",
    "detect_all_providers",
    "get_provider",
    "parse_json_payload",
]
