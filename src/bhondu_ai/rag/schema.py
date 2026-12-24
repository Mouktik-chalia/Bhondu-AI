"""Core dataclasses and provenance validation for Bhondu AI's RAG subsystem."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

SUPPORTED_DOC_TYPES: frozenset[str] = frozenset({"txt", "md", "transcript", "pdf"})
VALID_APPROVAL_STATUSES: frozenset[str] = frozenset({"approved", "pending_review", "rejected"})


def utc_now_iso() -> str:
    """Return the current UTC timestamp as an ISO-8601 string."""
    return datetime.now(UTC).isoformat()


def compute_content_hash(text: str) -> str:
    """Compute a deterministic SHA-256 hex digest for UTF-8 text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_doc_id(content_hash: str) -> str:
    """Derive a stable document ID from its SHA-256 content hash."""
    return f"doc_{content_hash[:16]}"


@dataclass
class DocumentMetadata:
    """Provenance and licensing metadata required before ingesting a document."""

    title: str
    source: str
    license_name: str
    approval_status: str = "pending_review"
    language: str = "en"
    doc_type: str = "txt"
    source_url: str | None = None
    created_at: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def validate(self, require_approved: bool = True) -> None:
        """Validate required provenance fields and optional approval gate."""
        for field_name in ("title", "source", "license_name", "language", "doc_type"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Document metadata '{field_name}' must be a non-empty string.")
        if self.doc_type not in SUPPORTED_DOC_TYPES:
            raise ValueError(
                f"Unsupported doc_type={self.doc_type!r}. "
                f"Expected one of {sorted(SUPPORTED_DOC_TYPES)}."
            )
        if self.approval_status not in VALID_APPROVAL_STATUSES:
            raise ValueError(
                f"Invalid approval_status={self.approval_status!r}. "
                f"Expected one of {sorted(VALID_APPROVAL_STATUSES)}."
            )
        if require_approved and self.approval_status != "approved":
            raise ValueError(
                f"Document '{self.title}' cannot be ingested with "
                f"approval_status={self.approval_status!r} (must be 'approved')."
            )


@dataclass
class Document:
    """Normalized document ready for chunking and SQLite storage."""

    doc_id: str
    title: str
    source: str
    content: str
    license_name: str
    approval_status: str
    language: str
    doc_type: str
    content_hash: str
    created_at: str
    ingested_at: str
    source_url: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class Chunk:
    """A bounded slice of a ``Document`` retaining source metadata."""

    chunk_id: str
    doc_id: str
    chunk_index: int
    text: str
    char_start: int
    char_end: int
    title: str
    source: str
    license_name: str
    language: str
    doc_type: str
    source_url: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievalResult:
    """A single ranked passage returned by a retriever."""

    chunk_id: str
    doc_id: str
    chunk_index: int
    text: str
    score: float
    title: str
    source: str
    license_name: str
    language: str
    doc_type: str
    source_url: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Citation:
    """Structured source reference mapped to a ``[Source N]`` prompt label."""

    label: str
    source_index: int
    doc_id: str
    chunk_id: str
    chunk_index: int
    title: str
    source: str
    score: float
    source_url: str | None = None
    license_name: str = ""
    language: str = ""


@dataclass
class RAGPromptResult:
    """Output of ``HybridRAGPipeline.prepare()`` (independent of LLM generation)."""

    query: str
    cleaned_query: str
    prompt: str
    citations: list[Citation]
    retrieved: list[RetrievalResult]
    has_relevant_sources: bool
    estimated_prompt_tokens: int
    token_budget: int
