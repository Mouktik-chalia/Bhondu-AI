"""Validation and deterministic intake for first-party authored records."""
# ruff: noqa
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

STATUSES = {"PENDING", "APPROVED", "NEEDS_REVISION", "REJECTED", "RIGHTS_REVIEW_REQUIRED"}
LANGUAGES = {"english", "roman_hinglish", "mixed"}


def normalize_text(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def validate_record(record: dict[str, Any], require_approved: bool = False) -> list[str]:
    required = {"record_id", "content", "language", "author", "authorship", "created_at", "provenance", "consent", "rights", "review", "quality", "duplicate"}
    errors = [f"missing:{k}" for k in sorted(required - record.keys())]
    if errors:
        return errors
    if not isinstance(record["content"], (str, list)) or not record["content"]:
        errors.append("content must be non-empty string or conversation list")
    if record["language"] not in LANGUAGES:
        errors.append("invalid language")
    consent, rights, review = record["consent"], record["rights"], record["review"]
    if not isinstance(consent, dict) or not consent.get("reference"):
        errors.append("missing consent reference")
    if not isinstance(rights, dict) or rights.get("commercial_training") is not True:
        errors.append("commercial training permission is not verified")
    if not isinstance(review, dict) or review.get("status") not in STATUSES:
        errors.append("invalid review status")
    if require_approved and (errors or review.get("status") != "APPROVED" or rights.get("verified") is not True):
        errors.append("record is not training-eligible")
    return errors


def import_records(incoming: Path, approved: Path, quarantined: Path) -> dict[str, int]:
    approved.mkdir(parents=True, exist_ok=True); quarantined.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set(); counts = {"imported": 0, "approved": 0, "quarantined": 0, "duplicates": 0}
    for source in sorted(incoming.glob("*.jsonl")):
        approved_file = approved / source.name
        quarantined_file = quarantined / source.name
        approved_file.write_text("", encoding="utf-8")
        quarantined_file.write_text("", encoding="utf-8")
        for line in source.read_text(encoding="utf-8").splitlines():
            if not line.strip(): continue
            counts["imported"] += 1
            try: record = json.loads(line)
            except json.JSONDecodeError: record = {"record_id": f"malformed-{counts['imported']}", "content": line}
            key = hashlib.sha256(normalize_text(str(record.get("content", ""))).encode()).hexdigest()
            if key in seen: counts["duplicates"] += 1; errors = ["duplicate content"]
            else: seen.add(key); errors = validate_record(record)
            target = approved if not errors and record["review"]["status"] == "APPROVED" and record["rights"].get("verified") is True else quarantined
            record.setdefault("duplicate", {})["normalized_sha256"] = key
            record.setdefault("intake", {})["errors"] = errors
            target_file = approved_file if target == approved else quarantined_file
            with target_file.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            counts["approved" if target == approved else "quarantined"] += 1
    return counts
