"""Assemble Phase 35 batch files, run quality scoring, and optionally rebuild v5 staging.

Reuses:
  - scripts/score_hinglish_quality.py (Phase 34 quality & dedup engine)
  - scripts/balance_bilingual_corpus.py (70/30 balancing & 80/10/10 split)
"""

from __future__ import annotations

import argparse
import hashlib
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

from balance_bilingual_corpus import balance_corpus  # noqa: E402
from score_hinglish_quality import (  # noqa: E402
    check_cross_split_leakage,
    filter_and_export_phase33,
)


def assemble_batches(
    batches_dir: Path,
    output_jsonl: Path,
    output_meta: Path,
    audit_dir: Path,
    seed: int = 42,
) -> dict[str, Any]:
    """Assemble batch JSONL files, deduplicate, and run Phase 34 quality filtering."""
    records: list[dict[str, Any]] = []
    seen_texts: set[str] = set()
    skipped_dups = 0
    batch_files: list[str] = []

    if batches_dir.is_dir():
        for p in sorted(batches_dir.glob("*.jsonl")):
            if p.name == "failed_batches.jsonl":
                continue
            batch_files.append(p.name)
            with p.open("r", encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    norm = re.sub(r"\s+", " ", str(rec.get("text", "")).lower()).strip()
                    if norm in seen_texts:
                        skipped_dups += 1
                        continue
                    seen_texts.add(norm)
                    records.append(rec)

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    cat_counts = Counter(str(r.get("category", "unknown")) for r in records)
    meta: dict[str, Any] = {
        "schema_version": 5,
        "dataset_file": str(output_jsonl).replace("\\", "/"),
        "dataset_sha256": hashlib.sha256(output_jsonl.read_bytes()).hexdigest(),
        "batch_files_assembled": len(batch_files),
        "total_records": len(records),
        "skipped_exact_duplicates": skipped_dups,
        "category_counts": dict(cat_counts),
        "origin": "synthetic",
        "is_human_written": False,
        "assembled_at": datetime.now(UTC).isoformat(),
        "approval_status": "pending_review",
        "approved_for_commercial_training": False,
    }
    output_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    audit_dir.mkdir(parents=True, exist_ok=True)
    if records:
        quality = filter_and_export_phase33(records, audit_dir, review_sample_size=100, seed=seed)
    else:
        quality = {
            "schema_version": 5,
            "total_records": 0,
            "accepted_count": 0,
            "rejected_count": 0,
            "honesty_note": (
                "No Phase 35 batch files generated yet (no LLM provider configured). "
                "Zero fake records were created."
            ),
        }
        (audit_dir / "accepted_records.jsonl").write_text("", encoding="utf-8")
        (audit_dir / "rejected_records.jsonl").write_text("", encoding="utf-8")
        (audit_dir / "quality_summary.json").write_text(
            json.dumps(quality, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    return {"meta": meta, "quality": quality}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble Phase 35 Hinglish batches.")
    parser.add_argument(
        "--batches-dir",
        type=Path,
        default=Path("data/synthetic/hinglish/batches/phase35"),
    )
    parser.add_argument(
        "--output-jsonl",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_10000_v5.jsonl"),
    )
    parser.add_argument(
        "--output-meta",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_10000_v5_metadata.json"),
    )
    parser.add_argument(
        "--audit-dir",
        type=Path,
        default=Path("data/audits/hinglish/phase35"),
    )
    parser.add_argument(
        "--rebuild-staging-v5",
        action="store_true",
        help="Also rebuild data/processed/bilingual_balanced_staging_v5/",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    result = assemble_batches(
        batches_dir=args.batches_dir,
        output_jsonl=args.output_jsonl,
        output_meta=args.output_meta,
        audit_dir=args.audit_dir,
        seed=args.seed,
    )
    print(
        f"Assembled v5 | batches={result['meta']['batch_files_assembled']} | "
        f"records={result['meta']['total_records']} | "
        f"accepted={result['quality']['accepted_count']} | "
        f"rejected={result['quality']['rejected_count']}"
    )

    if args.rebuild_staging_v5:
        hg_files = [Path("data/audits/hinglish/phase33/accepted_records.jsonl")]
        v5_accepted = args.audit_dir / "accepted_records.jsonl"
        if v5_accepted.is_file() and v5_accepted.stat().st_size > 0:
            hg_files.append(v5_accepted)
        out_dir = Path("data/processed/bilingual_balanced_staging_v5")
        summary = balance_corpus(
            english_dirs=[
                Path("data/processed/gutenberg"),
                Path("data/processed/gutenberg/expansion"),
            ],
            hinglish_files=hg_files,
            output_dir=out_dir,
            target_english_word_ratio=0.70,
            seed=args.seed,
        )
        rd = lambda n: [json.loads(ln) for ln in (out_dir / n).open(encoding="utf-8") if ln.strip()]  # noqa: E731
        leak = check_cross_split_leakage(rd("train.jsonl"), rd("val.jsonl"), rd("test.jsonl"))
        (out_dir / "leakage_check.json").write_text(
            json.dumps(leak, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(
            f"Staging v5 | records={summary['total_balanced_records']:,} | "
            f"word_pct={summary['word_level_pct']} | leakage={leak['near_duplicate_leakage']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
