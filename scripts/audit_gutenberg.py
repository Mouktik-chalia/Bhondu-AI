"""Read-only quality audit for acquired Project Gutenberg raw text files.

Verifies file existence, byte size, SHA-256 against ``acquisition_manifest.json``,
strict UTF-8 decoding, Gutenberg START/END markers (detected only — NOT removed),
encoding anomalies, duplicate paragraphs, repeated header/boilerplate lines, and
basic word/character/paragraph statistics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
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
_WORD_RE = re.compile(r"[A-Za-z']+")
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_META_TITLE_RE = re.compile(r"^Title:\s*(.+)$", re.M)
_META_AUTHOR_RE = re.compile(r"^Author:\s*(.+)$", re.M)


def compute_sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_book_text(
    text: str,
    book_meta: dict[str, Any],
    actual_bytes: int,
    actual_sha256: str,
) -> dict[str, Any]:
    """Audit one decoded Gutenberg book without modifying its content."""
    expected_bytes = book_meta.get("size_bytes")
    expected_sha = book_meta.get("sha256")

    start_match = _START_MARKER_RE.search(text)
    end_match = _END_MARKER_RE.search(text)
    has_start = start_match is not None
    has_end = end_match is not None

    header_chars = start_match.end() if start_match else 0
    footer_chars = (len(text) - end_match.start()) if end_match else 0
    body_start = start_match.end() if start_match else 0
    body_end = end_match.start() if end_match else len(text)
    body_text = text[body_start:body_end] if body_end > body_start else ""

    title_match = _META_TITLE_RE.search(text[: min(len(text), 4000)])
    author_match = _META_AUTHOR_RE.search(text[: min(len(text), 4000)])

    replacement_chars = text.count("\ufffd")
    control_chars = len(_CONTROL_CHAR_RE.findall(text))
    nul_bytes = text.count("\x00")

    paragraphs = [p.strip() for p in re.split(r"\r?\n\s*\r?\n", body_text) if p.strip()]
    para_norm = [re.sub(r"\s+", " ", p.lower()) for p in paragraphs]
    para_counts = Counter(para_norm)
    dup_paragraphs = sum(c - 1 for c in para_counts.values() if c > 1)
    long_dup_paragraphs = sum(
        c - 1 for p, c in para_counts.items() if c > 1 and len(p) >= 60
    )

    lines = [ln.strip() for ln in body_text.splitlines() if ln.strip()]
    repeated_lines = [
        (ln, cnt)
        for ln, cnt in Counter(lines).most_common(10)
        if cnt >= 3 and len(ln) >= 20
    ]

    all_words = _WORD_RE.findall(text)
    body_words = _WORD_RE.findall(body_text)
    unique_body_words = {w.lower() for w in body_words}
    avg_word_len = (
        round(sum(len(w) for w in body_words) / len(body_words), 2) if body_words else 0.0
    )

    return {
        "gutenberg_id": book_meta.get("gutenberg_id"),
        "expected_title": book_meta.get("title"),
        "detected_title": title_match.group(1).strip() if title_match else None,
        "detected_author": author_match.group(1).strip() if author_match else None,
        "filename": book_meta.get("filename"),
        "source_url": book_meta.get("source_url"),
        "file_exists": True,
        "actual_size_bytes": actual_bytes,
        "expected_size_bytes": expected_bytes,
        "size_matches_manifest": actual_bytes == expected_bytes,
        "actual_sha256": actual_sha256,
        "expected_sha256": expected_sha,
        "sha256_matches_manifest": actual_sha256 == expected_sha,
        "utf8_valid": True,
        "has_gutenberg_start_marker": has_start,
        "has_gutenberg_end_marker": has_end,
        "header_chars_detected": header_chars,
        "footer_chars_detected": footer_chars,
        "total_chars": len(text),
        "body_chars": len(body_text),
        "total_words": len(all_words),
        "body_words": len(body_words),
        "unique_body_words": len(unique_body_words),
        "type_token_ratio": (
            round(len(unique_body_words) / len(body_words), 4) if body_words else 0.0
        ),
        "avg_body_word_length": avg_word_len,
        "paragraph_count": len(paragraphs),
        "duplicate_paragraphs_total": dup_paragraphs,
        "duplicate_paragraphs_long_60plus": long_dup_paragraphs,
        "replacement_char_count": replacement_chars,
        "control_char_count": control_chars,
        "nul_char_count": nul_bytes,
        "repeated_long_lines": repeated_lines,
        "copyright_review_status": book_meta.get("copyright_review_status"),
        "approved_for_training": book_meta.get("approved_for_training"),
    }


def run_audit(
    raw_dir: Path,
    manifest_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Acquisition manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    books = manifest.get("books", [])

    results: list[dict[str, Any]] = []
    for meta in books:
        file_path = raw_dir / meta["filename"]
        if not file_path.is_file():
            results.append(
                {
                    "gutenberg_id": meta.get("gutenberg_id"),
                    "filename": meta.get("filename"),
                    "file_exists": False,
                }
            )
            continue
        raw_bytes = file_path.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        text = raw_bytes.decode("utf-8")
        results.append(
            audit_book_text(
                text=text,
                book_meta=meta,
                actual_bytes=len(raw_bytes),
                actual_sha256=sha,
            )
        )

    summary: dict[str, Any] = {
        "schema_version": 1,
        "raw_dir": str(raw_dir),
        "manifest_path": str(manifest_path),
        "total_books": len(results),
        "books": results,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only quality audit for raw Project Gutenberg text files."
    )
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw/gutenberg"))
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/raw/gutenberg/acquisition_manifest.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/gutenberg/audit_summary.json"),
    )
    args = parser.parse_args(argv)
    summary = run_audit(args.raw_dir, args.manifest, args.output)
    for b in summary["books"]:
        if not b.get("file_exists"):
            print(f"[MISSING] id={b['gutenberg_id']} file={b['filename']}")
            continue
        print(
            f"[OK] id={b['gutenberg_id']} | bytes={b['actual_size_bytes']:,} | "
            f"sha_match={b['sha256_matches_manifest']} | "
            f"markers=({b['has_gutenberg_start_marker']},{b['has_gutenberg_end_marker']}) | "
            f"body_words={b['body_words']:,} | paras={b['paragraph_count']:,} | "
            f"dups_60+={b['duplicate_paragraphs_long_60plus']} | "
            f"repl_chars={b['replacement_char_count']}"
        )
    print(f"Saved audit summary to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
