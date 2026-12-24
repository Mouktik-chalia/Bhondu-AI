"""Strict validation and approval gating for Phase 38 human/legal review records.

Prevents any pending, rejected, or incomplete record from entering approved
commercial training data. Approval can NEVER occur via default values or
automated quality scores.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any

APPROVED_STATUS = "APPROVED_FOR_COMMERCIAL_TRAINING"
VALID_STATUSES: frozenset[str] = frozenset(
    {
        "PENDING_HUMAN_REVIEW",
        "PENDING_LEGAL_REVIEW",
        APPROVED_STATUS,
        "REJECTED",
    }
)
VALID_DECISIONS: frozenset[str] = frozenset({"ACCEPT", "REJECT", "NEEDS_EDIT", "NEEDS_REVIEW"})
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validate_review_record(record: dict[str, Any], *, is_gutenberg: bool = False) -> list[str]:
    """Return a list of validation errors for a single review record."""
    errors: list[str] = []
    status = str(record.get("approval_status", "")).strip()
    if status not in VALID_STATUSES:
        errors.append(f"invalid approval_status: {status!r}")
        return errors

    reviewer = str(record.get("reviewer_id", "")).strip()
    date_str = str(record.get("decision_date", "")).strip()
    reason = str(record.get("decision_reason", "")).strip()

    if status == APPROVED_STATUS:
        if not reviewer:
            errors.append("missing reviewer_id for approval")
        if not _ISO_DATE_RE.match(date_str):
            errors.append("missing or non-ISO decision_date (expected YYYY-MM-DD)")
        if not reason:
            errors.append("missing decision_reason for approval")
        if is_gutenberg:
            if str(record.get("indian_copyright_review", "")).strip().upper() != "APPROVED":
                errors.append("indian_copyright_review must be 'APPROVED'")
            if str(record.get("edition_specific_rights", "")).strip().upper() != "APPROVED":
                errors.append("edition_specific_rights must be 'APPROVED'")
            if str(record.get("final_legal_decision", "")).strip().upper() != "APPROVED":
                errors.append("final_legal_decision must be 'APPROVED'")
        else:
            if str(record.get("review_decision", "")).strip().upper() != "ACCEPT":
                errors.append("review_decision must be 'ACCEPT' for commercial approval")

    elif status == "REJECTED":
        if not reviewer:
            errors.append("missing reviewer_id for rejection")
        if not reason:
            errors.append("missing decision_reason for rejection")

    return errors


def is_approved_for_training(record: dict[str, Any], *, is_gutenberg: bool = False) -> bool:
    """Return True strictly when status is APPROVED_FOR_COMMERCIAL_TRAINING and valid."""
    if str(record.get("approval_status", "")).strip() != APPROVED_STATUS:
        return False
    return len(validate_review_record(record, is_gutenberg=is_gutenberg)) == 0


def filter_approved_for_ingestion(
    records: Sequence[dict[str, Any]],
    *,
    is_gutenberg: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split records into (approved, quarantined) preserving all original records."""
    approved: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    for rec in records:
        if is_approved_for_training(rec, is_gutenberg=is_gutenberg):
            approved.append(rec)
        else:
            quarantined.append(rec)
    return approved, quarantined


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Phase 38 approval ledgers.")
    parser.add_argument(
        "--hinglish-ledger",
        type=Path,
        default=Path("data/reviews/phase38/hinglish_review_ledger.jsonl"),
    )
    parser.add_argument(
        "--gutenberg-ledger",
        type=Path,
        default=Path("data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"),
    )
    args = parser.parse_args(argv)

    hg_rows = _read_jsonl(args.hinglish_ledger)
    gb_rows = _read_jsonl(args.gutenberg_ledger)

    hg_errors = sum(1 for r in hg_rows if validate_review_record(r, is_gutenberg=False))
    gb_errors = sum(1 for r in gb_rows if validate_review_record(r, is_gutenberg=True))
    hg_approved = sum(1 for r in hg_rows if is_approved_for_training(r, is_gutenberg=False))
    gb_approved = sum(1 for r in gb_rows if is_approved_for_training(r, is_gutenberg=True))

    print(
        f"Approval Check | hinglish_total={len(hg_rows)} approved={hg_approved} "
        f"invalid={hg_errors} | gutenberg_total={len(gb_rows)} approved={gb_approved} "
        f"invalid={gb_errors}"
    )
    return 1 if (hg_errors > 0 or gb_errors > 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
