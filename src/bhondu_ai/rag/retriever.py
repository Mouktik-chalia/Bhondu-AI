"""Retriever protocol and SQLite FTS5 BM25 implementation."""

from __future__ import annotations

from typing import Protocol

from bhondu_ai.rag.cleaner import clean_query
from bhondu_ai.rag.query_expansion import VALID_RETRIEVAL_STRATEGIES, QueryExpander
from bhondu_ai.rag.schema import RetrievalResult
from bhondu_ai.rag.store import SQLiteRAGStore


class Retriever(Protocol):
    """Protocol allowing future dense/hybrid retrievers to plug in seamlessly."""

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        language: str | None = None,
    ) -> list[RetrievalResult]: ...


class FTS5Retriever:
    """Top-k lexical retriever backed by ``SQLiteRAGStore`` FTS5 BM25 ranking.

    Supports three deterministic retrieval strategies:
    - ``"original"``: search only the cleaned user query.
    - ``"expanded"``: search query-expansion variants (falls back to original if none).
    - ``"combined"``: search original (weight 1.0) plus expanded variants (discounted)
      and merge with duplicate removal.
    """

    def __init__(
        self,
        store: SQLiteRAGStore,
        min_score: float = 0.0,
        strategy: str = "original",
        query_expander: QueryExpander | None = None,
        expanded_weight: float = 0.85,
    ) -> None:
        if strategy not in VALID_RETRIEVAL_STRATEGIES:
            raise ValueError(
                f"Invalid retrieval strategy {strategy!r}. "
                f"Must be one of {sorted(VALID_RETRIEVAL_STRATEGIES)}."
            )
        if not (0.0 < expanded_weight <= 1.0):
            raise ValueError(f"expanded_weight must be in (0.0, 1.0], got {expanded_weight}.")

        self.store: SQLiteRAGStore = store
        self.min_score: float = min_score
        self.strategy: str = strategy
        self.query_expander: QueryExpander = query_expander or QueryExpander()
        self.expanded_weight: float = expanded_weight

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        language: str | None = None,
        strategy: str | None = None,
    ) -> list[RetrievalResult]:
        """Return deduplicated top-k matching chunks, or ``[]`` on empty query/no hits."""
        if top_k < 1:
            raise ValueError(f"top_k must be >= 1, got {top_k}.")

        eff_strategy = self.strategy if strategy is None else strategy
        if eff_strategy not in VALID_RETRIEVAL_STRATEGIES:
            raise ValueError(
                f"Invalid retrieval strategy {eff_strategy!r}. "
                f"Must be one of {sorted(VALID_RETRIEVAL_STRATEGIES)}."
            )

        cleaned = clean_query(query)
        if not cleaned:
            return []

        weighted_queries: list[tuple[str, float]]
        if eff_strategy == "original":
            weighted_queries = [(cleaned, 1.0)]
        elif eff_strategy == "expanded":
            variants = self.query_expander.expand(cleaned)
            weighted_queries = (
                [(variant, 1.0) for variant in variants] if variants else [(cleaned, 1.0)]
            )
        else:
            variants = self.query_expander.expand(cleaned)
            weighted_queries = [(cleaned, 1.0)] + [
                (variant, self.expanded_weight) for variant in variants
            ]

        # Merge results across all executed queries, keeping best score per chunk/text.
        best_by_id: dict[str, RetrievalResult] = {}
        best_by_text: dict[str, RetrievalResult] = {}
        matched_original_ids: set[str] = set()
        pool_size = top_k * 2

        for q_idx, (q_text, weight) in enumerate(weighted_queries):
            is_original_query = q_idx == 0 and eff_strategy in ("original", "combined")
            candidates = self.store.search_fts(q_text, top_k=pool_size, language=language)
            for item in candidates:
                if is_original_query:
                    matched_original_ids.add(item.chunk_id)
                adjusted_score = item.score * weight
                if adjusted_score < self.min_score:
                    continue

                text_key = item.text.strip()
                existing_id = best_by_id.get(item.chunk_id)
                if existing_id is not None and existing_id.score >= adjusted_score:
                    continue

                existing_text = best_by_text.get(text_key)
                if existing_text is not None and existing_text.score >= adjusted_score:
                    continue

                updated = RetrievalResult(
                    chunk_id=item.chunk_id,
                    doc_id=item.doc_id,
                    chunk_index=item.chunk_index,
                    text=item.text,
                    score=adjusted_score,
                    title=item.title,
                    source=item.source,
                    license_name=item.license_name,
                    language=item.language,
                    doc_type=item.doc_type,
                    source_url=item.source_url,
                    metadata=dict(item.metadata),
                )
                best_by_id[item.chunk_id] = updated
                best_by_text[text_key] = updated

        # Deduplicate values; prioritize original-query matches ahead of expanded-only hits.
        ranked = sorted(
            best_by_text.values(),
            key=lambda r: (
                0 if r.chunk_id in matched_original_ids else 1,
                -r.score,
                r.doc_id,
                r.chunk_index,
            ),
        )
        return ranked[:top_k]
