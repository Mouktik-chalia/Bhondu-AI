"""Conservative, deterministic cleaner for the 3 audited Project Gutenberg books.

Defaults to ``dry-run`` mode; requires explicit ``--execute`` to write cleaned
copies under ``data/processed/gutenberg/`` and metadata under
``data/audits/gutenberg/cleaning_summary.json``. Original raw files are never
modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from collections.abc import Sequence
from pathlib import Path
from typing import Any

_START_MARKER_RE = re.compile(
    r"^\*{3}\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*{3}\s*$",
    re.I | re.M,
)
_END_MARKER_RE = re.compile(
    r"^\*{3}\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*{3}\s*$",
    re.I | re.M,
)
_COPYRIGHT_CAPTION_RE = re.compile(
    r"^\s*\[\s*_?Copyright\s+1894\s+by\s+George\s+Allen\.?_?\s*\]+\s*$",
    re.I,
)
# Matches inline or multiline-wrapped "[_Copyright 1894 by George\nAllen._]" spans
# without deleting surrounding literary text or illustration captions.
_INLINE_COPYRIGHT_1894_RE = re.compile(
    r"[ \t]*\[\s*_?Copyright\s+1894\s+by\s+George\s+Allen\.?_?\s*\]",
    re.I,
)
_WORD_RE = re.compile(r"[A-Za-z']+")
_EXCESS_BLANK_LINES_RE = re.compile(r"\n{3,}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_gutenberg_text(raw_text: str) -> tuple[str, dict[str, Any]]:
    """Conservatively strip Gutenberg boilerplate and 1894 copyright captions only.

    Preserves chapter titles, dialogue, punctuation, poetry, letters, scene
    dividers, and legitimate repeated literary refrains.
    """
    removals: dict[str, int] = {
        "gutenberg_header_chars": 0,
        "gutenberg_footer_chars": 0,
        "copyright_caption_lines": 0,
    }
    warnings: list[str] = []

    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = unicodedata.normalize("NFC", text)

    start_match = _START_MARKER_RE.search(text)
    if start_match is not None:
        removals["gutenberg_header_chars"] = start_match.end()
        text = text[start_match.end() :]
    else:
        warnings.append("Missing Project Gutenberg START marker; header not stripped.")

    end_match = _END_MARKER_RE.search(text)
    if end_match is not None:
        removals["gutenberg_footer_chars"] = len(text) - end_match.start()
        text = text[: end_match.start()]
    else:
        warnings.append("Missing Project Gutenberg END marker; footer not stripped.")

    # Remove only clearly identified non-literary 1894 copyright caption lines.
    kept_lines: list[str] = []
    for line in text.split("\n"):
        if _COPYRIGHT_CAPTION_RE.match(line):
            removals["copyright_caption_lines"] += 1
            continue
        # Trim trailing spaces only; preserve leading indentation for poetry/letters.
        kept_lines.append(line.rstrip(" \t"))

    cleaned = "\n".join(kept_lines)

    # Also remove any inline or multiline-wrapped 1894 George Allen caption span
    # while preserving surrounding illustration context and literary text.
    cleaned, inline_removed = _INLINE_COPYRIGHT_1894_RE.subn("", cleaned)
    removals["copyright_caption_lines"] += inline_removed

    cleaned = _EXCESS_BLANK_LINES_RE.sub("\n\n", cleaned).strip() + "\n"

    before_words = len(_WORD_RE.findall(raw_text))
    after_words = len(_WORD_RE.findall(cleaned))

    stats: dict[str, Any] = {
        "before_chars": len(raw_text),
        "after_chars": len(cleaned),
        "before_words": before_words,
        "after_words": after_words,
        "chars_removed": len(raw_text) - len(cleaned),
        "words_removed": before_words - after_words,
        "removals": removals,
        "warnings": warnings,
    }
    return cleaned, stats


def process_books(
    raw_dir: Path,
    manifest_path: Path,
    output_dir: Path,
    summary_path: Path,
    execute: bool = False,
) -> dict[str, Any]:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Acquisition manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    books = manifest.get("books", [])

    results: list[dict[str, Any]] = []
    for meta in books:
        src_path = raw_dir / meta["filename"]
        if not src_path.is_file():
            results.append(
                {
                    "gutenberg_id": meta.get("gutenberg_id"),
                    "filename": meta.get("filename"),
                    "status": "missing_raw_file",
                }
            )
            continue

        raw_bytes = src_path.read_bytes()
        input_sha = sha256_bytes(raw_bytes)
        raw_text = raw_bytes.decode("utf-8")

        cleaned_text, stats = clean_gutenberg_text(raw_text)
        cleaned_bytes = cleaned_text.encode("utf-8")
        output_sha = sha256_bytes(cleaned_bytes)

        dst_path = output_dir / meta["filename"]
        if execute:
            output_dir.mkdir(parents=True, exist_ok=True)
            dst_path.write_bytes(cleaned_bytes)

        # Guarantee raw file was untouched.
        if sha256_bytes(src_path.read_bytes()) != input_sha:
            raise RuntimeError(f"Raw file integrity changed unexpectedly: {src_path}")

        results.append(
            {
                "gutenberg_id": meta.get("gutenberg_id"),
                "title": meta.get("title"),
                "filename": meta.get("filename"),
                "status": "cleaned" if execute else "dry_run",
                "input_path": str(src_path),
                "output_path": str(dst_path),
                "input_sha256": input_sha,
                "output_sha256": output_sha,
                "copyright_review_status": meta.get("copyright_review_status"),
                "approved_for_training": False,
                **stats,
            }
        )

    summary: dict[str, Any] = {
        "schema_version": 1,
        "mode": "execute" if execute else "dry_run",
        "raw_dir": str(raw_dir),
        "output_dir": str(output_dir),
        "total_books": len(results),
        "books": results,
    }
    if execute:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Conservatively clean the 3 audited Project Gutenberg books. "
            "Runs in dry-run mode by default; pass --execute to write cleaned files."
        )
    )
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/gutenberg"))
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/raw/gutenberg/acquisition_manifest.json"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/gutenberg"))
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("data/audits/gutenberg/cleaning_summary.json"),
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Explicitly write cleaned copies and cleaning_summary.json (default is dry-run).",
    )
    args = parser.parse_args(argv)
    summary = process_books(
        raw_dir=args.raw_dir,
        manifest_path=args.manifest,
        output_dir=args.output_dir,
        summary_path=args.summary,
        execute=args.execute,
    )
    print(f"Mode: {summary['mode'].upper()} | Books: {summary['total_books']}")
    for b in summary["books"]:
        if b["status"] == "missing_raw_file":
            print(f"[MISSING] id={b['gutenberg_id']} {b['filename']}")
            continue
        rem = b["removals"]
        print(
            f"[{b['status']}] id={b['gutenberg_id']} | "
            f"words: {b['before_words']:,} -> {b['after_words']:,} | "
            f"chars: {b['before_chars']:,} -> {b['after_chars']:,} | "
            f"header={rem['gutenberg_header_chars']:,}c, "
            f"footer={rem['gutenberg_footer_chars']:,}c, "
            f"captions={rem['copyright_caption_lines']}"
        )
    if args.execute:
        print(f"Saved cleaning summary to {args.summary}")
    else:
        print("Dry-run complete. Re-run with --execute to write cleaned files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
