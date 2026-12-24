"""Practical, resumable CLI workflow for human review of Phase 38 Hinglish records.

Features:
  - Filtering by category, keyword search, and status (pending/reviewed/all)
  - Pagination (``--page``, ``--page-size``)
  - Objective pre-checks displayed separately from subjective human judgment
  - Append-only immutable decision log (``data/reviews/phase39/hinglish_decisions_log.jsonl``)
  - Duplicate prevention: refuses duplicate active decision for an already-decided record
  - Explicit decisions ONLY: ``APPROVE``, ``REJECT``, ``NEEDS_REVISION``
  - Requires ``reviewer_id``, ISO ``decision_date``, and ``decision_reason``
  - Never automatically approves any record or modifies Phase 38 source ledgers.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hinglish_review_rubric import (  # noqa: E402
    format_rubric_markdown,
    parse_rubric_scores,
    validate_rubric_entry,
    validate_safety_flag,
)

DEFAULT_BATCH_SIZE = 30
MIN_BATCH_SIZE = 1
DEFAULT_BATCHES_DIR = Path("data/reviews/batches")
VALID_PHASE39_DECISIONS: frozenset[str] = frozenset({"APPROVE", "REJECT", "NEEDS_REVISION"})
VALID_IMPORT_DECISIONS: frozenset[str] = frozenset({"APPROVE", "REJECT", "NEEDS_REVISION", "SKIP"})
KEY_TO_ACTION: dict[str, str] = {
    "A": "APPROVE",
    "R": "REJECT",
    "N": "NEEDS_REVISION",
    "S": "SKIP",
    "Q": "QUIT",
}
DEFAULT_REASONS: dict[str, str] = {
    "APPROVE": "Natural, coherent Roman Hinglish verified by reviewer.",
    "REJECT": "Quality, naturalness, or policy issue noted during batch review.",
    "NEEDS_REVISION": "Minor phrasing or coherence revision needed.",
}
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_decided_ids(decisions_log: Path) -> set[str]:
    return {str(row.get("record_id", "")) for row in _read_jsonl(decisions_log)}


def load_cumulative_stats(decisions_log: Path, total_ledger: int) -> dict[str, int]:
    """Compute cumulative approval statistics from the append-only decisions log."""
    counts = {"APPROVE": 0, "REJECT": 0, "NEEDS_REVISION": 0}
    seen: set[str] = set()
    for row in _read_jsonl(decisions_log):
        rid = str(row.get("record_id", ""))
        if rid in seen:
            continue
        seen.add(rid)
        dec = str(row.get("decision", "")).upper()
        if dec in counts:
            counts[dec] += 1
    decided = len(seen)
    return {
        "total_ledger": total_ledger,
        "decided": decided,
        "approved": counts["APPROVE"],
        "rejected": counts["REJECT"],
        "needs_revision": counts["NEEDS_REVISION"],
        "pending": max(0, total_ledger - decided),
    }


def parse_keyboard_decision(raw_key: str) -> str:
    """Map keyboard shortcut (A/R/N/S/Q) or full word to a normalized action."""
    token = raw_key.strip().upper()
    if token in KEY_TO_ACTION:
        return KEY_TO_ACTION[token]
    if token in ("APPROVE", "REJECT", "NEEDS_REVISION", "SKIP", "QUIT"):
        return token
    raise ValueError(
        f"Invalid key {raw_key!r}. Use A=APPROVE, R=REJECT, N=NEEDS_REVISION, S=SKIP, Q=QUIT."
    )


def commit_batch(
    *,
    decisions_log: Path,
    staged: Sequence[dict[str, Any]],
    reviewer_id: str,
    decision_date: str,
) -> dict[str, Any]:
    """Commit staged non-skipped decisions to the immutable append-only log."""
    saved = 0
    skipped = 0
    duplicates = 0
    for item in staged:
        action = str(item.get("action", "")).upper()
        if action == "SKIP":
            skipped += 1
            continue
        reason = str(item.get("reason") or DEFAULT_REASONS.get(action, "")).strip()
        notes = item.get("criteria_notes")
        try:
            record_decision(
                decisions_log=decisions_log,
                record_id=str(item["record_id"]),
                decision=action,
                reviewer_id=reviewer_id,
                decision_date=decision_date,
                decision_reason=reason,
                word_count=int(item.get("word_count", 0)),
                criteria_notes=notes if isinstance(notes, dict) else None,
            )
            saved += 1
        except FileExistsError:
            duplicates += 1
    return {"saved": saved, "skipped": skipped, "duplicates_prevented": duplicates}


def validate_batch_size(batch_size: int) -> int:
    """Validate that batch_size is a positive integer (>= 1)."""
    if batch_size < MIN_BATCH_SIZE:
        raise ValueError(f"batch_size must be >= {MIN_BATCH_SIZE}, got {batch_size}.")
    return batch_size


def split_conversation(text: str) -> tuple[str, str]:
    """Split a ledger conversation string into (user_message, assistant_response)."""
    match = re.match(r"^\s*User:\s*(.*?)\r?\nAssistant:\s*(.*)\s*$", text, flags=re.DOTALL)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return text.strip(), ""


def _next_batch_number(batches_dir: Path) -> int:
    max_num = 0
    if batches_dir.is_dir():
        for path in batches_dir.glob("hinglish_batch_*.json"):
            match = re.match(r"^hinglish_batch_(\d+)$", path.stem)
            if match:
                max_num = max(max_num, int(match.group(1)))
    return max_num + 1


def format_batch_for_chatgpt(
    batch: Sequence[dict[str, Any]],
    *,
    batch_id: str,
    stats: dict[str, int] | None = None,
) -> str:
    """Render a batch of pending Hinglish conversations ready to paste into ChatGPT."""
    lines: list[str] = [
        f"# Hinglish Human-Review Batch: {batch_id}",
        "",
        f"Records in this batch: **{len(batch)}**",
    ]
    if stats is not None:
        lines.append(
            f"Cumulative progress before batch: approved={stats['approved']} | "
            f"rejected={stats['rejected']} | needs_revision={stats['needs_revision']} | "
            f"pending={stats['pending']} | total={stats['total_ledger']}"
        )
    lines.extend(
        [
            "",
            format_rubric_markdown(),
            "",
            "## Output Format",
            "Return **one line per record** using this exact pipe-delimited format:",
            "```text",
            "RECORD_ID | DECISION | nat=X,coh=X,rel=X,help=X,fact=X,div=X | PASS | "
            "SPECIFIC_REASON | SUGGESTED_FIX",
            "```",
            "- Use the **exact** `record_id` shown below. Do not invent or omit IDs.",
            "- Replace `X` with integers `0` to `5` and `PASS` with `PASS` or `FAIL`.",
            "- For `NEEDS_REVISION`, `SUGGESTED_FIX` is required; otherwise leave it empty.",
            "- For `SKIP`, you may write `RECORD_ID | SKIP | REASON`.",
            "- Final decisions are confirmed and committed by the human reviewer.",
            "",
            "---",
            "",
        ]
    )
    for idx, rec in enumerate(batch, start=1):
        rid = str(rec.get("record_id", ""))
        cat = str(rec.get("category", ""))
        wc = int(rec.get("word_count", 0))
        text = str(rec.get("text", ""))
        checks = objective_checks(text)
        user_msg, assistant_msg = split_conversation(text)
        dev_flag = "YES" if checks["has_devanagari"] else "NO"
        pii_flag = "YES" if checks["has_pii_pattern"] else "NO"
        lines.append(f"### {idx:02d}. `{rid}`")
        lines.append(
            f"- Category: `{cat}` | Words: `{wc}` | "
            f"Flags: `devanagari={dev_flag}, pii={pii_flag}`"
        )
        lines.append(f"- User: {user_msg}")
        lines.append(f"- Assistant: {assistant_msg}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def export_batch(
    records: Sequence[dict[str, Any]],
    *,
    decided_ids: set[str],
    batches_dir: Path = DEFAULT_BATCHES_DIR,
    batch_size: int = DEFAULT_BATCH_SIZE,
    category: str | None = None,
    search: str | None = None,
    stats: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Export the next batch of pending Hinglish conversations to Markdown + manifest JSON."""
    size = validate_batch_size(batch_size)
    pending = filter_records(
        records,
        decided_ids=decided_ids,
        category=category,
        search=search,
        status="pending",
    )
    batch = list(pending[:size])
    if not batch:
        return {
            "batch_id": None,
            "records": [],
            "markdown_path": None,
            "manifest_path": None,
            "latest_manifest_path": None,
            "prompt": "",
            "matching_pending": 0,
        }

    batches_dir.mkdir(parents=True, exist_ok=True)
    batch_num = _next_batch_number(batches_dir)
    batch_id = f"hinglish_batch_{batch_num:03d}"
    markdown_path = batches_dir / f"{batch_id}.md"
    manifest_path = batches_dir / f"{batch_id}.json"
    latest_manifest_path = batches_dir / "latest_batch.json"

    prompt = format_batch_for_chatgpt(batch, batch_id=batch_id, stats=stats)
    markdown_path.write_text(prompt, encoding="utf-8", newline="\n")

    manifest_records: list[dict[str, Any]] = []
    for rec in batch:
        text = str(rec.get("text", ""))
        manifest_records.append(
            {
                "record_id": str(rec.get("record_id", "")),
                "category": str(rec.get("category", "")),
                "word_count": int(rec.get("word_count", 0)),
                "objective_checks": objective_checks(text),
            }
        )

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "batch_id": batch_id,
        "created_at": datetime.now(UTC).isoformat(),
        "batch_size_requested": size,
        "record_count": len(manifest_records),
        "category_filter": category,
        "search_filter": search,
        "markdown_file": str(markdown_path),
        "manifest_file": str(manifest_path),
        "records": manifest_records,
    }
    manifest_json = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    manifest_path.write_text(manifest_json, encoding="utf-8", newline="\n")
    latest_manifest_path.write_text(manifest_json, encoding="utf-8", newline="\n")

    return {
        "batch_id": batch_id,
        "records": batch,
        "markdown_path": markdown_path,
        "manifest_path": manifest_path,
        "latest_manifest_path": latest_manifest_path,
        "prompt": prompt,
        "matching_pending": len(pending),
    }


def load_batch_manifest(manifest_path: Path) -> dict[str, Any]:
    """Load and validate an exported batch manifest JSON file."""
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"Batch manifest not found: {manifest_path}. Export a batch first."
        )
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid batch manifest JSON in {manifest_path}: {exc}") from exc
    if not isinstance(data, dict) or not data.get("batch_id") or not isinstance(
        data.get("records"), list
    ):
        raise ValueError(
            f"Batch manifest {manifest_path} is missing required 'batch_id' or 'records' fields."
        )
    return data


def parse_chatgpt_decisions(raw_text: str) -> list[dict[str, Any]]:
    """Parse ChatGPT decision lines in either rubric (5-6 col) or legacy (2-3 col) pipe format.

    Supported formats:
    - Rubric: ``RECORD_ID | DECISION | nat=4,coh=5,... | PASS | REASON | SUGGESTED_FIX``
    - Legacy: ``RECORD_ID | DECISION | REASON`` (or ``RECORD_ID | SKIP``)
    """
    parsed: list[dict[str, Any]] = []
    errors: list[str] = []
    for line_no, raw_line in enumerate(raw_text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split("|")]
        if len(parts) < 2 or len(parts) > 6 or len(parts) == 4:
            errors.append(
                f"line {line_no}: expected 'RECORD_ID | DECISION | REASON' or "
                "'RECORD_ID | DECISION | SCORES | SAFETY | REASON | FIX', "
                f"got {line!r}"
            )
            continue

        record_id = parts[0]
        decision = parts[1].upper()
        if len(parts) <= 3:
            reason = parts[2] if len(parts) == 3 else ""
            parsed.append(
                {
                    "record_id": record_id,
                    "decision": decision,
                    "reason": reason,
                    "rubric_scores": None,
                    "safety_privacy": None,
                    "suggested_correction": "",
                }
            )
        else:
            try:
                scores = parse_rubric_scores(parts[2])
                safety = validate_safety_flag(parts[3])
            except ValueError as exc:
                errors.append(f"line {line_no} ({record_id}): {exc}")
                continue
            reason = parts[4]
            suggested_fix = parts[5] if len(parts) == 6 else ""
            if suggested_fix in ("-", "N/A", "n/a", "none", "None"):
                suggested_fix = ""
            parsed.append(
                {
                    "record_id": record_id,
                    "decision": decision,
                    "reason": reason,
                    "rubric_scores": scores,
                    "safety_privacy": safety,
                    "suggested_correction": suggested_fix,
                }
            )
    if errors:
        raise ValueError("Failed to parse decision input:\n- " + "\n- ".join(errors))
    return parsed


def validate_imported_decisions(
    parsed: Sequence[dict[str, Any]],
    *,
    manifest: dict[str, Any],
    decided_ids: set[str],
    reviewer_id: str,
    decision_date: str,
    require_rubric: bool = False,
) -> list[dict[str, Any]]:
    """Strictly validate imported ChatGPT decisions against the currently exported batch."""
    rid_reviewer = reviewer_id.strip()
    ddate = decision_date.strip()
    if not rid_reviewer:
        raise ValueError("reviewer_id is required.")
    if not _ISO_DATE_RE.match(ddate):
        raise ValueError(f"decision_date must be ISO YYYY-MM-DD, got {ddate!r}.")
    if not parsed:
        raise ValueError("No decisions submitted. Nothing to stage or commit.")

    batch_id = str(manifest["batch_id"])
    batch_file = str(manifest.get("markdown_file", ""))
    manifest_by_id: dict[str, dict[str, Any]] = {}
    for entry in manifest["records"]:
        eid = str(entry.get("record_id", "")).strip()
        if eid:
            manifest_by_id[eid] = entry

    errors: list[str] = []
    seen_in_import: set[str] = set()
    staged: list[dict[str, Any]] = []

    for idx, item in enumerate(parsed, start=1):
        record_id = str(item.get("record_id", "")).strip()
        decision = str(item.get("decision", "")).strip().upper()
        reason = str(item.get("reason", "")).strip()
        rubric_scores = item.get("rubric_scores")
        safety_privacy = item.get("safety_privacy")
        suggested_correction = str(item.get("suggested_correction", "")).strip()

        if not record_id:
            errors.append(f"entry {idx}: missing record_id.")
            continue
        if record_id in seen_in_import:
            errors.append(f"entry {idx} ({record_id}): duplicate record_id in submitted batch.")
            continue
        seen_in_import.add(record_id)

        if record_id not in manifest_by_id:
            errors.append(
                f"entry {idx} ({record_id}): unknown record_id; not in batch '{batch_id}'."
            )
            continue
        if record_id in decided_ids:
            errors.append(
                f"entry {idx} ({record_id}): already has a logged decision in the append-only log."
            )
            continue
        if decision not in VALID_IMPORT_DECISIONS:
            errors.append(
                f"entry {idx} ({record_id}): invalid decision {decision!r}. "
                f"Allowed: {sorted(VALID_IMPORT_DECISIONS)}."
            )
            continue
        if decision in VALID_PHASE39_DECISIONS and not reason:
            errors.append(
                f"entry {idx} ({record_id}): missing required decision_reason for {decision}."
            )
            continue

        try:
            validated = validate_rubric_entry(
                decision=decision,
                scores=rubric_scores,
                safety_privacy=safety_privacy,
                reason=reason,
                suggested_correction=suggested_correction,
                require_rubric=require_rubric,
            )
        except ValueError as exc:
            errors.append(f"entry {idx} ({record_id}): {exc}")
            continue

        criteria_notes: dict[str, Any] = {
            "review_mode": "chatgpt_assisted_batch",
            "batch_id": batch_id,
            "batch_file": batch_file,
        }
        if "objective_checks" in manifest_by_id[record_id]:
            criteria_notes["objective_checks"] = manifest_by_id[record_id]["objective_checks"]
        if "rubric_scores" in validated:
            criteria_notes["rubric_scores"] = validated["rubric_scores"]
        if "safety_privacy" in validated:
            criteria_notes["safety_privacy"] = validated["safety_privacy"]
        if "suggested_correction" in validated:
            criteria_notes["suggested_correction"] = validated["suggested_correction"]

        staged.append(
            {
                "record_id": record_id,
                "action": validated["decision"],
                "reason": validated["reason"],
                "word_count": int(manifest_by_id[record_id].get("word_count", 0)),
                "criteria_notes": criteria_notes,
            }
        )

    if errors:
        raise ValueError("Import validation failed:\n- " + "\n- ".join(errors))
    return staged


def format_staged_summary(
    staged: Sequence[dict[str, Any]],
    *,
    batch_id: str,
    reviewer_id: str,
    decision_date: str,
    batch_record_count: int,
) -> str:
    """Format a complete staged summary for human confirmation before committing."""
    counts = {
        "APPROVE": sum(1 for x in staged if x["action"] == "APPROVE"),
        "REJECT": sum(1 for x in staged if x["action"] == "REJECT"),
        "NEEDS_REVISION": sum(1 for x in staged if x["action"] == "NEEDS_REVISION"),
        "SKIP": sum(1 for x in staged if x["action"] == "SKIP"),
    }
    unsubmitted = max(0, batch_record_count - len(staged))
    lines = [
        "=" * 72,
        f"STAGED BATCH SUMMARY | batch={batch_id}",
        f"Reviewer: {reviewer_id} | Decision Date: {decision_date}",
        (
            f"Counts: APPROVE={counts['APPROVE']} | REJECT={counts['REJECT']} | "
            f"NEEDS_REVISION={counts['NEEDS_REVISION']} | SKIP={counts['SKIP']} | "
            f"unsubmitted_pending={unsubmitted}"
        ),
        "-" * 72,
    ]
    for idx, item in enumerate(staged, start=1):
        reason_display = item["reason"] or "(skipped — remains pending)"
        notes = item.get("criteria_notes") if isinstance(item.get("criteria_notes"), dict) else {}
        extra_parts: list[str] = []
        if isinstance(notes.get("rubric_scores"), dict):
            scores = notes["rubric_scores"]
            extra_parts.append(
                "rubric="
                + ",".join(
                    [
                        f"nat={scores['natural_hinglish']}",
                        f"coh={scores['coherence']}",
                        f"rel={scores['relevance']}",
                        f"help={scores['helpfulness']}",
                        f"fact={scores['factual_reliability']}",
                        f"div={scores['language_diversity']}",
                    ]
                )
            )
        if notes.get("safety_privacy"):
            extra_parts.append(f"safety={notes['safety_privacy']}")
        extra = f" | {' '.join(extra_parts)}" if extra_parts else ""
        lines.append(
            f"[{idx:02d}] {item['record_id']} | {item['action']:14s} | "
            f"words={item['word_count']}{extra} | {reason_display}"
        )
        if notes.get("suggested_correction"):
            lines.append(f"     Suggested fix: {notes['suggested_correction']}")
    if unsubmitted:
        lines.append("-" * 72)
        lines.append(
            f"Note: {unsubmitted} record(s) from '{batch_id}' were not submitted and "
            "will remain pending (never auto-approved)."
        )
    lines.append("=" * 72)
    return "\n".join(lines)


def _read_pasted_decisions() -> str:
    print(
        "Paste ChatGPT decisions below (one per line: RECORD_ID | DECISION | REASON).\n"
        "Enter 'END' on its own line (or Ctrl+Z then Enter) when finished:\n"
    )
    lines: list[str] = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def objective_checks(text: str) -> dict[str, Any]:
    """Compute objective automated flags (distinct from human judgment)."""
    return {
        "has_devanagari": bool(_DEVANAGARI_RE.search(text)),
        "has_pii_pattern": bool(_EMAIL_RE.search(text) or _PHONE_RE.search(text)),
        "char_length": len(text),
    }


def record_decision(
    *,
    decisions_log: Path,
    record_id: str,
    decision: str,
    reviewer_id: str,
    decision_date: str,
    decision_reason: str,
    word_count: int = 0,
    criteria_notes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate and append an immutable human review decision to the log."""
    norm_dec = decision.strip().upper()
    if norm_dec not in VALID_PHASE39_DECISIONS:
        raise ValueError(
            f"Invalid decision {decision!r}. Allowed: {sorted(VALID_PHASE39_DECISIONS)}."
        )
    rid = reviewer_id.strip()
    ddate = decision_date.strip()
    reason = decision_reason.strip()
    if not rid:
        raise ValueError("reviewer_id is required.")
    if not _ISO_DATE_RE.match(ddate):
        raise ValueError(f"decision_date must be ISO YYYY-MM-DD, got {ddate!r}.")
    if not reason:
        raise ValueError("decision_reason is required.")

    existing = load_decided_ids(decisions_log)
    if record_id in existing:
        raise FileExistsError(
            f"Record '{record_id}' already has a logged decision in {decisions_log}. "
            "Refusing duplicate overwrite."
        )

    approval_status = (
        "APPROVED_FOR_COMMERCIAL_TRAINING"
        if norm_dec == "APPROVE"
        else ("REJECTED" if norm_dec == "REJECT" else "PENDING_HUMAN_REVIEW")
    )
    entry: dict[str, Any] = {
        "record_id": record_id,
        "decision": norm_dec,
        "approval_status": approval_status,
        "word_count": int(word_count),
        "reviewer_id": rid,
        "decision_date": ddate,
        "decision_reason": reason,
        "criteria_notes": criteria_notes or {},
        "logged_at": datetime.now(UTC).isoformat(),
    }
    decisions_log.parent.mkdir(parents=True, exist_ok=True)
    with decisions_log.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def filter_records(
    records: Sequence[dict[str, Any]],
    *,
    decided_ids: set[str],
    category: str | None = None,
    search: str | None = None,
    status: str = "pending",
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    q = (search or "").strip().lower()
    cat = (category or "").strip().lower()
    for rec in records:
        rid = str(rec.get("record_id", ""))
        is_decided = rid in decided_ids
        if status == "pending" and is_decided:
            continue
        if status == "reviewed" and not is_decided:
            continue
        if cat and str(rec.get("category", "")).lower() != cat:
            continue
        if q and q not in str(rec.get("text", "")).lower() and q not in rid.lower():
            continue
        out.append(rec)
    return out


def paginate(
    records: Sequence[dict[str, Any]],
    page: int = 1,
    page_size: int = 10,
) -> list[dict[str, Any]]:
    if page < 1:
        raise ValueError("page must be >= 1.")
    if page_size < 1:
        raise ValueError("page_size must be >= 1.")
    start = (page - 1) * page_size
    return list(records[start : start + page_size])


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Hinglish human review CLI with ChatGPT-assisted batch export/import."
    )
    parser.add_argument(
        "--ledger",
        type=Path,
        default=Path("data/reviews/phase38/hinglish_review_ledger.jsonl"),
    )
    parser.add_argument(
        "--decisions-log",
        type=Path,
        default=Path("data/reviews/phase39/hinglish_decisions_log.jsonl"),
    )
    parser.add_argument("--batches-dir", type=Path, default=DEFAULT_BATCHES_DIR)
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--category", default=None)
    parser.add_argument("--search", default=None)
    parser.add_argument("--status", choices=("pending", "reviewed", "all"), default="pending")
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--page-size", type=int, default=15)
    parser.add_argument(
        "--export-batch",
        action="store_true",
        help="Export the next batch of pending conversations for ChatGPT (default mode).",
    )
    parser.add_argument(
        "--import-decisions",
        action="store_true",
        help="Import, validate, preview, and safely commit ChatGPT batch decisions.",
    )
    parser.add_argument(
        "--input-file",
        type=Path,
        default=None,
        help="Optional UTF-8 text file containing ChatGPT decisions for --import-decisions.",
    )
    parser.add_argument(
        "--batch-file",
        type=Path,
        default=None,
        help="Optional batch manifest JSON path (defaults to <batches-dir>/latest_batch.json).",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Read-only terminal preview of filtered records without writing a batch file.",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Use the legacy single-record interactive keyboard review workflow.",
    )
    parser.add_argument(
        "--require-rubric",
        action="store_true",
        help="Require 6 rubric scores (0-5), safety PASS/FAIL, and fix for NEEDS_REVISION.",
    )
    parser.add_argument("--reviewer-id", default="")
    parser.add_argument("--decision-date", default="")
    args = parser.parse_args(argv)

    records = _read_jsonl(args.ledger)
    decided = load_decided_ids(args.decisions_log)
    stats = load_cumulative_stats(args.decisions_log, len(records))

    # Mode 1: Import ChatGPT batch decisions
    if args.import_decisions:
        manifest_path = args.batch_file or (args.batches_dir / "latest_batch.json")
        try:
            manifest = load_batch_manifest(manifest_path)
        except (FileNotFoundError, ValueError) as exc:
            print(f"Error: {exc}")
            return 1

        print(
            f"Progress | total={stats['total_ledger']} | approved={stats['approved']} | "
            f"rejected={stats['rejected']} | needs_rev={stats['needs_revision']} | "
            f"pending={stats['pending']} | active_batch={manifest['batch_id']} "
            f"({len(manifest['records'])} records)"
        )
        reviewer = args.reviewer_id.strip()
        if not reviewer:
            try:
                reviewer = input("Reviewer ID: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled. Nothing was written.")
                return 0
        if not reviewer:
            print("Error: Reviewer ID is required. Exiting without saving.")
            return 1
        decision_date = args.decision_date.strip() or date.today().isoformat()

        if args.input_file is not None:
            if not args.input_file.is_file():
                print(f"Error: Input file not found: {args.input_file}")
                return 1
            raw_text = args.input_file.read_text(encoding="utf-8")
        else:
            try:
                raw_text = _read_pasted_decisions()
            except KeyboardInterrupt:
                print("\nInterrupted before staging. Nothing was written.")
                return 0

        try:
            parsed = parse_chatgpt_decisions(raw_text)
            staged = validate_imported_decisions(
                parsed,
                manifest=manifest,
                decided_ids=decided,
                reviewer_id=reviewer,
                decision_date=decision_date,
                require_rubric=args.require_rubric,
            )
        except ValueError as exc:
            print(f"Error: {exc}")
            return 1

        print(
            format_staged_summary(
                staged,
                batch_id=str(manifest["batch_id"]),
                reviewer_id=reviewer,
                decision_date=decision_date,
                batch_record_count=len(manifest["records"]),
            )
        )
        try:
            confirm = input("Commit batch to immutable log? [y/N]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nInterrupted during confirmation. Nothing was written.")
            return 0
        if confirm != "y":
            print("Batch cancelled. Nothing was written.")
            return 0

        result = commit_batch(
            decisions_log=args.decisions_log,
            staged=staged,
            reviewer_id=reviewer,
            decision_date=decision_date,
        )
        updated = load_cumulative_stats(args.decisions_log, len(records))
        print(
            f"Committed | saved={result['saved']} | skipped={result['skipped']} | "
            f"duplicates_prevented={result['duplicates_prevented']}"
        )
        print(
            f"Cumulative | approved={updated['approved']} | rejected={updated['rejected']} | "
            f"needs_rev={updated['needs_revision']} | pending={updated['pending']}"
        )
        return 0

    # Mode 2: Default Batch Export Mode (for ChatGPT-assisted review)
    if args.export_batch or (not args.interactive and not args.preview):
        try:
            exported = export_batch(
                records,
                decided_ids=decided,
                batches_dir=args.batches_dir,
                batch_size=args.batch_size,
                category=args.category,
                search=args.search,
                stats=stats,
            )
        except ValueError as exc:
            print(f"Error: {exc}")
            return 1

        if not exported["records"]:
            print("No pending records match your filter. Nothing exported.")
            return 0

        print(
            f"Progress | total={stats['total_ledger']} | approved={stats['approved']} | "
            f"rejected={stats['rejected']} | needs_rev={stats['needs_revision']} | "
            f"pending={stats['pending']} | matching={exported['matching_pending']}"
        )
        print(f"Exported batch : {exported['batch_id']} ({len(exported['records'])} records)")
        print(f"Markdown file  : {exported['markdown_path']}")
        print(f"Manifest file  : {exported['manifest_path']}")
        print("-" * 72)
        print(exported["prompt"])
        print("-" * 72)
        print(
            "Next step: paste ChatGPT's response using:\n"
            "  python scripts/review_hinglish_batch.py --import-decisions --reviewer-id your_name"
        )
        return 0

    # Mode 3: Legacy preview / interactive workflow
    filtered = filter_records(
        records,
        decided_ids=decided,
        category=args.category,
        search=args.search,
        status=args.status,
    )
    batch = paginate(filtered, page=args.page, page_size=args.page_size)

    print(
        f"Progress | total={stats['total_ledger']} | approved={stats['approved']} | "
        f"rejected={stats['rejected']} | needs_rev={stats['needs_revision']} | "
        f"pending={stats['pending']} | matching={len(filtered)} | "
        f"page={args.page} ({len(batch)} rows)"
    )
    if not args.interactive:
        for idx, rec in enumerate(batch, start=1):
            checks = objective_checks(str(rec.get("text", "")))
            print("-" * 60)
            print(
                f"[{idx:2d}] {rec.get('record_id')} | cat={rec.get('category')} | "
                f"words={rec.get('word_count')} | obj={checks}"
            )
            print(rec.get("text", ""))
        return 0

    if not batch:
        print("No pending records match your filter.")
        return 0

    reviewer = args.reviewer_id.strip() or input("Reviewer ID: ").strip()
    if not reviewer:
        print("Reviewer ID is required. Exiting without saving.")
        return 1
    today = date.today().isoformat()

    print("\nKeys: [A]=APPROVE  [R]=REJECT  [N]=NEEDS_REVISION  [S]=SKIP  [Q]=SAVE & QUIT\n")
    staged: list[dict[str, Any]] = []
    quit_requested = False

    for idx, rec in enumerate(batch, start=1):
        print("=" * 60)
        print(
            f"[{idx:2d}/{len(batch)}] {rec.get('record_id')} | cat={rec.get('category')} | "
            f"words={rec.get('word_count')} | obj={objective_checks(str(rec.get('text', '')))}"
        )
        print(rec.get("text", ""))
        while True:
            try:
                raw_key = input("Action [A/R/N/S/Q]: ")
            except (EOFError, KeyboardInterrupt):
                print("\nInterrupted — staging current progress for confirmation.")
                quit_requested = True
                break
            try:
                action = parse_keyboard_decision(raw_key)
                break
            except ValueError as exc:
                print(exc)
        if quit_requested or action == "QUIT":
            quit_requested = True
            break

        reason = ""
        if action in ("REJECT", "NEEDS_REVISION"):
            default_r = DEFAULT_REASONS[action]
            entered = input(f"Reason [Enter for default: '{default_r}']: ").strip()
            reason = entered or default_r
        elif action == "APPROVE":
            reason = DEFAULT_REASONS["APPROVE"]

        staged.append(
            {
                "record_id": str(rec["record_id"]),
                "action": action,
                "reason": reason,
                "word_count": int(rec.get("word_count", 0)),
            }
        )

    if not staged:
        print("No decisions staged. Exiting.")
        return 0

    summary_counts = {
        "APPROVE": sum(1 for x in staged if x["action"] == "APPROVE"),
        "REJECT": sum(1 for x in staged if x["action"] == "REJECT"),
        "NEEDS_REVISION": sum(1 for x in staged if x["action"] == "NEEDS_REVISION"),
        "SKIP": sum(1 for x in staged if x["action"] == "SKIP"),
    }
    print(f"\nStaged batch summary: {summary_counts}")
    confirm = input("Commit batch to immutable log? [y/N]: ").strip().lower()
    if confirm != "y":
        print("Batch cancelled. Nothing was written.")
        return 0

    result = commit_batch(
        decisions_log=args.decisions_log,
        staged=staged,
        reviewer_id=reviewer,
        decision_date=today,
    )
    updated = load_cumulative_stats(args.decisions_log, len(records))
    print(
        f"Committed | saved={result['saved']} | skipped={result['skipped']} | "
        f"duplicates_prevented={result['duplicates_prevented']}"
    )
    print(
        f"Cumulative | approved={updated['approved']} | rejected={updated['rejected']} | "
        f"needs_rev={updated['needs_revision']} | pending={updated['pending']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
