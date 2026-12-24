"""Connects ``HybridRAGPipeline`` to ``BhonduTransformerLM`` for cited answers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import torch
import torch.nn as nn

from bhondu_ai.config import GenerationConfig
from bhondu_ai.generation.generator import GenerationResult, TokenizerProtocol, generate_text
from bhondu_ai.rag.pipeline import HybridRAGPipeline
from bhondu_ai.rag.schema import Citation, RetrievalResult

DEFAULT_ABSTENTION_MESSAGE = (
    "I do not have enough verified information in my knowledge base to answer this question."
)


@dataclass
class RAGAnswerResult:
    """Structured end-to-end output returned by ``RAGAnswerGenerator.answer()``."""

    query: str
    answer: str
    prompt: str
    citations: list[Citation]
    retrieved: list[RetrievalResult]
    has_relevant_sources: bool
    prompt_tokens: int
    token_budget: int
    generated_tokens: int
    stopped_on_eos: bool
    device: str


class RAGAnswerGenerator:
    """Runs retrieval, builds a token-budgeted prompt, and generates an answer.

    Accepts any ``nn.Module`` (e.g. ``BhonduTransformerLM`` or a tiny mock model)
    and an optional injectable ``text_generator`` for checkpoint-free testing.
    """

    def __init__(
        self,
        rag_pipeline: HybridRAGPipeline,
        model: nn.Module,
        tokenizer: TokenizerProtocol,
        generation_config: GenerationConfig | None = None,
        text_generator: Callable[..., GenerationResult] = generate_text,
        default_top_k: int | None = None,
        abstain_when_no_context: bool = False,
        abstention_message: str = DEFAULT_ABSTENTION_MESSAGE,
        device: str | torch.device | None = None,
        seed: int | None = None,
        skip_special_tokens: bool = True,
    ) -> None:
        if default_top_k is not None and default_top_k < 1:
            raise ValueError(f"default_top_k must be >= 1, got {default_top_k}.")

        self.rag_pipeline: HybridRAGPipeline = rag_pipeline
        self.model: nn.Module = model
        self.tokenizer: TokenizerProtocol = tokenizer
        self.generation_config: GenerationConfig = generation_config or GenerationConfig()
        self.text_generator: Callable[..., GenerationResult] = text_generator
        self.default_top_k: int | None = default_top_k
        self.abstain_when_no_context: bool = abstain_when_no_context
        self.abstention_message: str = abstention_message
        self.device: str | torch.device | None = device
        self.seed: int | None = seed
        self.skip_special_tokens: bool = skip_special_tokens

    def _resolve_prompt_budget(self, max_new_tokens: int) -> int:
        """Compute a safe prompt token budget that never corrupts context boundaries."""
        if max_new_tokens < 0:
            raise ValueError(f"max_new_tokens must be non-negative, got {max_new_tokens}.")

        pipeline_budget = self.rag_pipeline.token_budget
        model_cfg = getattr(self.model, "config", None)
        context_length: int | None = getattr(model_cfg, "context_length", None)

        if context_length is None:
            return pipeline_budget

        available_for_prompt = context_length - max_new_tokens
        if available_for_prompt < 16:
            raise ValueError(
                f"Model context_length ({context_length}) minus max_new_tokens "
                f"({max_new_tokens}) leaves only {available_for_prompt} token(s) "
                f"for the prompt (minimum 16 required)."
            )
        return min(pipeline_budget, available_for_prompt)

    def answer(
        self,
        query: str,
        top_k: int | None = None,
        language: str | None = None,
        generation_config: GenerationConfig | None = None,
        max_new_tokens: int | None = None,
        temperature: float | None = None,
        top_p: float | None = None,
        gen_top_k: int | None = None,
        seed: int | None = None,
    ) -> RAGAnswerResult:
        """Retrieve context for ``query``, build a grounded prompt, and generate."""
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string.")

        gen_cfg = generation_config or self.generation_config
        eff_max_new_tokens = gen_cfg.max_new_tokens if max_new_tokens is None else max_new_tokens
        eff_top_k = self.default_top_k if top_k is None else top_k
        eff_seed = self.seed if seed is None else seed
        eff_budget = self._resolve_prompt_budget(eff_max_new_tokens)

        prompt_result = self.rag_pipeline.prepare(
            query=query,
            top_k=eff_top_k,
            token_budget=eff_budget,
            language=language,
        )

        # Ensure the assembled prompt never silently overflows the model context window.
        model_cfg = getattr(self.model, "config", None)
        context_length: int | None = getattr(model_cfg, "context_length", None)
        if context_length is not None:
            actual_prompt_tokens = len(self.tokenizer.encode(prompt_result.prompt))
            if actual_prompt_tokens > eff_budget:
                raise ValueError(
                    f"Constructed prompt ({actual_prompt_tokens} tokens) exceeds safe "
                    f"prompt budget ({eff_budget} tokens)."
                )
        else:
            actual_prompt_tokens = prompt_result.estimated_prompt_tokens

        if not prompt_result.has_relevant_sources and self.abstain_when_no_context:
            return RAGAnswerResult(
                query=query,
                answer=self.abstention_message,
                prompt=prompt_result.prompt,
                citations=[],
                retrieved=prompt_result.retrieved,
                has_relevant_sources=False,
                prompt_tokens=actual_prompt_tokens,
                token_budget=eff_budget,
                generated_tokens=0,
                stopped_on_eos=True,
                device="none",
            )

        try:
            gen_result = self.text_generator(
                model=self.model,
                tokenizer=self.tokenizer,
                prompt=prompt_result.prompt,
                config=gen_cfg,
                max_new_tokens=eff_max_new_tokens,
                temperature=temperature,
                top_k=gen_top_k,
                top_p=top_p,
                seed=eff_seed,
                device=self.device,
                skip_special_tokens=self.skip_special_tokens,
            )
        except Exception as exc:
            raise RuntimeError(f"RAG answer generation failed: {exc}") from exc

        return RAGAnswerResult(
            query=query,
            answer=gen_result.generated_text,
            prompt=prompt_result.prompt,
            citations=list(prompt_result.citations),
            retrieved=list(prompt_result.retrieved),
            has_relevant_sources=prompt_result.has_relevant_sources,
            prompt_tokens=actual_prompt_tokens,
            token_budget=eff_budget,
            generated_tokens=gen_result.num_generated_tokens,
            stopped_on_eos=gen_result.stopped_on_eos,
            device=gen_result.device,
        )
