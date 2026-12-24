"""Independent read-only validator comparing cleaned Gutenberg books against raw files."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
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
_CHAPTER_RE = re.compile(r"^\s*(?:CHAPTER|Chapter|LETTER|Letter)\s+[IVXLCDM\d]+\b", re.M)
_COPYRIGHT_1894_RE = re.compile(r"Copyright\s+1894\s+by\s+George\s+Allen", re.I)
_BOILERPLATE_RE = re.compile(
    r"(?:START OF (?:THE|THIS) PROJECT GUTENBERG|END OF (?:THE|THIS) PROJECT GUTENBERG|"
    r"Project Gutenberg Literary Archive Foundation|FULL PROJECT GUTENBERG LICENSE)",
    re.I,
)
_WORD_RE = re.compile(r"[A-Za-z']+")
_QUOTE_CHARS = ('"', "\u201c", "\u201d")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _extract_raw_body(raw_text: str) -> str:
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    s = _START_MARKER_RE.search(text)
    e = _END_MARKER_RE.search(text)
    start = s.end() if s else 0
    end = e.start() if e else len(text)
    return text[start:end]


def _split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def validate_pair(
    raw_text: str,
    cleaned_text: str,
    book_meta: dict[str, Any],
    raw_bytes: bytes,
    cleaned_bytes: bytes,
    sample_passages: int = 20,
    seed: int = 42,
) -> dict[str, Any]:
    raw_body = _extract_raw_body(raw_text)
    raw_body_words = len(_WORD_RE.findall(raw_body))
    raw_total_words = len(_WORD_RE.findall(raw_text))
    cleaned_words = len(_WORD_RE.findall(cleaned_text))

    raw_body_chars = len(raw_body.strip())
    cleaned_chars = len(cleaned_text.strip())

    raw_paras = _split_paragraphs(raw_body)
    cleaned_paras = _split_paragraphs(cleaned_text)

    raw_chapters = len(_CHAPTER_RE.findall(raw_body))
    cleaned_chapters = len(_CHAPTER_RE.findall(cleaned_text))

    raw_quotes = sum(raw_body.count(ch) for ch in _QUOTE_CHARS)
    cleaned_quotes = sum(cleaned_text.count(ch) for ch in _QUOTE_CHARS)

    remaining_boilerplate = len(_BOILERPLATE_RE.findall(cleaned_text))
    remaining_1894 = len(_COPYRIGHT_1894_RE.findall(cleaned_text))
    replacement_chars = cleaned_text.count("\ufffd")

    # Sample >= 20 passages from cleaned output and confirm exact substring match in raw body.
    rng = random.Random(seed)
    eligible = [p for p in cleaned_paras if len(p) >= 20]
    chosen = rng.sample(eligible, min(sample_passages, len(eligible))) if eligible else []
    raw_body_norm = re.sub(r"\s+", " ", raw_body)
    matched_passages = 0
    unmatched_snippets: list[str] = []
    for p in chosen:
        p_norm = re.sub(r"\s+", " ", p)
        if p_norm in raw_body_norm:
            matched_passages += 1
        else:
            unmatched_snippets.append(p_norm[:120])

    # Check sentence ending integrity (allow standalone "THE END" or "FINIS").
    cleaned_stripped = cleaned_text.strip()
    last_line = cleaned_stripped.splitlines()[-1].strip() if cleaned_stripped else ""
    last_tail = cleaned_stripped.rstrip("\"'”’)]}*_")
    is_literary_end = bool(re.fullmatch(r"(?:THE\s+END|FINIS)\.?", last_line, re.I))
    ends_cleanly = is_literary_end or (bool(last_tail) and last_tail[-1] in ".!?:;")

    word_ret_body = round((cleaned_words / raw_body_words) * 100.0, 2) if raw_body_words else 0.0
    word_ret_total = (
        round((cleaned_words / raw_total_words) * 100.0, 2) if raw_total_words else 0.0
    )
    char_ret_body = round((cleaned_chars / raw_body_chars) * 100.0, 2) if raw_body_chars else 0.0
    para_ret = round((len(cleaned_paras) / len(raw_paras)) * 100.0, 2) if raw_paras else 0.0

    # Flag suspicious excessive deletion if body word retention < 98%.
    suspicious_deletion = word_ret_body < 98.0

    input_sha = sha256_bytes(raw_bytes)
    output_sha = sha256_bytes(cleaned_bytes)
    sha_input_ok = input_sha == book_meta.get("input_sha256")
    sha_output_ok = output_sha == book_meta.get("output_sha256")

    passed = (
        sha_input_ok
        and sha_output_ok
        and replacement_chars == 0
        and remaining_boilerplate == 0
        and remaining_1894 == 0
        and cleaned_chapters == raw_chapters
        and cleaned_quotes == raw_quotes
        and matched_passages == len(chosen)
        and ends_cleanly
        and not suspicious_deletion
    )

    return {
        "gutenberg_id": book_meta.get("gutenberg_id"),
        "title": book_meta.get("title"),
        "filename": book_meta.get("filename"),
        "passed": passed,
        "input_sha256_match": sha_input_ok,
        "output_sha256_match": sha_output_ok,
        "utf8_valid": True,
        "replacement_chars": replacement_chars,
        "raw_total_words": raw_total_words,
        "raw_body_words": raw_body_words,
        "cleaned_words": cleaned_words,
        "word_retention_vs_body_pct": word_ret_body,
        "word_retention_vs_total_pct": word_ret_total,
        "char_retention_vs_body_pct": char_ret_body,
        "raw_paragraphs": len(raw_paras),
        "cleaned_paragraphs": len(cleaned_paras),
        "paragraph_retention_pct": para_ret,
        "raw_chapters": raw_chapters,
        "cleaned_chapters": cleaned_chapters,
        "raw_quote_chars": raw_quotes,
        "cleaned_quote_chars": cleaned_quotes,
        "remaining_boilerplate_hits": remaining_boilerplate,
        "remaining_1894_copyright_hits": remaining_1894,
        "sampled_passages": len(chosen),
        "matched_passages": matched_passages,
        "unmatched_snippets": unmatched_snippets,
        "ends_cleanly": ends_cleanly,
        "suspicious_excessive_deletion": suspicious_deletion,
    }


def run_validation(
    cleaning_summary_path: Path,
    output_path: Path,
    sample_passages: int = 20,
    seed: int = 42,
) -> dict[str, Any]:
    if not cleaning_summary_path.is_file():
        raise FileNotFoundError(f"Cleaning summary not found: {cleaning_summary_path}")
    cleaning_summary = json.loads(cleaning_summary_path.read_text(encoding="utf-8"))

    books_out: list[dict[str, Any]] = []
    for meta in cleaning_summary.get("books", []):
        raw_path = Path(meta["input_path"])
        cleaned_path = Path(meta["output_path"])
        if not raw_path.is_file() or not cleaned_path.is_file():
            books_out.append(
                {
                    "gutenberg_id": meta.get("gutenberg_id"),
                    "filename": meta.get("filename"),
                    "passed": False,
                    "error": "Missing raw or cleaned file.",
                }
            )
            continue

        raw_bytes = raw_path.read_bytes()
        cleaned_bytes = cleaned_path.read_bytes()
        raw_text = raw_bytes.decode("utf-8")
        cleaned_text = cleaned_bytes.decode("utf-8")

        books_out.append(
            validate_pair(
                raw_text=raw_text,
                cleaned_text=cleaned_text,
                book_meta=meta,
                raw_bytes=raw_bytes,
                cleaned_bytes=cleaned_bytes,
                sample_passages=sample_passages,
                seed=seed,
            )
        )

    summary = {
        "schema_version": 1,
        "seed": seed,
        "sample_passages_per_book": sample_passages,
        "all_passed": all(b.get("passed", False) for b in books_out),
        "total_books": len(books_out),
        "books": books_out,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independently validate cleaned Gutenberg books against raw files."
    )
    parser.add_argument(
        "--cleaning-summary",
        type=Path,
        default=Path("data/audits/gutenberg/cleaning_summary.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/gutenberg/validation_summary.json"),
    )
    parser.add_argument("--sample-passages", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    summary = run_validation(
        args.cleaning_summary,
        args.output,
        sample_passages=args.sample_passages,
        seed=args.seed,
    )
    for b in summary["books"]:
        print(
            f"[{'PASS' if b['passed'] else 'FAIL'}] id={b['gutenberg_id']} | "
            f"word_ret={b.get('word_retention_vs_body_pct')}% | "
            f"para_ret={b.get('paragraph_retention_pct')}% | "
            f"chapters={b.get('raw_chapters')}->{b.get('cleaned_chapters')} | "
            f"quotes={b.get('raw_quote_chars')}->{b.get('cleaned_quote_chars')} | "
            f"passages={b.get('matched_passages')}/{b.get('sampled_passages')} | "
            f"boilerplate={b.get('remaining_boilerplate_hits')} | "
            f"c1894={b.get('remaining_1894_copyright_hits')}"
        )
    print(f"Saved validation summary to {args.output}")
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
