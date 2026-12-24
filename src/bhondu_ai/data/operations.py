"""Local-first contributor, review, audit and export operations."""
# ruff: noqa
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REVIEW_STATES = {"PENDING", "APPROVED", "NEEDS_REVISION", "REJECTED", "RIGHTS_REVIEW_REQUIRED"}
TRANSITIONS = {"PENDING": REVIEW_STATES - {"PENDING"}, "NEEDS_REVISION": REVIEW_STATES - {"NEEDS_REVISION"}, "RIGHTS_REVIEW_REQUIRED": {"PENDING", "REJECTED"}, "APPROVED": {"NEEDS_REVISION", "REJECTED"}, "REJECTED": {"PENDING"}}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def append_audit(path: Path, event: str, actor: str, record_id: str | None = None, details: dict[str, Any] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"event_id": hashlib.sha256(f"{utc_now()}:{event}:{actor}:{record_id}".encode()).hexdigest(), "timestamp": utc_now(), "event": event, "actor": actor, "record_id": record_id, "details": details or {}}
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def register_contributor(registry: Path, contributor: dict[str, Any], audit: Path, actor: str) -> None:
    required = {"contributor_id", "consent_status", "consent_reference", "agreement_version", "permitted_rights"}
    if required - contributor.keys():
        raise ValueError(f"Missing contributor fields: {sorted(required - contributor.keys())}")
    rows = load_jsonl(registry)
    if any(row["contributor_id"] == contributor["contributor_id"] for row in rows):
        raise ValueError("Contributor ID already exists")
    contributor = dict(contributor); contributor.setdefault("created_at", utc_now()); contributor.setdefault("contribution_count", 0); contributor.setdefault("word_count", 0)
    append_jsonl(registry, contributor); append_audit(audit, "contributor_registered", actor, details={"contributor_id": contributor["contributor_id"]})


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists(): return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle: handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def review_record(record: dict[str, Any], reviewer: str, status: str, scores: dict[str, int], comment: str, audit: Path) -> dict[str, Any]:
    old = record.setdefault("review", {}).get("status", "PENDING")
    if status not in REVIEW_STATES or status not in TRANSITIONS.get(old, set()): raise ValueError(f"Invalid review transition {old}->{status}")
    if not reviewer or not comment: raise ValueError("Reviewer identity and comment are required")
    if status == "APPROVED" and (record.get("rights", {}).get("verified") is not True or record.get("consent", {}).get("reference") is None): raise ValueError("Approval requires verified rights and consent")
    history = record["review"].setdefault("history", [])
    history.append({"reviewer": reviewer, "timestamp": utc_now(), "from": old, "to": status, "scores": scores, "comment": comment})
    record["review"].update({"status": status, "reviewer": reviewer, "reviewed_at": history[-1]["timestamp"], "scores": scores, "comment": comment})
    append_audit(audit, "review_decision", reviewer, record.get("record_id"), {"from": old, "to": status})
    return record


def eligible(record: dict[str, Any]) -> bool:
    return record.get("review", {}).get("status") == "APPROVED" and record.get("rights", {}).get("verified") is True and record.get("consent", {}).get("status", "active") == "active"


def export_records(records: list[dict[str, Any]], destination: Path, audit: Path, actor: str, language: str | None = None) -> int:
    selected = [r for r in records if eligible(r) and (language is None or r.get("language") == language)]
    selected.sort(key=lambda r: r["record_id"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in selected), encoding="utf-8")
    append_audit(audit, "dataset_exported", actor, details={"path": str(destination), "records": len(selected), "language": language})
    return len(selected)


def progress(records: list[dict[str, Any]], target_words: int = 50000) -> dict[str, Any]:
    counts = {"submitted": len(records), "approved": 0, "quarantined": 0, "rejected": 0, "pending": 0, "approved_words": 0, "languages": {"english": 0, "roman_hinglish": 0, "mixed": 0}}
    for record in records:
        status = record.get("review", {}).get("status", "PENDING")
        counts[status.lower() if status.lower() in {"approved", "rejected", "pending"} else "quarantined"] += 1
        if eligible(record):
            words = len(str(record.get("content", "")).split()); counts["approved_words"] += words; counts["languages"][record.get("language", "mixed")] += words
    counts["contributors"] = len({r.get("author", {}).get("contributor_id") for r in records})
    counts["target_words"] = target_words; counts["target_completion"] = counts["approved_words"] / target_words if target_words else 0
    return counts
