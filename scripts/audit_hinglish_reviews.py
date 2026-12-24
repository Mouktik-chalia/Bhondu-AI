"""Generate a read-only quality and consistency audit report for Hinglish human reviews.

Never modifies existing review decisions, never approves pending records, and never counts
unreviewed records as approved.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from hinglish_review_rubric import RUBRIC_DIMENSIONS, build_audit_report  # noqa: E402


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def format_audit_report(report: dict[str, Any]) -> str:
    """Format the audit report as readable terminal text."""
    summary = report["summary"]
    counts = report["decision_counts"]
    pct_dec = report["decision_percentages_of_decided"]
    pct_tot = report["decision_percentages_of_total"]
    cov = report["rubric_coverage"]
    avg = report["average_quality_scores"]
    safety = report["safety_compliance_counts"]
    obj = report["objective_validation_summary"]
    cons = report["consistency_checks"]

    lines = [
        "=" * 72,
        "HINGLISH HUMAN REVIEW AUDIT REPORT",
        "=" * 72,
        f"Total ledger records      : {summary['total_ledger_records']}",
        f"Decided records           : {summary['decided_records']}",
        (
            f"Pending human review      : {summary['pending_human_review']} "
            "(NEVER counted as approved)"
        ),
        f"Duplicate decisions found : {summary['duplicate_decisions_detected']}",
        "-" * 72,
        "Decision Counts & Percentages:",
        (
            f"  APPROVE        : {counts['APPROVE']:4d} "
            f"({pct_dec['APPROVE']:5.1f}% of decided | {pct_tot['APPROVE']:5.1f}% of total)"
        ),
        (
            f"  NEEDS_REVISION : {counts['NEEDS_REVISION']:4d} "
            f"({pct_dec['NEEDS_REVISION']:5.1f}% of decided | "
            f"{pct_tot['NEEDS_REVISION']:5.1f}% of total)"
        ),
        (
            f"  REJECT         : {counts['REJECT']:4d} "
            f"({pct_dec['REJECT']:5.1f}% of decided | {pct_tot['REJECT']:5.1f}% of total)"
        ),
        f"  PENDING        : {counts['PENDING']:4d} ({pct_tot['PENDING']:5.1f}% of total)",
        "-" * 72,
        (
            f"Rubric Coverage : scored={cov['scored_records']} | "
            f"unscored_legacy={cov['unscored_legacy_records']}"
        ),
        f"Safety Flags    : PASS={safety['PASS']} | FAIL={safety['FAIL']}",
        (
            f"Objective Flags : devanagari={obj['devanagari_flagged']} | "
            f"pii={obj['pii_flagged']}"
        ),
    ]
    if avg:
        lines.append("Average Quality Scores (0-5, scored records only):")
        for dim in RUBRIC_DIMENSIONS:
            if dim in avg:
                lines.append(f"  {dim:20s}: {avg[dim]:.2f}")
    else:
        lines.append("Average Quality Scores: (no rubric-scored records yet)")

    reasons = report["top_rejection_and_revision_reasons"]
    lines.append("-" * 72)
    lines.append("Most Common Rejection / Revision Reasons:")
    if reasons:
        for item in reasons:
            lines.append(f"  [{item['count']:2d}] {item['reason']}")
    else:
        lines.append("  (none yet)")

    lines.append("-" * 72)
    lines.append("Category-wise Progress:")
    for cat, data in report["category_stats"].items():
        lines.append(
            f"  {cat:24s} | total={data['total_records']:3d} | "
            f"app={data['approved']:3d} | rev={data['needs_revision']:3d} | "
            f"rej={data['rejected']:3d} | pend={data['pending']:3d}"
        )

    lines.append("-" * 72)
    lines.append("Consistency Checks:")
    lines.append(
        f"  Exact duplicate assistant groups : {len(cons['exact_duplicate_assistant_groups'])}"
    )
    lines.append(f"  Similar assistant pairs (>=0.85) : {len(cons['similar_assistant_pairs'])}")
    lines.append(f"  Contradictory near-duplicate dec : {len(cons['contradictory_decisions'])}")
    lines.append("=" * 72)
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Hinglish human review quality audit report.")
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
    parser.add_argument("--top-reasons", type=int, default=10)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args(argv)

    records = _read_jsonl(args.ledger)
    decisions = _read_jsonl(args.decisions_log)
    report = build_audit_report(records, decisions, top_reasons=args.top_reasons)

    print(format_audit_report(report))
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Saved audit report JSON: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
