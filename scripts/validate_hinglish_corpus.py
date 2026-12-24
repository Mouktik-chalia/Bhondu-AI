"""Validator for Roman Hinglish JSONL corpora (schema, script, PII, duplicates)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REQUIRED_FIELDS: tuple[str, ...] = (
    "id",
    "category",
    "user",
    "assistant",
    "text",
    "language",
    "script",
    "origin",
    "is_human_written",
    "generation_method",
    "seed",
    "created_at",
    "license_name",
    "approval_status",
)
VALID_CATEGORIES: frozenset[str] = frozenset(
    {
        "everyday_conversations",
        "simple_explanations",
        "questions_and_answers",
        "indian_everyday_contexts",
        "technical_educational",
    }
)
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")


def validate_record(record: dict[str, Any]) -> list[str]:
    """Return a list of validation errors for one Hinglish record (empty = valid)."""
    errors: list[str] = []
    missing = [f for f in REQUIRED_FIELDS if f not in record]
    if missing:
        return [f"missing_fields:{','.join(missing)}"]

    if record["category"] not in VALID_CATEGORIES:
        errors.append(f"invalid_category:{record['category']}")
    if record["script"] != "latin":
        errors.append(f"non_latin_script:{record['script']}")
    if record["origin"] == "synthetic" and record["is_human_written"] is not False:
        errors.append("synthetic_falsely_marked_human")

    text = str(record["text"] or "").strip()
    if len(text) < 20:
        errors.append("too_short_text")
    if _DEVANAGARI_RE.search(text):
        errors.append("contains_devanagari")
    if _EMAIL_RE.search(text) or _PHONE_RE.search(text):
        errors.append("contains_pii_pattern")
    return errors


def validate_corpus_file(
    input_path: Path,
    output_path: Path | None = None,
) -> dict[str, Any]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Hinglish corpus file not found: {input_path}")

    with input_path.open("r", encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]

    valid_count = 0
    invalid_count = 0
    duplicate_count = 0
    error_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    seen_hashes: set[str] = set()
    total_words = 0

    for row in rows:
        errs = validate_record(row)
        text = str(row.get("text") or "").strip()
        digest = hashlib.sha256(text.lower().encode("utf-8")).hexdigest()
        if digest in seen_hashes:
            duplicate_count += 1
            errs.append("exact_duplicate")
        else:
            seen_hashes.add(digest)

        if errs:
            invalid_count += 1
            for e in errs:
                error_counts[e] += 1
        else:
            valid_count += 1
            category_counts[row["category"]] += 1
            total_words += len(re.findall(r"[A-Za-z0-9']+", text))

    summary: dict[str, Any] = {
        "schema_version": 1,
        "input_file": str(input_path),
        "total_records": len(rows),
        "valid_records": valid_count,
        "invalid_records": invalid_count,
        "duplicate_records": duplicate_count,
        "total_words": total_words,
        "category_counts": dict(category_counts),
        "error_counts": dict(error_counts),
        "passed": invalid_count == 0 and duplicate_count == 0 and len(rows) > 0,
    }
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Roman Hinglish JSONL corpus.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_500.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/hinglish/validation_summary.json"),
    )
    args = parser.parse_args(argv)
    summary = validate_corpus_file(args.input, args.output)
    print(
        f"[{'PASS' if summary['passed'] else 'FAIL'}] total={summary['total_records']} | "
        f"valid={summary['valid_records']} | invalid={summary['invalid_records']} | "
        f"dups={summary['duplicate_records']} | words={summary['total_words']:,}"
    )
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
