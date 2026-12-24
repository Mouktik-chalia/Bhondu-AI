"""Structured quality rubric, explanation validation, consistency checks, and audit reporting.

This module separates objective automated validation from subjective human quality scores.
It never modifies existing review logs and never automatically approves pending records.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from difflib import SequenceMatcher
from typing import Any

RUBRIC_DIMENSIONS: tuple[str, ...] = (
    "natural_hinglish",
    "coherence",
    "relevance",
    "helpfulness",
    "factual_reliability",
    "language_diversity",
)

RUBRIC_SHORT_ALIASES: dict[str, str] = {
    "nat": "natural_hinglish",
    "natural": "natural_hinglish",
    "natural_hinglish": "natural_hinglish",
    "natural_roman_hinglish": "natural_hinglish",
    "coh": "coherence",
    "coherence": "coherence",
    "conversational_coherence": "coherence",
    "rel": "relevance",
    "relevance": "relevance",
    "relevance_to_user_intent": "relevance",
    "help": "helpfulness",
    "helpfulness": "helpfulness",
    "response_quality": "helpfulness",
    "fact": "factual_reliability",
    "factual": "factual_reliability",
    "factual_reliability": "factual_reliability",
    "div": "language_diversity",
    "diversity": "language_diversity",
    "language_diversity": "language_diversity",
}

RUBRIC_LABELS: dict[str, str] = {
    "natural_hinglish": "Natural Roman Hinglish (0-5)",
    "coherence": "Conversational coherence (0-5)",
    "relevance": "Relevance to user intent (0-5)",
    "helpfulness": "Helpfulness and response quality (0-5)",
    "factual_reliability": "Factual reliability (0-5)",
    "language_diversity": "Language diversity and non-template phrasing (0-5)",
}

VALID_SAFETY_VALUES: frozenset[str] = frozenset({"PASS", "FAIL"})
VALID_DECISIONS: frozenset[str] = frozenset({"APPROVE", "REJECT", "NEEDS_REVISION", "SKIP"})

_MIN_SPECIFIC_REASON_CHARS = 8
_GENERIC_REASON_SET: frozenset[str] = frozenset(
    {
        "ok",
        "good",
        "fine",
        "bad",
        "nice",
        "approve",
        "approved",
        "reject",
        "rejected",
        "needs revision",
        "skip",
        "n/a",
        "na",
        "none",
        "-",
    }
)
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]+")
_SPACE_RE = re.compile(r"\s+")


def split_assistant_text(text: str) -> str:
    """Extract the assistant response portion from a conversation string."""
    match = re.match(r"^\s*User:\s*.*?\r?\nAssistant:\s*(.*)\s*$", text, flags=re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def normalize_for_similarity(text: str) -> str:
    """Lowercase and normalize whitespace/punctuation for similarity checks."""
    lowered = text.lower().strip()
    cleaned = _NON_ALNUM_RE.sub(" ", lowered)
    return _SPACE_RE.sub(" ", cleaned).strip()


def objective_validation_flags(text: str) -> dict[str, Any]:
    """Compute objective automated flags (separate from subjective human scores)."""
    return {
        "has_devanagari": bool(_DEVANAGARI_RE.search(text)),
        "has_pii_pattern": bool(_EMAIL_RE.search(text) or _PHONE_RE.search(text)),
        "char_length": len(text),
    }


def parse_rubric_scores(raw: str) -> dict[str, int]:
    """Parse 6 rubric scores (0-5) from 'nat=4,coh=5,...' or '4,5,5,4,5,4' format."""
    token = raw.strip()
    if not token:
        raise ValueError("Rubric scores cannot be empty.")

    scores: dict[str, int] = {}
    parts = [p.strip() for p in token.split(",") if p.strip()]

    if all("=" in p for p in parts):
        for part in parts:
            key_raw, val_raw = part.split("=", maxsplit=1)
            norm_key = RUBRIC_SHORT_ALIASES.get(key_raw.strip().lower())
            if norm_key is None:
                raise ValueError(
                    f"Unknown rubric dimension {key_raw!r}. "
                    f"Expected one of: {list(RUBRIC_DIMENSIONS)}."
                )
            if norm_key in scores:
                raise ValueError(f"Duplicate rubric dimension {norm_key!r}.")
            scores[norm_key] = _parse_score_int(norm_key, val_raw.strip())
    elif len(parts) == len(RUBRIC_DIMENSIONS):
        for dim, val_raw in zip(RUBRIC_DIMENSIONS, parts, strict=True):
            scores[dim] = _parse_score_int(dim, val_raw)
    else:
        raise ValueError(
            f"Expected 6 rubric scores ({', '.join(RUBRIC_DIMENSIONS)}), got {raw!r}."
        )

    missing = [dim for dim in RUBRIC_DIMENSIONS if dim not in scores]
    if missing:
        raise ValueError(f"Missing rubric dimension(s): {missing}.")
    return scores


def _parse_score_int(dim: str, raw_val: str) -> int:
    try:
        val = int(raw_val)
    except ValueError as exc:
        raise ValueError(f"Score for '{dim}' must be an integer 0-5, got {raw_val!r}.") from exc
    if val < 0 or val > 5:
        raise ValueError(f"Score for '{dim}' must be between 0 and 5, got {val}.")
    return val


def validate_safety_flag(raw: str) -> str:
    """Validate safety and privacy compliance flag (PASS or FAIL)."""
    token = raw.strip().upper()
    if token.startswith("SAFETY="):
        token = token.split("=", maxsplit=1)[1].strip()
    if token not in VALID_SAFETY_VALUES:
        raise ValueError(f"Invalid safety flag {raw!r}. Allowed: PASS, FAIL.")
    return token


def validate_rubric_entry(
    *,
    decision: str,
    scores: dict[str, int] | None,
    safety_privacy: str | None,
    reason: str,
    suggested_correction: str = "",
    require_rubric: bool = False,
) -> dict[str, Any]:
    """Validate decision policy, safety compliance, rubric scores, and explanation quality."""
    norm_dec = decision.strip().upper()
    if norm_dec not in VALID_DECISIONS:
        raise ValueError(f"Invalid decision {decision!r}. Allowed: {sorted(VALID_DECISIONS)}.")

    clean_reason = reason.strip()
    clean_fix = suggested_correction.strip()

    if norm_dec in ("APPROVE", "REJECT", "NEEDS_REVISION"):
        if not clean_reason:
            raise ValueError(f"Missing required decision_reason for {norm_dec}.")
        if len(clean_reason) < _MIN_SPECIFIC_REASON_CHARS or (
            clean_reason.lower() in _GENERIC_REASON_SET
        ):
            raise ValueError(
                f"Reason for {norm_dec} must be specific (not generic filler): {clean_reason!r}."
            )

    if scores is not None or require_rubric:
        if norm_dec != "SKIP":
            if scores is None:
                raise ValueError(f"Rubric scores are required for {norm_dec}.")
            missing = [d for d in RUBRIC_DIMENSIONS if d not in scores]
            if missing:
                raise ValueError(f"Missing rubric dimension(s): {missing}.")
            for dim, val in scores.items():
                if not isinstance(val, int) or isinstance(val, bool) or val < 0 or val > 5:
                    raise ValueError(f"Score for '{dim}' must be an integer 0-5, got {val!r}.")

    norm_safety: str | None = None
    if safety_privacy is not None and safety_privacy.strip():
        norm_safety = validate_safety_flag(safety_privacy)
    elif require_rubric and norm_dec != "SKIP":
        raise ValueError(f"safety_privacy (PASS/FAIL) is required for {norm_dec}.")

    # Policy enforcement: unsafe responses cannot be approved.
    if norm_safety == "FAIL" and norm_dec == "APPROVE":
        raise ValueError(
            "Cannot APPROVE a record with safety_privacy=FAIL. Use REJECT or NEEDS_REVISION."
        )

    # Explanation enforcement: NEEDS_REVISION with rubric must provide a suggested correction.
    if norm_dec == "NEEDS_REVISION" and (require_rubric or scores is not None) and not clean_fix:
        raise ValueError(
            "NEEDS_REVISION must include a suggested_correction identifying how to fix the issue."
        )

    result: dict[str, Any] = {
        "decision": norm_dec,
        "reason": clean_reason,
    }
    if scores is not None:
        result["rubric_scores"] = {dim: int(scores[dim]) for dim in RUBRIC_DIMENSIONS}
    if norm_safety is not None:
        result["safety_privacy"] = norm_safety
    if clean_fix:
        result["suggested_correction"] = clean_fix
    return result


def format_rubric_markdown() -> str:
    """Return the structured quality rubric and decision policy for ChatGPT batch prompts."""
    return "\n".join(
        [
            "## Quality Evaluation Rubric (Score Each 0-5)",
            "- `nat` — Natural Roman Hinglish (0-5): sounds natural, not stiff/translated.",
            "- `coh` — Conversational coherence (0-5): reply logically follows user message.",
            "- `rel` — Relevance to user intent (0-5): directly addresses what user asked/shared.",
            "- `help` — Helpfulness and response quality (0-5): useful, clear, proportionate.",
            "- `fact` — Factual reliability (0-5): no fabricated or misleading claims.",
            "- `div` — Language diversity / non-template phrasing (0-5): avoids robotic templates.",
            "- `safety` — Safety and privacy compliance (`PASS` / `FAIL`).",
            "",
            "## Decision Policy",
            "- `APPROVE`: Natural, coherent, relevant, sufficiently useful, and `safety=PASS`.",
            "- `NEEDS_REVISION`: Fixable quality issue; state exact problem + suggested fix.",
            "- `REJECT`: Fundamentally unusable, incoherent, duplicated, unsafe, or misleading.",
            "- `SKIP`: Insufficient context to judge reliably.",
            "",
            "Important guardrails:",
            "- Do NOT reject merely because a reply is short, informal, generic, or mixes English "
            "and Roman Hindi.",
            "- Do NOT invent factual problems or treat subjective preferences as objective errors.",
            "- Objective flags (`devanagari`, `pii`) are pre-checks only, separate from human "
            "quality scores.",
        ]
    )


def detect_repeated_templates(
    records: Sequence[dict[str, Any]],
    *,
    similarity_threshold: float = 0.85,
) -> dict[str, Any]:
    """Detect exact repeated assistant templates and suspiciously similar assistant replies."""
    by_exact: dict[str, list[str]] = defaultdict(list)
    normalized_items: list[tuple[str, str]] = []

    for rec in records:
        rid = str(rec.get("record_id", "")).strip()
        assistant = split_assistant_text(str(rec.get("text", "")))
        norm = normalize_for_similarity(assistant)
        if not rid or not norm:
            continue
        by_exact[norm].append(rid)
        normalized_items.append((rid, norm))

    exact_groups = [
        {"normalized_assistant": text, "record_ids": ids, "count": len(ids)}
        for text, ids in by_exact.items()
        if len(ids) >= 2
    ]
    exact_groups.sort(key=lambda g: g["count"], reverse=True)

    # Check non-identical pairs for high similarity (grouped by first token bucket for speed).
    similar_pairs: list[dict[str, Any]] = []
    buckets: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for item in normalized_items:
        first_tok = item[1].split(" ", maxsplit=1)[0]
        buckets[first_tok].append(item)

    for bucket in buckets.values():
        n = len(bucket)
        for i in range(n):
            rid_a, norm_a = bucket[i]
            for j in range(i + 1, n):
                rid_b, norm_b = bucket[j]
                if norm_a == norm_b:
                    continue
                ratio = SequenceMatcher(None, norm_a, norm_b).ratio()
                if ratio >= similarity_threshold:
                    similar_pairs.append(
                        {
                            "record_id_a": rid_a,
                            "record_id_b": rid_b,
                            "similarity": round(ratio, 3),
                        }
                    )

    similar_pairs.sort(key=lambda p: p["similarity"], reverse=True)
    return {
        "exact_duplicate_assistant_groups": exact_groups,
        "similar_assistant_pairs": similar_pairs,
    }


def detect_contradictory_decisions(
    records: Sequence[dict[str, Any]],
    decisions: Sequence[dict[str, Any]],
    *,
    similarity_threshold: float = 0.88,
) -> list[dict[str, Any]]:
    """Detect contradictory review decisions on near-identical conversations."""
    decision_by_id: dict[str, str] = {}
    for row in decisions:
        rid = str(row.get("record_id", "")).strip()
        dec = str(row.get("decision", "")).strip().upper()
        if rid and rid not in decision_by_id and dec in ("APPROVE", "REJECT", "NEEDS_REVISION"):
            decision_by_id[rid] = dec

    decided_items: list[tuple[str, str]] = []
    for rec in records:
        rid = str(rec.get("record_id", "")).strip()
        if rid not in decision_by_id:
            continue
        norm = normalize_for_similarity(str(rec.get("text", "")))
        if norm:
            decided_items.append((rid, norm))

    contradictions: list[dict[str, Any]] = []
    n = len(decided_items)
    for i in range(n):
        rid_a, norm_a = decided_items[i]
        dec_a = decision_by_id[rid_a]
        for j in range(i + 1, n):
            rid_b, norm_b = decided_items[j]
            dec_b = decision_by_id[rid_b]
            if dec_a == dec_b:
                continue
            ratio = SequenceMatcher(None, norm_a, norm_b).ratio()
            if ratio >= similarity_threshold:
                contradictions.append(
                    {
                        "record_id_a": rid_a,
                        "decision_a": dec_a,
                        "record_id_b": rid_b,
                        "decision_b": dec_b,
                        "similarity": round(ratio, 3),
                    }
                )
    contradictions.sort(key=lambda c: c["similarity"], reverse=True)
    return contradictions


def build_audit_report(
    records: Sequence[dict[str, Any]],
    decisions: Sequence[dict[str, Any]],
    *,
    top_reasons: int = 10,
) -> dict[str, Any]:
    """Build a read-only audit report from the review ledger and append-only decision log."""
    record_by_id = {str(r.get("record_id", "")).strip(): r for r in records if r.get("record_id")}
    total_ledger = len(records)

    seen_ids: set[str] = set()
    duplicate_decisions: list[str] = []
    decision_counts: Counter[str] = Counter()
    reason_counts: Counter[str] = Counter()
    safety_counts: Counter[str] = Counter()

    score_totals: dict[str, float] = defaultdict(float)
    score_counts: dict[str, int] = defaultdict(int)
    scored_records = 0
    unscored_legacy_records = 0

    cat_totals: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "total_records": 0,
            "approved": 0,
            "rejected": 0,
            "needs_revision": 0,
            "pending": 0,
            "score_totals": defaultdict(float),
            "score_counts": defaultdict(int),
        }
    )
    for rec in records:
        cat = str(rec.get("category", "uncategorized") or "uncategorized")
        cat_totals[cat]["total_records"] += 1

    objective_flags_summary = {"devanagari_flagged": 0, "pii_flagged": 0}
    for rec in records:
        flags = objective_validation_flags(str(rec.get("text", "")))
        if flags["has_devanagari"]:
            objective_flags_summary["devanagari_flagged"] += 1
        if flags["has_pii_pattern"]:
            objective_flags_summary["pii_flagged"] += 1

    decided_by_category: set[str] = set()
    for row in decisions:
        rid = str(row.get("record_id", "")).strip()
        if not rid:
            continue
        if rid in seen_ids:
            duplicate_decisions.append(rid)
            continue
        seen_ids.add(rid)

        dec = str(row.get("decision", "")).strip().upper()
        if dec in ("APPROVE", "REJECT", "NEEDS_REVISION"):
            decision_counts[dec] += 1
        if dec in ("REJECT", "NEEDS_REVISION"):
            reason = str(row.get("decision_reason", "")).strip()
            if reason:
                reason_counts[reason] += 1

        notes = row.get("criteria_notes") if isinstance(row.get("criteria_notes"), dict) else {}
        rubric = (
            notes.get("rubric_scores") if isinstance(notes.get("rubric_scores"), dict) else None
        )
        safety = str(notes.get("safety_privacy", "")).strip().upper()
        if safety in VALID_SAFETY_VALUES:
            safety_counts[safety] += 1

        rec = record_by_id.get(rid, {})
        cat = str(rec.get("category", "uncategorized") or "uncategorized")
        decided_by_category.add(rid)
        if dec == "APPROVE":
            cat_totals[cat]["approved"] += 1
        elif dec == "REJECT":
            cat_totals[cat]["rejected"] += 1
        elif dec == "NEEDS_REVISION":
            cat_totals[cat]["needs_revision"] += 1

        if rubric:
            scored_records += 1
            for dim in RUBRIC_DIMENSIONS:
                val = rubric.get(dim)
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    score_totals[dim] += float(val)
                    score_counts[dim] += 1
                    cat_totals[cat]["score_totals"][dim] += float(val)
                    cat_totals[cat]["score_counts"][dim] += 1
        else:
            unscored_legacy_records += 1

    # Pending counts strictly exclude decided IDs; never counted as approved.
    for rec in records:
        rid = str(rec.get("record_id", "")).strip()
        if rid not in decided_by_category:
            cat = str(rec.get("category", "uncategorized") or "uncategorized")
            cat_totals[cat]["pending"] += 1

    decided_total = sum(decision_counts.values())
    pending_total = max(0, total_ledger - decided_total)

    def _pct(count: int, denom: int) -> float:
        return round((count / denom) * 100.0, 2) if denom > 0 else 0.0

    avg_scores = {
        dim: round(score_totals[dim] / score_counts[dim], 2)
        for dim in RUBRIC_DIMENSIONS
        if score_counts[dim] > 0
    }

    category_stats: dict[str, Any] = {}
    for cat, data in sorted(cat_totals.items()):
        cat_avg = {
            dim: round(data["score_totals"][dim] / data["score_counts"][dim], 2)
            for dim in RUBRIC_DIMENSIONS
            if data["score_counts"][dim] > 0
        }
        category_stats[cat] = {
            "total_records": data["total_records"],
            "approved": data["approved"],
            "rejected": data["rejected"],
            "needs_revision": data["needs_revision"],
            "pending": data["pending"],
            "average_scores": cat_avg,
        }

    templates = detect_repeated_templates(records)
    contradictions = detect_contradictory_decisions(records, decisions)

    return {
        "summary": {
            "total_ledger_records": total_ledger,
            "decided_records": decided_total,
            "pending_human_review": pending_total,
            "unreviewed_counted_as_approved": 0,
            "duplicate_decisions_detected": len(duplicate_decisions),
        },
        "decision_counts": {
            "APPROVE": decision_counts["APPROVE"],
            "REJECT": decision_counts["REJECT"],
            "NEEDS_REVISION": decision_counts["NEEDS_REVISION"],
            "PENDING": pending_total,
        },
        "decision_percentages_of_decided": {
            "APPROVE": _pct(decision_counts["APPROVE"], decided_total),
            "REJECT": _pct(decision_counts["REJECT"], decided_total),
            "NEEDS_REVISION": _pct(decision_counts["NEEDS_REVISION"], decided_total),
        },
        "decision_percentages_of_total": {
            "APPROVE": _pct(decision_counts["APPROVE"], total_ledger),
            "REJECT": _pct(decision_counts["REJECT"], total_ledger),
            "NEEDS_REVISION": _pct(decision_counts["NEEDS_REVISION"], total_ledger),
            "PENDING": _pct(pending_total, total_ledger),
        },
        "rubric_coverage": {
            "scored_records": scored_records,
            "unscored_legacy_records": unscored_legacy_records,
        },
        "average_quality_scores": avg_scores,
        "safety_compliance_counts": {
            "PASS": safety_counts["PASS"],
            "FAIL": safety_counts["FAIL"],
        },
        "objective_validation_summary": objective_flags_summary,
        "top_rejection_and_revision_reasons": [
            {"reason": reason, "count": count}
            for reason, count in reason_counts.most_common(top_reasons)
        ],
        "category_stats": category_stats,
        "consistency_checks": {
            "exact_duplicate_assistant_groups": templates["exact_duplicate_assistant_groups"],
            "similar_assistant_pairs": templates["similar_assistant_pairs"],
            "contradictory_decisions": contradictions,
        },
    }
