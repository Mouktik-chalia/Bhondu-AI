"""Deterministic, offline Hinglish <-> Devanagari query expansion for Bhondu AI RAG.

Expands common lexical variants using a curated local dictionary without
calling external APIs or LLMs. Never translates numbers, acronyms, or
technical/proper tokens blindly.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

from bhondu_ai.rag.cleaner import clean_query

VALID_RETRIEVAL_STRATEGIES: frozenset[str] = frozenset({"original", "expanded", "combined"})

# Bidirectional Hinglish <-> Devanagari equivalence groups (all lowercase Latin keys).
# Keep strictly to high-confidence common words; do NOT add ambiguous names or tech terms.
DEFAULT_EQUIVALENCE_GROUPS: tuple[tuple[str, ...], ...] = (
    ("bharat", "भारत"),
    ("dilli", "delhi", "दिल्ली"),
    ("rajdhani", "राजधानी"),
    ("hindi", "हिंदी", "हिन्दी"),
    ("bhasha", "भाषा"),
    ("duniya", "दुनिया"),
    ("desh", "देश"),
    ("shahar", "शहर"),
    ("paani", "pani", "पानी"),
    ("khana", "खाना"),
    ("kitab", "किताब"),
    ("padhai", "पढ़ाई"),
    ("shiksha", "शिक्षा"),
    ("vigyan", "विज्ञान"),
    ("itihaas", "itihas", "इतिहास"),
    ("bhugol", "भूगोल"),
    ("samachar", "समाचार"),
    ("khel", "खेल"),
    ("madad", "मदद"),
    ("jaankari", "jankari", "जानकारी"),
    ("niyam", "नियम"),
    ("suraksha", "सुरक्षा"),
    ("mausam", "मौसम"),
    ("swasthya", "स्वास्थ्य"),
    ("vyapar", "व्यापार"),
    ("samay", "समय"),
    ("pariksha", "परीक्षा"),
    ("uttar", "उत्तर"),
    ("prashna", "प्रश्न"),
    ("namaste", "नमस्ते"),
    ("shukriya", "dhanyawad", "धन्यवाद"),
    ("aasaan", "asan", "आसान"),
    ("kya", "क्या"),
    ("kaise", "कैसे"),
    ("kyun", "kyu", "क्यों"),
    ("kab", "कब"),
    ("kahan", "kaha", "कहाँ", "कहां"),
    ("kaun", "कौन"),
    ("seekhna", "sikhna", "सीखना"),
)

_TOKEN_SPLIT_RE = re.compile(r"\S+")


def _is_protected_token(token: str, protected_lower: frozenset[str]) -> bool:
    """Return True if ``token`` looks like a number, acronym, technical term, or protected name."""
    stripped = token.strip(".,?!;:()[]{}\"'।")
    if not stripped:
        return True
    if stripped.lower() in protected_lower:
        return True
    # Protect any token containing digits (e.g., FTS5, 2026, v0.1).
    if any(ch.isdigit() for ch in stripped):
        return True
    # Protect technical identifiers containing underscores, dots, slashes, or hyphens.
    if any(ch in stripped for ch in ("_", ".", "/", "\\", "-")):
        return True
    # Protect ASCII acronyms (ALL CAPS, length >= 2, e.g., LLM, RAG, SQL) and mixed-case
    # identifiers/proper names (e.g., PyTorch, SQLite, Bhondu).
    if stripped.isascii():
        if len(stripped) >= 2 and stripped.isupper():
            return True
        if any(ch.isupper() for ch in stripped[1:]):
            return True
    return False


def _build_lookup(
    groups: Iterable[tuple[str, ...]],
    custom_lexicon: Mapping[str, Iterable[str]] | None = None,
) -> dict[str, tuple[str, ...]]:
    """Build a deterministic token -> variant-tuple mapping."""
    mapping: dict[str, list[str]] = {}

    for group in groups:
        cleaned_group = [
            clean_query(item).lower() if item.isascii() else clean_query(item)
            for item in group
        ]
        for token in cleaned_group:
            if not token:
                continue
            variants = mapping.setdefault(token, [])
            for other in cleaned_group:
                if other and other != token and other not in variants:
                    variants.append(other)

    if custom_lexicon:
        for key, vals in custom_lexicon.items():
            norm_key = clean_query(key).lower() if key.isascii() else clean_query(key)
            if not norm_key:
                continue
            variants = mapping.setdefault(norm_key, [])
            for val in vals:
                norm_val = clean_query(val).lower() if val.isascii() else clean_query(val)
                if norm_val and norm_val != norm_key and norm_val not in variants:
                    variants.append(norm_val)

    return {k: tuple(v) for k, v in mapping.items()}


class QueryExpander:
    """Deterministic multilingual query expander for Hinglish/Devanagari lexical variants."""

    def __init__(
        self,
        custom_lexicon: Mapping[str, Iterable[str]] | None = None,
        protected_terms: Iterable[str] | None = None,
        use_default_lexicon: bool = True,
        max_expansions: int = 4,
    ) -> None:
        if max_expansions < 0:
            raise ValueError(f"max_expansions must be >= 0, got {max_expansions}.")

        groups = DEFAULT_EQUIVALENCE_GROUPS if use_default_lexicon else ()
        self._lookup: dict[str, tuple[str, ...]] = _build_lookup(groups, custom_lexicon)
        self._protected: frozenset[str] = frozenset(
            term.strip().lower() for term in (protected_terms or ()) if term.strip()
        )
        self.max_expansions: int = max_expansions

    def token_variants(self, token: str) -> list[str]:
        """Return safe lexical variants for a single token (empty if protected/unknown)."""
        if _is_protected_token(token, self._protected):
            return []
        stripped = token.strip(".,?!;:()[]{}\"'।")
        key = stripped.lower() if stripped.isascii() else stripped
        return list(self._lookup.get(key, ()))

    def expand(self, query: str) -> list[str]:
        """Return deterministic variant queries derived from ``query`` (no exact original)."""
        cleaned = clean_query(query)
        if not cleaned or self.max_expansions == 0:
            return []

        tokens = _TOKEN_SPLIT_RE.findall(cleaned)
        if not tokens:
            return []

        # Collect one consolidated cross-script/variant token bag for strong recall.
        expanded_tokens: list[str] = []
        seen_terms: set[str] = {tok.lower() if tok.isascii() else tok for tok in tokens}
        per_variant_queries: list[str] = []

        for idx, tok in enumerate(tokens):
            variants = self.token_variants(tok)
            if not variants:
                continue
            # Build a focused single-substitution variant for precision.
            for var in variants:
                if var not in seen_terms:
                    seen_terms.add(var)
                    expanded_tokens.append(var)
                replaced = list(tokens)
                replaced[idx] = var
                candidate = " ".join(replaced)
                if candidate != cleaned and candidate not in per_variant_queries:
                    per_variant_queries.append(candidate)

        results: list[str] = []
        if expanded_tokens:
            # Consolidated bag-of-variants matches docs containing a mix of scripts.
            results.append(" ".join(expanded_tokens))
        for candidate in per_variant_queries:
            if candidate not in results:
                results.append(candidate)
            if len(results) >= self.max_expansions:
                break

        return results[: self.max_expansions]
