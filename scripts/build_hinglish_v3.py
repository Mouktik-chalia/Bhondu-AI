"""Assemble Phase 33 natural Roman Hinglish pilot (1,000 examples) from category files.

Reads the 10 curated JSONL category files in
``data/synthetic/hinglish/v3_categories/``, validates exact counts, Roman
script compliance, absence of PII, and multi-turn structure, and writes:
  - ``data/synthetic/hinglish/pilot_1000_v3.jsonl``
  - ``data/synthetic/hinglish/pilot_1000_v3_metadata.json``

HONESTY NOTE:
  Every record is explicitly labelled ``origin="synthetic"``,
  ``is_human_written=False``, and ``generation_method="model_assisted_authoring_v3"``.
  Does NOT approve any dataset or modify ``data/manifest.json``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

EXPECTED_CATEGORIES: tuple[str, ...] = (
    "casual_daily",
    "friend_to_friend",
    "qa_detailed",
    "explanations_teaching",
    "college_student",
    "tech_programming",
    "shopping_money",
    "problem_solving",
    "multi_turn",
    "code_switching",
)

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip())


def build_v3_pilot(
    categories_dir: Path,
    output_jsonl: Path,
    output_meta: Path,
    expected_per_category: int = 100,
    seed: int = 42,
) -> dict[str, Any]:
    """Assemble and validate the 1,000-row Phase 33 Roman Hinglish pilot."""
    now_iso = datetime.now(UTC).isoformat()
    records: list[dict[str, Any]] = []
    category_counts: Counter[str] = Counter()
    turn_counts: Counter[int] = Counter()
    total_words = 0

    for category in EXPECTED_CATEGORIES:
        src_path = categories_dir / f"{category}.jsonl"
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing category file: {src_path}")

        rows: list[dict[str, Any]] = []
        with src_path.open("r", encoding="utf-8") as handle:
            for line_no, raw_line in enumerate(handle, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON in {src_path.name}:{line_no}: {exc}") from exc
                if not isinstance(item, dict):
                    raise ValueError(f"Expected object in {src_path.name}:{line_no}")
                rows.append(item)

        if len(rows) != expected_per_category:
            raise ValueError(
                f"Category '{category}' expected {expected_per_category} rows, got {len(rows)}."
            )

        for idx, item in enumerate(rows, start=1):
            u = _clean_text(str(item.get("u", "")))
            a = _clean_text(str(item.get("a", "")))
            if not u or not a:
                raise ValueError(f"Empty u/a in {category} row {idx}.")

            if category == "multi_turn":
                u2 = _clean_text(str(item.get("u2", "")))
                a2 = _clean_text(str(item.get("a2", "")))
                if not u2 or not a2:
                    raise ValueError(f"Empty u2/a2 in multi_turn row {idx}.")
                full_text = f"User: {u}\nAssistant: {a}\nUser: {u2}\nAssistant: {a2}"
                turns = [
                    {"role": "user", "content": u},
                    {"role": "assistant", "content": a},
                    {"role": "user", "content": u2},
                    {"role": "assistant", "content": a2},
                ]
                turn_count = 2
            else:
                full_text = f"User: {u}\nAssistant: {a}"
                turns = [
                    {"role": "user", "content": u},
                    {"role": "assistant", "content": a},
                ]
                turn_count = 1

            if _DEVANAGARI_RE.search(full_text):
                raise ValueError(f"Devanagari detected in {category} row {idx}.")
            if _EMAIL_RE.search(full_text) or _PHONE_RE.search(full_text):
                raise ValueError(f"PII pattern detected in {category} row {idx}.")

            rec_id = f"hg_v3_{category}_{idx:03d}"
            text_hash = hashlib.sha256(full_text.encode("utf-8")).hexdigest()
            wc = len(_WORD_RE.findall(full_text))
            total_words += wc

            records.append(
                {
                    "id": rec_id,
                    "category": category,
                    "user": u,
                    "assistant": a,
                    "turns": turns,
                    "text": full_text,
                    "turn_count": turn_count,
                    "word_count": wc,
                    "language": "roman_hinglish",
                    "script": "latin",
                    "origin": "synthetic",
                    "is_human_written": False,
                    "generation_method": "model_assisted_authoring_v3",
                    "seed": seed,
                    "created_at": now_iso,
                    "content_sha256": text_hash,
                    "license_name": "first_party_synthetic_unapproved",
                    "approval_status": "pending_review",
                }
            )
            category_counts[category] += 1
            turn_counts[turn_count] += 1

    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    with output_jsonl.open("w", encoding="utf-8", newline="\n") as handle:
        for rec in records:
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")

    file_sha256 = hashlib.sha256(output_jsonl.read_bytes()).hexdigest()
    unique_texts = len({r["text"] for r in records})

    metadata: dict[str, Any] = {
        "schema_version": 3,
        "dataset_file": str(output_jsonl).replace("\\", "/"),
        "dataset_sha256": file_sha256,
        "total_records": len(records),
        "unique_exact_texts": unique_texts,
        "total_words": total_words,
        "category_counts": dict(category_counts),
        "turn_counts": {str(k): v for k, v in sorted(turn_counts.items())},
        "origin": "synthetic",
        "is_human_written": False,
        "generation_method": "model_assisted_authoring_v3",
        "honesty_note": (
            "All records are AI-generated synthetic data authored for Bhondu AI Phase 33. "
            "They are NOT human-written conversations and are NOT approved for commercial training."
        ),
        "seed": seed,
        "created_at": now_iso,
        "approval_status": "pending_review",
        "approved_for_commercial_training": False,
    }
    output_meta.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Phase 33 Roman Hinglish v3 pilot.")
    parser.add_argument(
        "--categories-dir",
        type=Path,
        default=Path("data/synthetic/hinglish/v3_categories"),
    )
    parser.add_argument(
        "--output-jsonl",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_1000_v3.jsonl"),
    )
    parser.add_argument(
        "--output-meta",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_1000_v3_metadata.json"),
    )
    parser.add_argument("--expected-per-category", type=int, default=100)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    meta = build_v3_pilot(
        categories_dir=args.categories_dir,
        output_jsonl=args.output_jsonl,
        output_meta=args.output_meta,
        expected_per_category=args.expected_per_category,
        seed=args.seed,
    )
    print(
        f"Built v3 | total={meta['total_records']} | unique={meta['unique_exact_texts']} | "
        f"words={meta['total_words']:,} | sha256={meta['dataset_sha256'][:16]}..."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
