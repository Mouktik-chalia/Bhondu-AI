"""Unified bilingual dataset preparation, quarantine and deterministic splitting."""
# ruff: noqa
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

from .first_party import normalize_text, validate_record
from .operations import eligible

PII = (re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b"), re.compile(r"\b(?:\+?\d[\d -]{8,}\d)\b"), re.compile(r"\b\d{12}\b"))
TYPES = {"text", "instruction_response", "conversation", "context_qa", "summarization", "reasoning"}


def inspect_record(record: dict[str, Any]) -> list[str]:
    errors = validate_record(record)
    if record.get("record_type", "text") not in TYPES: errors.append("invalid record_type")
    content = record.get("content", "")
    text = str(content) if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
    if not text.strip(): errors.append("empty content")
    if any(pattern.search(text) for pattern in PII): errors.append("possible PII; manual review required")
    if text.count(" ") > max(20, len(text) * 0.6): errors.append("excessive whitespace")
    if len(text) > 20 and len(set(text)) <= 3: errors.append("repetitive content")
    if unicodedata.normalize("NFC", text) != text: errors.append("non-normalized Unicode")
    if record.get("authorship", {}).get("third_party_material") is True: errors.append("third-party material review required")
    return errors


def content_hash(record: dict[str, Any]) -> str:
    return hashlib.sha256(normalize_text(json.dumps(record.get("content", ""), ensure_ascii=False, sort_keys=True)).encode()).hexdigest()


def prepare(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    accepted, quarantined, seen = [], [], set(); reasons = Counter()
    for record in records:
        item = dict(record); digest = content_hash(item); item.setdefault("duplicate", {})["normalized_sha256"] = digest
        errors = inspect_record(item)
        if digest in seen: errors.append("exact or normalized duplicate")
        seen.add(digest); item["quality_flags"] = errors
        (quarantined if errors else accepted).append(item)
        for reason in errors: reasons[reason] += 1
    return accepted, quarantined, {"input": len(records), "accepted_for_review": len(accepted), "quarantined": len(quarantined), "reasons": dict(reasons)}


def split_records(records: list[dict[str, Any]], seed: int = 42, ratios: tuple[float, float, float] = (0.8, 0.1, 0.1)) -> dict[str, list[dict[str, Any]]]:
    import random
    if abs(sum(ratios) - 1) > 1e-6: raise ValueError("split ratios must sum to 1")
    groups: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        key = str(record.get("conversation_id") or record.get("contributor_id") or record.get("author", {}).get("contributor_id") or record["record_id"])
        groups.setdefault(key, []).append(record)
    keys = list(groups); random.Random(seed).shuffle(keys); total = len(records); output = {"train": [], "validation": [], "test": []}; counts = [0, 0, 0]
    for key in keys:
        target = min(range(3), key=lambda i: counts[i] / max(total * ratios[i], 1e-9)); output[tuple(output)[target]].extend(groups[key]); counts[target] += len(groups[key])
    return output


def export_eligible(records: list[dict[str, Any]], destination: Path, record_type: str | None = None) -> int:
    chosen = [r for r in records if eligible(r) and not inspect_record(r) and (record_type is None or r.get("record_type", "text") == record_type)]
    chosen.sort(key=lambda r: r["record_id"]); destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in chosen), encoding="utf-8")
    return len(chosen)
