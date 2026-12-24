"""Create auditable human-review ledgers for Hinglish (999 rows) and Gutenberg (23 books).

Strictly non-destructive:
  - Preserves all original datasets untouched.
  - NEVER automatically marks any record as approved for commercial training.
  - Every Hinglish record starts at ``PENDING_HUMAN_REVIEW`` / ``NEEDS_REVIEW``.
  - Every Gutenberg book starts at ``PENDING_LEGAL_REVIEW``.
  - Exports both JSONL and CSV so reviewers can edit locally.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

VALID_APPROVAL_STATUSES: tuple[str, ...] = (
    "PENDING_HUMAN_REVIEW",
    "PENDING_LEGAL_REVIEW",
    "APPROVED_FOR_COMMERCIAL_TRAINING",
    "REJECTED",
)
VALID_REVIEW_DECISIONS: tuple[str, ...] = (
    "ACCEPT",
    "REJECT",
    "NEEDS_EDIT",
    "NEEDS_REVIEW",
)

_WORD_RE = re.compile(r"[A-Za-z0-9']+")

_HINGLISH_FIELDS: tuple[str, ...] = (
    "record_id",
    "category",
    "origin",
    "generation_method",
    "word_count",
    "text",
    "review_decision",
    "approval_status",
    "naturalness_score",
    "grammatical_quality_score",
    "conversational_usefulness_score",
    "repetition_flag",
    "language_authenticity_score",
    "reviewer_id",
    "decision_date",
    "decision_reason",
    "reviewer_notes",
    "created_at",
)

_GUTENBERG_FIELDS: tuple[str, ...] = (
    "gutenberg_id",
    "pool",
    "title",
    "author",
    "author_death_year",
    "original_publication_year",
    "source_url",
    "edition_info",
    "translation_status",
    "sha256",
    "cleaned_word_count",
    "indian_copyright_review",
    "edition_specific_rights",
    "final_legal_decision",
    "approval_status",
    "reviewer_id",
    "decision_date",
    "decision_reason",
    "created_at",
)


def _write_jsonl_and_csv(
    rows: Sequence[dict[str, Any]],
    fieldnames: Sequence[str],
    base_path: Path,
) -> tuple[Path, Path]:
    base_path.parent.mkdir(parents=True, exist_ok=True)
    jsonl_path = base_path.with_suffix(".jsonl")
    csv_path = base_path.with_suffix(".csv")

    with jsonl_path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    return jsonl_path, csv_path


def build_hinglish_review_ledger(
    source_jsonl: Path = Path("data/audits/hinglish/phase33/accepted_records.jsonl"),
) -> list[dict[str, Any]]:
    now_iso = datetime.now(UTC).isoformat()
    rows: list[dict[str, Any]] = []
    with source_jsonl.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            txt = str(rec.get("text", ""))
            rows.append(
                {
                    "record_id": str(rec.get("id", "")),
                    "category": str(rec.get("category", "unknown")),
                    "origin": str(rec.get("origin", "synthetic")),
                    "generation_method": str(rec.get("generation_method", "unknown")),
                    "word_count": int(rec.get("word_count") or len(_WORD_RE.findall(txt))),
                    "text": txt,
                    "review_decision": "NEEDS_REVIEW",
                    "approval_status": "PENDING_HUMAN_REVIEW",
                    "naturalness_score": "",
                    "grammatical_quality_score": "",
                    "conversational_usefulness_score": "",
                    "repetition_flag": "",
                    "language_authenticity_score": "",
                    "reviewer_id": "",
                    "decision_date": "",
                    "decision_reason": "",
                    "reviewer_notes": "",
                    "created_at": now_iso,
                }
            )
    return rows


def _load_candidate_map(paths: Sequence[Path]) -> dict[int, dict[str, Any]]:
    mapping: dict[int, dict[str, Any]] = {}
    for p in paths:
        if not p.is_file():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        for book in data.get("books", []):
            gid = int(book["gutenberg_id"])
            mapping[gid] = book
    return mapping


def _cleaned_word_count(processed_dir: Path, filename: str) -> int:
    # Cleaned files live alongside raw filename (or stem match).
    direct = processed_dir / filename
    if direct.is_file():
        return len(_WORD_RE.findall(direct.read_text(encoding="utf-8")))
    stem_prefix = Path(filename).stem.split("_")[0]
    for cand in processed_dir.glob(f"{stem_prefix}*.txt"):
        return len(_WORD_RE.findall(cand.read_text(encoding="utf-8")))
    return 0


def build_gutenberg_review_ledger(root: Path = Path(".")) -> list[dict[str, Any]]:
    now_iso = datetime.now(UTC).isoformat()
    cand_map = _load_candidate_map(
        [
            root / "data/gutenberg_candidates_template.json",
            root / "data/gutenberg_expansion_candidates.json",
        ]
    )

    sources = (
        (
            "baseline",
            root / "data/raw/gutenberg/acquisition_manifest.json",
            root / "data/processed/gutenberg",
        ),
        (
            "expansion",
            root / "data/raw/gutenberg/expansion/acquisition_manifest.json",
            root / "data/processed/gutenberg/expansion",
        ),
    )

    rows: list[dict[str, Any]] = []
    for pool_name, manifest_path, proc_dir in sources:
        if not manifest_path.is_file():
            continue
        acq = json.loads(manifest_path.read_text(encoding="utf-8"))
        for book in acq.get("books", []):
            gid = int(book["gutenberg_id"])
            meta = cand_map.get(gid, {})
            translator = str(meta.get("translator_or_editor") or "").strip()
            translation_status = (
                f"translator_or_editor: {translator}"
                if translator and translator.lower() != "none"
                else "original_english_work_verify_edition"
            )
            rows.append(
                {
                    "gutenberg_id": gid,
                    "pool": pool_name,
                    "title": str(meta.get("title") or book.get("title", "")),
                    "author": str(meta.get("author", "UNKNOWN")),
                    "author_death_year": meta.get("author_death_year", ""),
                    "original_publication_year": meta.get("original_publication_year", ""),
                    "source_url": str(book.get("source_url") or meta.get("source_url", "")),
                    "edition_info": str(meta.get("verification_notes", "")),
                    "translation_status": translation_status,
                    "sha256": str(book.get("sha256", "")),
                    "cleaned_word_count": _cleaned_word_count(
                        proc_dir, str(book.get("filename", ""))
                    ),
                    "indian_copyright_review": "PENDING",
                    "edition_specific_rights": "PENDING",
                    "final_legal_decision": "PENDING",
                    "approval_status": "PENDING_LEGAL_REVIEW",
                    "reviewer_id": "",
                    "decision_date": "",
                    "decision_reason": "",
                    "created_at": now_iso,
                }
            )
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create Phase 38 human/legal review ledgers.")
    parser.add_argument(
        "--hinglish-source",
        type=Path,
        default=Path("data/audits/hinglish/phase33/accepted_records.jsonl"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/reviews/phase38"))
    args = parser.parse_args(argv)

    hg_rows = build_hinglish_review_ledger(args.hinglish_source)
    gb_rows = build_gutenberg_review_ledger(Path("."))

    _write_jsonl_and_csv(hg_rows, _HINGLISH_FIELDS, args.output_dir / "hinglish_review_ledger")
    _write_jsonl_and_csv(
        gb_rows, _GUTENBERG_FIELDS, args.output_dir / "gutenberg_legal_review_ledger"
    )

    print(
        f"Phase 38 Ledgers | hinglish_rows={len(hg_rows)} (all PENDING_HUMAN_REVIEW) | "
        f"gutenberg_books={len(gb_rows)} (all PENDING_LEGAL_REVIEW)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
