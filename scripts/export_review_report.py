"""Generate auditable Phase 38 review progress reports.

Calculates ``approved_word_count`` STRICTLY for records that pass full
``APPROVED_FOR_COMMERCIAL_TRAINING`` validation (explicit reviewer ID,
ISO decision date, reason, and corresponding human/legal decision).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_approval_status import (  # noqa: E402
    is_approved_for_training,
    validate_review_record,
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def build_review_report(
    hinglish_ledger: Path,
    gutenberg_ledger: Path,
) -> dict[str, Any]:
    hg_rows = _read_jsonl(hinglish_ledger)
    gb_rows = _read_jsonl(gutenberg_ledger)

    hg_status = Counter(str(r.get("approval_status", "UNKNOWN")) for r in hg_rows)
    hg_decision = Counter(str(r.get("review_decision", "UNKNOWN")) for r in hg_rows)
    hg_invalid = sum(1 for r in hg_rows if validate_review_record(r, is_gutenberg=False))
    hg_approved_words = sum(
        int(r.get("word_count", 0))
        for r in hg_rows
        if is_approved_for_training(r, is_gutenberg=False)
    )
    hg_approved_count = sum(1 for r in hg_rows if is_approved_for_training(r, is_gutenberg=False))

    gb_status = Counter(str(r.get("approval_status", "UNKNOWN")) for r in gb_rows)
    gb_invalid = sum(1 for r in gb_rows if validate_review_record(r, is_gutenberg=True))
    gb_approved_words = sum(
        int(r.get("cleaned_word_count", 0))
        for r in gb_rows
        if is_approved_for_training(r, is_gutenberg=True)
    )
    gb_approved_count = sum(1 for r in gb_rows if is_approved_for_training(r, is_gutenberg=True))

    return {
        "schema_version": 38,
        "generated_at": datetime.now(UTC).isoformat(),
        "hinglish_review": {
            "total_records": len(hg_rows),
            "status_counts": dict(hg_status),
            "decision_counts": dict(hg_decision),
            "invalid_records": hg_invalid,
            "approved_records": hg_approved_count,
            "approved_word_count": hg_approved_words,
            "total_pending_word_count": sum(int(r.get("word_count", 0)) for r in hg_rows)
            - hg_approved_words,
        },
        "gutenberg_legal_review": {
            "total_books": len(gb_rows),
            "status_counts": dict(gb_status),
            "invalid_records": gb_invalid,
            "approved_books": gb_approved_count,
            "approved_word_count": gb_approved_words,
            "total_pending_word_count": sum(int(r.get("cleaned_word_count", 0)) for r in gb_rows)
            - gb_approved_words,
        },
        "total_approved_word_count": hg_approved_words + gb_approved_words,
        "approved_for_commercial_training": (hg_approved_count + gb_approved_count) > 0,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export Phase 38 review progress report.")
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
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/reviews/phase38/review_progress_report.json"),
    )
    args = parser.parse_args(argv)

    rep = build_review_report(args.hinglish_ledger, args.gutenberg_ledger)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Phase 38 Report | hinglish={rep['hinglish_review']['total_records']} "
        f"(approved={rep['hinglish_review']['approved_records']}) | "
        f"gutenberg={rep['gutenberg_legal_review']['total_books']} "
        f"(approved={rep['gutenberg_legal_review']['approved_books']}) | "
        f"approved_words={rep['total_approved_word_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
