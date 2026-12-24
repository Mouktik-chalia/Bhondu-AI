"""Phase 34 deep quality audit and 200-row human review worksheet generator.

Inspects actual records from:
  - data/synthetic/hinglish/pilot_500.jsonl
  - data/synthetic/hinglish/pilot_5000.jsonl
  - data/synthetic/hinglish/pilot_1000_v3.jsonl
  - data/audits/hinglish/phase33/accepted_records.jsonl
  - data/audits/hinglish/phase33/rejected_records.jsonl
  - data/audits/hinglish/phase33/manual_review_sample.jsonl

Exports:
  - data/audits/hinglish/phase34/deep_audit_summary.json
  - data/audits/hinglish/phase34/human_review_worksheet_200.jsonl
  - data/audits/hinglish/phase34/human_review_worksheet_200.csv

HONESTY NOTE:
  This script does NOT perform or claim human review. Every worksheet row is
  explicitly marked ``review_decision: "UNREVIEWED"``.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_HINGLISH_MARKERS: frozenset[str] = frozenset(
    {
        "kya",
        "hai",
        "hain",
        "haan",
        "nahi",
        "mein",
        "ko",
        "ke",
        "ka",
        "ki",
        "yaar",
        "bhai",
        "aaj",
        "kal",
        "thoda",
        "bahut",
        "bohot",
        "aur",
        "bata",
        "kar",
        "karo",
        "raha",
        "rahi",
        "hoti",
        "hota",
        "wala",
        "liye",
        "kaise",
        "kyun",
        "samajh",
        "matlab",
        "dekh",
        "rakh",
        "milte",
        "sahi",
    }
)


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _auto_metrics(record: dict[str, Any]) -> dict[str, Any]:
    text = str(record.get("text", "")).strip()
    words = [w.lower() for w in _WORD_RE.findall(text)]
    hg_hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    user_turns = sum(1 for ln in lines if ln.lower().startswith("user:"))
    asst_turns = sum(1 for ln in lines if ln.lower().startswith("assistant:"))
    return {
        "word_count": len(words),
        "hinglish_marker_count": hg_hits,
        "hinglish_marker_ratio": round(hg_hits / len(words), 4) if words else 0.0,
        "user_turns": user_turns,
        "assistant_turns": asst_turns,
        "has_devanagari": bool(_DEVANAGARI_RE.search(text)),
        "has_pii_pattern": bool(_EMAIL_RE.search(text) or _PHONE_RE.search(text)),
        "existing_rejection_reasons": record.get("rejection_reasons", []),
    }


def run_deep_audit(
    output_dir: Path,
    worksheet_size: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    sources: dict[str, Path] = {
        "pilot_500": Path("data/synthetic/hinglish/pilot_500.jsonl"),
        "pilot_5000": Path("data/synthetic/hinglish/pilot_5000.jsonl"),
        "pilot_1000_v3": Path("data/synthetic/hinglish/pilot_1000_v3.jsonl"),
        "phase33_accepted": Path("data/audits/hinglish/phase33/accepted_records.jsonl"),
        "phase33_rejected": Path("data/audits/hinglish/phase33/rejected_records.jsonl"),
        "phase33_manual_review": Path("data/audits/hinglish/phase33/manual_review_sample.jsonl"),
    }

    loaded: dict[str, list[dict[str, Any]]] = {k: _read_jsonl(p) for k, p in sources.items()}
    source_stats: dict[str, dict[str, Any]] = {}
    for name, rows in loaded.items():
        cats = Counter(str(r.get("category", "unknown")) for r in rows)
        words = sum(len(_WORD_RE.findall(str(r.get("text", "")))) for r in rows)
        unique_words = len(
            {w.lower() for r in rows for w in _WORD_RE.findall(str(r.get("text", "")))}
        )
        source_stats[name] = {
            "path": str(sources[name]).replace("\\", "/"),
            "records": len(rows),
            "total_words": words,
            "unique_words": unique_words,
            "type_token_ratio": round(unique_words / words, 5) if words else 0.0,
            "categories": dict(cats),
        }

    # Build deterministic 200-row human review worksheet:
    #   - ALL rejected records from Phase 33
    #   - Reproducible stratified sample across pilot_500, pilot_5000, phase33_accepted
    rng = random.Random(seed)
    worksheet: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    def _add_entry(source_name: str, rec: dict[str, Any]) -> None:
        rid = str(rec.get("id", f"{source_name}_{len(worksheet)}"))
        key = f"{source_name}:{rid}"
        if key in seen_ids:
            return
        seen_ids.add(key)
        worksheet.append(
            {
                "record_id": rid,
                "source_file": str(sources[source_name]).replace("\\", "/"),
                "category": rec.get("category", "unknown"),
                "origin": rec.get("origin", "synthetic"),
                "is_human_written": bool(rec.get("is_human_written", False)),
                "conversation_text": str(rec.get("text", "")),
                "automated_quality_results": _auto_metrics(rec),
                "review_decision": "UNREVIEWED",
                "reviewer_notes": "",
            }
        )

    for rec in loaded["phase33_rejected"]:
        _add_entry("phase33_rejected", rec)

    # Pull balanced samples from pilot_500 (20), pilot_5000 (40), phase33_manual_review (remaining)
    for src_name, take in (
        ("pilot_500", 20),
        ("pilot_5000", 40),
        ("phase33_manual_review", 100),
        ("phase33_accepted", worksheet_size),
    ):
        pool = list(loaded[src_name])
        rng.shuffle(pool)
        for rec in pool:
            if len(worksheet) >= worksheet_size:
                break
            _add_entry(src_name, rec)
            if src_name in ("pilot_500", "pilot_5000", "phase33_manual_review"):
                # Limit per source
                if sum(
                    1
                    for w in worksheet
                    if w["source_file"] == str(sources[src_name]).replace("\\", "/")
                ) >= take:
                    break

    output_dir.mkdir(parents=True, exist_ok=True)
    ws_jsonl = output_dir / "human_review_worksheet_200.jsonl"
    ws_csv = output_dir / "human_review_worksheet_200.csv"
    summary_path = output_dir / "deep_audit_summary.json"

    with ws_jsonl.open("w", encoding="utf-8", newline="\n") as fh:
        for row in worksheet:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    with ws_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "record_id",
                "source_file",
                "category",
                "origin",
                "is_human_written",
                "conversation_text",
                "automated_quality_results",
                "review_decision",
                "reviewer_notes",
            ],
        )
        writer.writeheader()
        for row in worksheet:
            flat = dict(row)
            flat["automated_quality_results"] = json.dumps(
                row["automated_quality_results"], ensure_ascii=False
            )
            writer.writerow(flat)

    ws_by_source = Counter(w["source_file"] for w in worksheet)
    summary: dict[str, Any] = {
        "schema_version": 4,
        "seed": seed,
        "honesty_note": (
            "No human review has been performed. Every worksheet record is marked UNREVIEWED."
        ),
        "source_stats": source_stats,
        "worksheet_size": len(worksheet),
        "worksheet_unreviewed_count": sum(
            1 for w in worksheet if w["review_decision"] == "UNREVIEWED"
        ),
        "worksheet_by_source": dict(ws_by_source),
        "rejected_records_included": len(loaded["phase33_rejected"]),
        "total_existing_unique_pool_records": (
            source_stats["pilot_500"]["records"]
            + source_stats["pilot_5000"]["records"]
            + source_stats["pilot_1000_v3"]["records"]
        ),
    }
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Phase 34 deep audit and build worksheet.")
    parser.add_argument("--output-dir", type=Path, default=Path("data/audits/hinglish/phase34"))
    parser.add_argument("--worksheet-size", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    summary = run_deep_audit(
        output_dir=args.output_dir,
        worksheet_size=args.worksheet_size,
        seed=args.seed,
    )
    print(
        f"Phase 34 Audit | existing_records={summary['total_existing_unique_pool_records']} | "
        f"worksheet={summary['worksheet_size']} | "
        f"unreviewed={summary['worksheet_unreviewed_count']} | "
        f"rejected_included={summary['rejected_records_included']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
