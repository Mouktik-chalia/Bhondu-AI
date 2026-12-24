"""Audit all existing Bhondu AI corpus sources, sizes, provenance, and license status.

Strictly read-only: does NOT modify any dataset, manifest, tokenizer, or checkpoint.
Exports ``data/audits/phase37/existing_sources_audit.json``.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_WORD_RE = re.compile(r"[A-Za-z0-9']+")


def _count_jsonl(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"exists": False, "records": 0, "words": 0, "bytes": 0}
    records = 0
    words = 0
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            records += 1
            obj = json.loads(line)
            words += len(_WORD_RE.findall(str(obj.get("text", ""))))
    return {
        "exists": True,
        "records": records,
        "words": words,
        "bytes": path.stat().st_size,
    }


def _count_txt_dir(directory: Path) -> dict[str, Any]:
    if not directory.is_dir():
        return {"exists": False, "files": 0, "words": 0, "bytes": 0}
    files = sorted(directory.glob("*.txt"))
    words = 0
    nbytes = 0
    for f in files:
        txt = f.read_text(encoding="utf-8")
        words += len(_WORD_RE.findall(txt))
        nbytes += f.stat().st_size
    return {"exists": True, "files": len(files), "words": words, "bytes": nbytes}


def audit_existing_sources(root: Path = Path(".")) -> dict[str, Any]:
    """Build a complete inventory of existing raw, synthetic, and staged datasets."""
    gutenberg_base = _count_txt_dir(root / "data/processed/gutenberg")
    gutenberg_exp = _count_txt_dir(root / "data/processed/gutenberg/expansion")

    hinglish_sources = {
        "pilot_500": {
            **_count_jsonl(root / "data/synthetic/hinglish/pilot_500.jsonl"),
            "origin": "synthetic_template_v1",
            "recommended_for_training": False,
            "license_status": "first_party_synthetic_unapproved",
            "commercial_status": "pending_human_review",
        },
        "pilot_5000": {
            **_count_jsonl(root / "data/synthetic/hinglish/pilot_5000.jsonl"),
            "origin": "synthetic_template_v2",
            "recommended_for_training": False,
            "license_status": "first_party_synthetic_unapproved",
            "commercial_status": "quarantined_template_collapse",
        },
        "pilot_1000_v3": {
            **_count_jsonl(root / "data/synthetic/hinglish/pilot_1000_v3.jsonl"),
            "origin": "model_assisted_authoring_v3",
            "recommended_for_training": True,
            "license_status": "first_party_synthetic_unapproved",
            "commercial_status": "pending_human_review",
        },
        "phase33_accepted": {
            **_count_jsonl(root / "data/audits/hinglish/phase33/accepted_records.jsonl"),
            "origin": "model_assisted_authoring_v3_filtered",
            "recommended_for_training": True,
            "license_status": "first_party_synthetic_unapproved",
            "commercial_status": "pending_human_review",
        },
        "pilot_10000_v5": {
            **_count_jsonl(root / "data/synthetic/hinglish/pilot_10000_v5.jsonl"),
            "origin": "model_assisted_phase35_pending_provider",
            "recommended_for_training": False,
            "license_status": "no_records_yet",
            "commercial_status": "not_generated",
        },
    }

    manifest_path = root / "data/manifest.json"
    manifest_exists = manifest_path.is_file()
    approved_manifest_entries = 0
    if manifest_exists:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        for entry in data.get("datasets", []):
            if entry.get("approval_status") == "approved":
                approved_manifest_entries += 1

    staging_v5_summary_path = (
        root / "data/processed/bilingual_balanced_staging_v5/balance_summary.json"
    )
    staging_v5 = (
        json.loads(staging_v5_summary_path.read_text(encoding="utf-8"))
        if staging_v5_summary_path.is_file()
        else None
    )

    english_provisional_words = gutenberg_base["words"] + gutenberg_exp["words"]
    usable_hinglish_words = hinglish_sources["phase33_accepted"]["words"]

    return {
        "schema_version": 37,
        "audited_at": datetime.now(UTC).isoformat(),
        "active_manifest_exists": manifest_exists,
        "approved_manifest_datasets": approved_manifest_entries,
        "approved_for_commercial_training": False,
        "english_sources": {
            "gutenberg_baseline_cleaned": {
                **gutenberg_base,
                "license_status": "human_legal_review_required",
                "commercial_status": "india_copyright_edition_review_pending",
            },
            "gutenberg_expansion_cleaned": {
                **gutenberg_exp,
                "license_status": "human_legal_review_required",
                "commercial_status": "india_copyright_edition_review_pending",
            },
            "total_provisional_english_books": gutenberg_base["files"] + gutenberg_exp["files"],
            "total_provisional_english_words": english_provisional_words,
        },
        "hinglish_sources": hinglish_sources,
        "summary_counts": {
            "commercially_approved_words": 0,
            "provisional_english_words": english_provisional_words,
            "usable_synthetic_hinglish_words": usable_hinglish_words,
            "quarantined_template_hinglish_words": (
                hinglish_sources["pilot_500"]["words"] + hinglish_sources["pilot_5000"]["words"]
            ),
            "total_provisional_unapproved_words": (
                english_provisional_words + usable_hinglish_words
            ),
        },
        "staging_v5_snapshot": staging_v5,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit all existing Bhondu AI corpus sources.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/phase37/existing_sources_audit.json"),
    )
    args = parser.parse_args(argv)

    report = audit_existing_sources(Path("."))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    sc = report["summary_counts"]
    print(
        f"Phase 37 Source Audit | approved_words={sc['commercially_approved_words']} | "
        f"provisional_en_words={sc['provisional_english_words']:,} | "
        f"usable_synthetic_hg_words={sc['usable_synthetic_hinglish_words']:,} | "
        f"quarantined_template_hg_words={sc['quarantined_template_hinglish_words']:,}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
