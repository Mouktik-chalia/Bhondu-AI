"""Integrated Phase 30 orchestrator reusing existing Gutenberg scripts.

Steps:
  1. Validate ``data/gutenberg_expansion_candidates.json`` metadata.
  2. Download allowlisted books into ``data/raw/gutenberg/expansion/``
     (never touches original 3 baseline books ``11``, ``84``, ``1342``).
  3. Reuse ``audit_gutenberg.run_audit()``.
  4. Reuse ``clean_gutenberg.process_books(execute=True)``.
  5. Reuse ``validate_cleaned_gutenberg.run_validation()``.
  6. Write combined summary to ``data/audits/gutenberg/phase30_summary.json``.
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

from audit_gutenberg import run_audit  # noqa: E402
from clean_gutenberg import process_books  # noqa: E402
from download_gutenberg import (  # noqa: E402
    AcquisitionRecord,
    download_book,
    load_allowlist_from_manifest,
    save_acquisition_manifest,
)
from validate_cleaned_gutenberg import run_validation  # noqa: E402
from validate_gutenberg_manifest import validate_gutenberg_manifest  # noqa: E402


def run_expansion_pipeline(
    manifest_path: Path = Path("data/gutenberg_expansion_candidates.json"),
    raw_dir: Path = Path("data/raw/gutenberg/expansion"),
    processed_dir: Path = Path("data/processed/gutenberg/expansion"),
    audit_dir: Path = Path("data/audits/gutenberg/expansion"),
    phase30_summary_path: Path = Path("data/audits/gutenberg/phase30_summary.json"),
    reference_year: int = 2026,
    skip_download: bool = False,
    retries: int = 2,
    timeout: float = 20.0,
) -> dict[str, Any]:
    # 1. Validate expansion candidate metadata first.
    meta_summary = validate_gutenberg_manifest(
        manifest_path,
        reference_year=reference_year,
        require_approved=False,
    )
    allowlist = load_allowlist_from_manifest(manifest_path)

    # 2. Attempt controlled download of missing allowlisted books.
    downloaded_records: list[AcquisitionRecord] = []
    failed_downloads: list[dict[str, Any]] = []
    raw_dir.mkdir(parents=True, exist_ok=True)
    acq_manifest_path = raw_dir / "acquisition_manifest.json"

    for gid in sorted(allowlist):
        spec = allowlist[gid]
        target = raw_dir / spec["filename"]
        if skip_download and not target.is_file():
            continue
        try:
            rec, _ = download_book(
                gutenberg_id=gid,
                output_dir=raw_dir,
                timeout=timeout,
                retries=retries,
                allowlist=allowlist,
            )
            downloaded_records.append(rec)
        except Exception as exc:
            failed_downloads.append(
                {
                    "gutenberg_id": gid,
                    "title": spec["title"],
                    "url": spec["download_url"],
                    "error": str(exc),
                }
            )

    save_acquisition_manifest(downloaded_records, acq_manifest_path)

    # 3–5. Reuse audit, cleaning, and validation scripts on downloaded books.
    audit_path = audit_dir / "audit_summary.json"
    clean_path = audit_dir / "cleaning_summary.json"
    val_path = audit_dir / "validation_summary.json"

    audit_summary = run_audit(raw_dir, acq_manifest_path, audit_path)
    clean_summary = process_books(raw_dir, acq_manifest_path, processed_dir, clean_path, True)
    val_summary = run_validation(clean_path, val_path, sample_passages=20, seed=42)

    passed_books = [b for b in val_summary["books"] if b.get("passed")]
    total_cleaned_words = sum(int(b.get("after_words", 0)) for b in clean_summary["books"])

    phase30_summary: dict[str, Any] = {
        "schema_version": 1,
        "candidates_researched_pool": 50,
        "shortlisted_count": len(allowlist),
        "metadata_verified_count": meta_summary["total_books"],
        "downloaded_count": len(downloaded_records),
        "failed_download_count": len(failed_downloads),
        "cleaned_count": len(clean_summary["books"]),
        "validated_passed_count": len(passed_books),
        "total_cleaned_words": total_cleaned_words,
        "estimated_tokens_approx": int(round(total_cleaned_words * 1.3)),
        "failed_downloads": failed_downloads,
        "copyright_review_status": "human_legal_review_required",
        "approved_for_training": False,
        "outputs": {
            "acquisition_manifest": str(acq_manifest_path),
            "audit_summary": str(audit_path),
            "cleaning_summary": str(clean_path),
            "validation_summary": str(val_path),
        },
        "audit_total_books": audit_summary["total_books"],
    }
    phase30_summary_path.parent.mkdir(parents=True, exist_ok=True)
    phase30_summary_path.write_text(
        json.dumps(phase30_summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return phase30_summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run integrated Phase 30 Gutenberg expansion pipeline."
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/gutenberg_expansion_candidates.json"),
    )
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args(argv)

    summary = run_expansion_pipeline(
        manifest_path=args.manifest,
        skip_download=args.skip_download,
        retries=args.retries,
        timeout=args.timeout,
    )
    print(
        f"Phase 30 | shortlisted={summary['shortlisted_count']} | "
        f"downloaded={summary['downloaded_count']} | "
        f"failed={summary['failed_download_count']} | "
        f"cleaned={summary['cleaned_count']} | "
        f"passed={summary['validated_passed_count']} | "
        f"words={summary['total_cleaned_words']:,}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
