"""Standalone RAG pipeline connecting query cleaning, retrieval, and prompt building.

Intentionally decoupled from ``BhonduTransformerLM`` and ``bhondu_ai.generation``
so retrieval and grounding can be tested and upgraded independently.
"""

from __future__ import annotations

from collections.abc import Callable

from bhondu_ai.rag.cleaner import clean_query
from bhondu_ai.rag.prompt_builder import (
    DEFAULT_SYSTEM_INSTRUCTION,
    TokenEncoder,
    build_rag_prompt,
)
from bhondu_ai.rag.retriever import Retriever
from bhondu_ai.rag.schema import RAGPromptResult


class HybridRAGPipeline:
    """Prepares grounded prompts and structured citations without invoking an LLM."""

    def __init__(
        self,
        retriever: Retriever,
        top_k: int = 3,
        token_budget: int = 192,
        tokenizer: TokenEncoder | None = None,
        token_counter: Callable[[str], int] | None = None,
        system_instruction: str = DEFAULT_SYSTEM_INSTRUCTION,
    ) -> None:
        if top_k < 1:
            raise ValueError(f"top_k must be >= 1, got {top_k}.")
        if token_budget < 16:
            raise ValueError(f"token_budget must be >= 16, got {token_budget}.")

        self.retriever: Retriever = retriever
        self.top_k: int = top_k
        self.token_budget: int = token_budget
        self.tokenizer: TokenEncoder | None = tokenizer
        self.token_counter: Callable[[str], int] | None = token_counter
        self.system_instruction: str = system_instruction

    def prepare(
        self,
        query: str,
        top_k: int | None = None,
        token_budget: int | None = None,
        language: str | None = None,
    ) -> RAGPromptResult:
        """Process ``query``, retrieve matching passages, and build a cited prompt."""
        eff_top_k = self.top_k if top_k is None else top_k
        eff_budget = self.token_budget if token_budget is None else token_budget

        cleaned = clean_query(query)
        retrieved = (
            self.retriever.retrieve(cleaned, top_k=eff_top_k, language=language)
            if cleaned
            else []
        )

        prompt, citations, est_tokens = build_rag_prompt(
            query=cleaned or query,
            retrieved=retrieved,
            token_budget=eff_budget,
            tokenizer=self.tokenizer,
            token_counter=self.token_counter,
            system_instruction=self.system_instruction,
        )

        return RAGPromptResult(
            query=query,
            cleaned_query=cleaned,
            prompt=prompt,
            citations=citations,
            retrieved=retrieved,
            has_relevant_sources=len(citations) > 0,
            estimated_prompt_tokens=est_tokens,
            token_budget=eff_budget,
        )
