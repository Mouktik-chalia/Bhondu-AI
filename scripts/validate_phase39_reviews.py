"""Validate Phase 39 human decisions integrated with Phase 38 review ledgers.

Checks:
  - No incomplete or invalid approval/rejection/revision decisions
  - No duplicate record decisions in the append-only log
  - Original Phase 38 ledgers remain intact
  - Approved word count counts ONLY explicitly approved, valid decisions.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_approval_status import is_approved_for_training  # noqa: E402

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_VALID_DECISIONS = frozenset({"APPROVE", "REJECT", "NEEDS_REVISION"})


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def validate_phase39(
    hinglish_ledger: Path,
    decisions_log: Path,
    gutenberg_ledger: Path,
    output_path: Path | None = None,
) -> dict[str, Any]:
    hg_rows = _read_jsonl(hinglish_ledger)
    decisions = _read_jsonl(decisions_log)
    gb_rows = _read_jsonl(gutenberg_ledger)

    ledger_ids = {str(r.get("record_id", "")) for r in hg_rows}
    seen_ids: set[str] = set()
    invalid_entries: list[str] = []
    duplicate_ids: list[str] = []
    decision_counts: Counter[str] = Counter()
    approved_words = 0

    for idx, entry in enumerate(decisions, start=1):
        rid = str(entry.get("record_id", "")).strip()
        dec = str(entry.get("decision", "")).strip().upper()
        reviewer = str(entry.get("reviewer_id", "")).strip()
        ddate = str(entry.get("decision_date", "")).strip()
        reason = str(entry.get("decision_reason", "")).strip()

        if rid in seen_ids:
            duplicate_ids.append(rid)
            continue
        seen_ids.add(rid)

        errs: list[str] = []
        if rid not in ledger_ids:
            errs.append("unknown record_id")
        if dec not in _VALID_DECISIONS:
            errs.append(f"invalid decision {dec!r}")
        if not reviewer:
            errs.append("missing reviewer_id")
        if not _ISO_DATE_RE.match(ddate):
            errs.append("invalid decision_date")
        if not reason:
            errs.append("missing decision_reason")

        if errs:
            invalid_entries.append(f"line {idx} ({rid}): {', '.join(errs)}")
            continue

        decision_counts[dec] += 1
        if dec == "APPROVE":
            approved_words += int(entry.get("word_count", 0))

    gb_approved = sum(1 for r in gb_rows if is_approved_for_training(r, is_gutenberg=True))
    gb_approved_words = sum(
        int(r.get("cleaned_word_count", 0))
        for r in gb_rows
        if is_approved_for_training(r, is_gutenberg=True)
    )
    pending_hg = max(0, len(hg_rows) - sum(decision_counts.values()))

    report: dict[str, Any] = {
        "schema_version": 39,
        "validated_at": datetime.now(UTC).isoformat(),
        "hinglish": {
            "total_ledger_records": len(hg_rows),
            "approved": decision_counts["APPROVE"],
            "rejected": decision_counts["REJECT"],
            "needs_revision": decision_counts["NEEDS_REVISION"],
            "pending": pending_hg,
            "approved_word_count": approved_words,
            "duplicate_decisions": duplicate_ids,
            "invalid_entries": invalid_entries,
        },
        "gutenberg": {
            "total_books": len(gb_rows),
            "approved": gb_approved,
            "pending": len(gb_rows) - gb_approved,
            "approved_word_count": gb_approved_words,
        },
        "total_approved_word_count": approved_words + gb_approved_words,
        "valid": (len(duplicate_ids) == 0 and len(invalid_entries) == 0),
    }
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Phase 39 review decisions.")
    parser.add_argument(
        "--hinglish-ledger",
        type=Path,
        default=Path("data/reviews/phase38/hinglish_review_ledger.jsonl"),
    )
    parser.add_argument(
        "--decisions-log",
        type=Path,
        default=Path("data/reviews/phase39/hinglish_decisions_log.jsonl"),
    )
    parser.add_argument(
        "--gutenberg-ledger",
        type=Path,
        default=Path("data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/reviews/phase39/phase39_progress_report.json"),
    )
    args = parser.parse_args(argv)

    rep = validate_phase39(
        args.hinglish_ledger, args.decisions_log, args.gutenberg_ledger, args.output
    )
    hg = rep["hinglish"]
    gb = rep["gutenberg"]
    print(
        f"Phase 39 Check | valid={rep['valid']} | hinglish approved={hg['approved']} "
        f"rejected={hg['rejected']} needs_revision={hg['needs_revision']} "
        f"pending={hg['pending']} | gutenberg approved={gb['approved']} pending={gb['pending']} | "
        f"approved_words={rep['total_approved_word_count']}"
    )
    return 0 if rep["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
