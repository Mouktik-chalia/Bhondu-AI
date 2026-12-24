"""Unicode-safe text cleaning for Bhondu AI's RAG pipeline.

Reuses ``bhondu_ai.data.pipeline.normalize_text`` for NFC normalization and
control-character cleanup while preserving Hindi/Devanagari characters,
punctuation, and paragraph boundaries.
"""

from __future__ import annotations

import re

from bhondu_ai.data.pipeline import normalize_text

_HORIZONTAL_WS_RE = re.compile(r"[^\S\n]+")
_EXCESS_NEWLINES_RE = re.compile(r"\n{3,}")
_TRANSCRIPT_TIMESTAMP_RE = re.compile(
    r"^\s*(?:\[\s*)?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?"
    r"(?:\s*-->\s*\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d{1,3})?)?(?:\s*\])?\s*"
)


def clean_text(text: str) -> str:
    """Normalize Unicode (NFC) and collapse excessive whitespace safely.

    Preserves paragraph breaks (up to one blank line), punctuation, and
    Devanagari/Hindi letters and combining marks.
    """
    if not isinstance(text, str):
        raise TypeError(f"Expected str, got {type(text).__name__}.")

    normalized = normalize_text(text)
    if not normalized:
        return ""

    # Normalize spaces/tabs within each line without removing line breaks.
    lines = [_HORIZONTAL_WS_RE.sub(" ", line).strip() for line in normalized.split("\n")]
    collapsed = "\n".join(lines)
    # Keep paragraph boundaries (max two consecutive newlines).
    collapsed = _EXCESS_NEWLINES_RE.sub("\n\n", collapsed)
    return collapsed.strip()


def clean_transcript_text(text: str) -> str:
    """Strip common timestamp prefixes from plain-text transcripts before cleaning."""
    if not isinstance(text, str):
        raise TypeError(f"Expected str, got {type(text).__name__}.")

    cleaned_lines: list[str] = []
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        stripped = raw_line.strip()
        # Skip pure numeric cue indices (e.g., SRT cue numbers).
        if stripped.isdigit():
            continue
        without_ts = _TRANSCRIPT_TIMESTAMP_RE.sub("", raw_line)
        cleaned_lines.append(without_ts)

    return clean_text("\n".join(cleaned_lines))


def clean_query(query: str) -> str:
    """Normalize a user query into a compact single-line string."""
    if not isinstance(query, str):
        raise TypeError(f"Expected str, got {type(query).__name__}.")
    cleaned = clean_text(query)
    return _HORIZONTAL_WS_RE.sub(" ", cleaned.replace("\n", " ")).strip()
