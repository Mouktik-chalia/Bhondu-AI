"""Bhondu AI Part 15 — Strict Approval-Gated Local FTS5 Fact Retriever.

Wraps `LocalFactRetrieverV14` with explicit availability reporting so evaluations
NEVER mislabel a 0-doc KB run as a `memory_rag` improvement!
"""

from __future__ import annotations

from typing import Optional

from bhondu_local_rag_v14 import LocalFactRetrieverV14

RAG_V15_VERSION = "15.0"


class LocalFactRetrieverV15(LocalFactRetrieverV14):
    """Strict FTS5 retriever exposing `is_available` & `availability_reason`."""

    def __init__(self, kb_jsonl_path: Optional[str] = None, db_path: str = ":memory:", allow_unverified: bool = False) -> None:
        super().__init__(kb_jsonl_path=kb_jsonl_path, db_path=db_path, allow_unverified=allow_unverified)

    @property
    def is_available(self) -> bool:
        return self.count_docs() > 0

    @property
    def availability_reason(self) -> str:
        if self.count_docs() > 0:
            return f"AVAILABLE ({self.loaded_verified_count} human_verified, allow_unverified={self.allow_unverified})"
        return f"UNAVAILABLE_0_VERIFIED_DOCS (skipped_pending={self.skipped_unverified_count}, allow_unverified={self.allow_unverified})"

    def status_dict(self) -> dict:
        return {
            "version": RAG_V15_VERSION,
            "is_available": self.is_available,
            "loaded_docs": self.count_docs(),
            "loaded_verified_count": self.loaded_verified_count,
            "skipped_unverified_count": self.skipped_unverified_count,
            "allow_unverified": self.allow_unverified,
            "reason": self.availability_reason,
        }
