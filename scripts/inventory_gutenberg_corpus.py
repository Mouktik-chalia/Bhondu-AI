"""Complete read-only inventory of baseline (3) and expansion (20) Gutenberg books.

Never combines raw and cleaned files or counts the same book ID twice.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

_WORD_RE = re.compile(r"[A-Za-z']+")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_inventory(
    baseline_raw: Path = Path("data/raw/gutenberg"),
    baseline_clean: Path = Path("data/processed/gutenberg"),
    baseline_val: Path = Path("data/audits/gutenberg/validation_summary.json"),
    expansion_raw: Path = Path("data/raw/gutenberg/expansion"),
    expansion_clean: Path = Path("data/processed/gutenberg/expansion"),
    expansion_val: Path = Path("data/audits/gutenberg/expansion/validation_summary.json"),
    output_path: Path = Path("data/audits/gutenberg/corpus_inventory.json"),
) -> dict[str, Any]:
    books: list[dict[str, Any]] = []
    seen_ids: set[int] = set()
    clean_hashes: Counter[str] = Counter()

    groups = (
        ("baseline", baseline_raw, baseline_clean, baseline_val),
        ("expansion", expansion_raw, expansion_clean, expansion_val),
    )
    for group_name, r_dir, c_dir, v_path in groups:
        acq_path = r_dir / "acquisition_manifest.json"
        if not acq_path.is_file():
            continue
        acq = json.loads(acq_path.read_text(encoding="utf-8"))
        val_map: dict[int, dict[str, Any]] = {}
        if v_path.is_file():
            v_data = json.loads(v_path.read_text(encoding="utf-8"))
            val_map = {int(b["gutenberg_id"]): b for b in v_data.get("books", [])}

        for entry in acq.get("books", []):
            gid = int(entry["gutenberg_id"])
            if gid in seen_ids:
                raise ValueError(f"Duplicate Gutenberg ID detected in inventory: {gid}")
            seen_ids.add(gid)

            fname = entry["filename"]
            r_file = r_dir / fname
            c_file = c_dir / fname
            raw_exists = r_file.is_file()
            clean_exists = c_file.is_file()

            raw_bytes = r_file.stat().st_size if raw_exists else 0
            clean_bytes = c_file.stat().st_size if clean_exists else 0
            raw_sha = _sha256_file(r_file) if raw_exists else None
            clean_sha = _sha256_file(c_file) if clean_exists else None
            if clean_sha:
                clean_hashes[clean_sha] += 1

            clean_words = 0
            clean_chars = 0
            replacement_chars = 0
            if clean_exists:
                text = c_file.read_text(encoding="utf-8")
                clean_chars = len(text)
                clean_words = len(_WORD_RE.findall(text))
                replacement_chars = text.count("\ufffd")

            v_info = val_map.get(gid, {})
            books.append(
                {
                    "group": group_name,
                    "gutenberg_id": gid,
                    "title": entry.get("title"),
                    "filename": fname,
                    "source_url": entry.get("source_url"),
                    "raw_exists": raw_exists,
                    "raw_size_bytes": raw_bytes,
                    "raw_sha256": raw_sha,
                    "cleaned_exists": clean_exists,
                    "cleaned_size_bytes": clean_bytes,
                    "cleaned_sha256": clean_sha,
                    "cleaned_words": clean_words,
                    "cleaned_chars": clean_chars,
                    "replacement_chars": replacement_chars,
                    "validation_passed": bool(v_info.get("passed", False)),
                    "word_retention_pct": v_info.get("word_retention_vs_body_pct"),
                    "copyright_review_status": entry.get(
                        "copyright_review_status", "human_legal_review_required"
                    ),
                    "approved_for_commercial_training": False,
                }
            )

    dup_clean_hashes = sum(c - 1 for c in clean_hashes.values() if c > 1)
    baseline_books = [b for b in books if b["group"] == "baseline"]
    expansion_books = [b for b in books if b["group"] == "expansion"]
    total_clean_words = sum(b["cleaned_words"] for b in books)
    total_clean_chars = sum(b["cleaned_chars"] for b in books)

    inventory: dict[str, Any] = {
        "schema_version": 1,
        "total_unique_books": len(books),
        "baseline_book_count": len(baseline_books),
        "expansion_book_count": len(expansion_books),
        "all_validated_passed": all(b["validation_passed"] for b in books),
        "duplicate_cleaned_sha256_count": dup_clean_hashes,
        "total_replacement_chars": sum(b["replacement_chars"] for b in books),
        "total_raw_bytes": sum(b["raw_size_bytes"] for b in books),
        "total_cleaned_bytes": sum(b["cleaned_size_bytes"] for b in books),
        "total_cleaned_chars": total_clean_chars,
        "total_cleaned_words": total_clean_words,
        "estimated_tokens_approx": int(round(total_clean_words * 1.3)),
        "copyright_review_status": "human_legal_review_required",
        "approved_for_commercial_training": False,
        "books": books,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    return inventory


def main() -> int:
    inv = build_inventory()
    print(
        f"Inventory: unique_books={inv['total_unique_books']} "
        f"(baseline={inv['baseline_book_count']}, expansion={inv['expansion_book_count']}) | "
        f"passed={inv['all_validated_passed']} | "
        f"clean_words={inv['total_cleaned_words']:,} | "
        f"est_tokens={inv['estimated_tokens_approx']:,} | "
        f"dup_hashes={inv['duplicate_cleaned_sha256_count']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
