"""Unified English + synthetic Roman Hinglish staging pipeline (Phase 31).

Combines cleaned English paragraphs (read-only) with clearly labelled synthetic
Roman Hinglish examples into a STAGING directory with deterministic 80/10/10
splits and **measured** language ratios.

Does NOT modify ``data/manifest.json`` or approve any dataset for commercial
training.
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

from bhondu_ai.data.pipeline import deduplicate_exact, normalize_text, split_train_val_test

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")
_HINGLISH_MARKERS: frozenset[str] = frozenset(
    {
        "kya",
        "hai",
        "hain",
        "haan",
        "nahi",
        "mein",
        "ko",
        "ke",
        "ka",
        "ki",
        "yaar",
        "bhai",
        "aaj",
        "kal",
        "thoda",
        "bahut",
        "bohot",
        "aur",
        "bata",
        "kar",
        "karo",
        "raha",
        "rahi",
        "hoti",
        "hota",
        "wala",
        "liye",
        "kaise",
        "kyun",
        "samajh",
        "matlab",
        "seekhna",
        "aasaan",
    }
)


def classify_language_script(text: str) -> str:
    """Classify a text record as devanagari_rejected, english, roman_hinglish, or mixed."""
    if _DEVANAGARI_RE.search(text):
        return "devanagari_rejected"
    words = [w.lower() for w in _WORD_RE.findall(text)]
    if not words:
        return "invalid_empty"
    hg_hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    ratio = hg_hits / len(words)
    if hg_hits == 0:
        return "english"
    if ratio >= 0.12:
        return "roman_hinglish"
    return "mixed"


def _load_english_paragraphs(
    dirs: Sequence[Path], max_records: int | None = None
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for d in dirs:
        if not d.is_dir():
            continue
        for txt_path in sorted(d.glob("*.txt")):
            content = txt_path.read_text(encoding="utf-8")
            for para in re.split(r"\n\s*\n", content):
                cleaned = normalize_text(para)
                if len(cleaned) < 40:
                    continue
                records.append(
                    {
                        "text": cleaned,
                        "source": txt_path.name,
                        "origin": "gutenberg_cleaned_unapproved",
                        "license_status": "human_legal_review_required",
                    }
                )
                if max_records is not None and len(records) >= max_records:
                    return records
    return records


def _load_hinglish_records(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"Hinglish JSONL not found: {path}")
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            records.append(
                {
                    "text": normalize_text(str(row["text"])),
                    "source": row["id"],
                    "origin": row.get("origin", "synthetic"),
                    "license_status": row.get("approval_status", "pending_review"),
                }
            )
    return records


def prepare_bilingual_staging(
    english_dirs: Sequence[Path],
    hinglish_jsonl: Path,
    output_dir: Path,
    seed: int = 42,
    train_split: float = 0.8,
    val_split: float = 0.1,
    test_split: float = 0.1,
) -> dict[str, Any]:
    raw_en = _load_english_paragraphs(english_dirs)
    raw_hg = _load_hinglish_records(hinglish_jsonl)
    combined_raw = raw_en + raw_hg

    accepted_records: list[dict[str, Any]] = []
    rejected_counts: Counter[str] = Counter()
    lang_counts: Counter[str] = Counter()
    lang_words: Counter[str] = Counter()

    for rec in combined_raw:
        text = rec["text"]
        if len(text) < 20:
            rejected_counts["too_short"] += 1
            continue
        cls = classify_language_script(text)
        if cls == "devanagari_rejected":
            rejected_counts["devanagari_rejected"] += 1
            continue
        if cls == "invalid_empty":
            rejected_counts["invalid_empty"] += 1
            continue
        enriched = dict(rec)
        enriched["language_class"] = cls
        accepted_records.append(enriched)

    # Exact deduplication BEFORE splitting (guaranteed zero cross-split leakage).
    unique_texts, dup_count = deduplicate_exact([r["text"] for r in accepted_records])
    text_to_rec: dict[str, dict[str, Any]] = {}
    for r in accepted_records:
        text_to_rec.setdefault(r["text"], r)
    unique_records = [text_to_rec[t] for t in unique_texts]

    for r in unique_records:
        cls = r["language_class"]
        lang_counts[cls] += 1
        lang_words[cls] += len(_WORD_RE.findall(r["text"]))

    total_words = sum(lang_words.values())
    word_ratios = {
        cls: round((cnt / total_words) * 100.0, 2) if total_words else 0.0
        for cls, cnt in lang_words.items()
    }

    # Deterministic 80/10/10 split.
    keys = [hashlib.sha256(r["text"].encode("utf-8")).hexdigest() for r in unique_records]
    key_to_rec = dict(zip(keys, unique_records, strict=True))
    train_k, val_k, test_k = split_train_val_test(
        keys,
        train_split=train_split,
        val_split=val_split,
        test_split=test_split,
        seed=seed,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    split_stats: dict[str, dict[str, int]] = {}
    for split_name, split_keys in (("train", train_k), ("val", val_k), ("test", test_k)):
        out_path = output_dir / f"{split_name}.jsonl"
        words_in_split = 0
        with out_path.open("w", encoding="utf-8", newline="\n") as handle:
            for k in split_keys:
                rec = key_to_rec[k]
                words_in_split += len(_WORD_RE.findall(rec["text"]))
                handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
        split_stats[split_name] = {"records": len(split_keys), "words": words_in_split}

    meta: dict[str, Any] = {
        "schema_version": 1,
        "staging_only": True,
        "approved_for_commercial_training": False,
        "seed": seed,
        "input_english_paragraphs": len(raw_en),
        "input_hinglish_records": len(raw_hg),
        "duplicate_records_removed": dup_count,
        "rejected_counts": dict(rejected_counts),
        "unique_records_total": len(unique_records),
        "total_words": total_words,
        "language_record_counts": dict(lang_counts),
        "language_word_counts": dict(lang_words),
        "measured_language_word_pct": word_ratios,
        "target_note": (
            "Provisional target is ~70% English / ~30% Roman Hinglish (actual measured above)."
        ),
        "splits": split_stats,
        "overlap_check": {
            "train_val": len(set(train_k) & set(val_k)),
            "train_test": len(set(train_k) & set(test_k)),
            "val_test": len(set(val_k) & set(test_k)),
        },
    }
    meta_path = output_dir / "bilingual_metadata.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build staging English + synthetic Roman Hinglish 80/10/10 splits."
    )
    parser.add_argument(
        "--hinglish",
        type=Path,
        default=Path("data/synthetic/hinglish/pilot_500.jsonl"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed/bilingual_staging"),
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    meta = prepare_bilingual_staging(
        english_dirs=[
            Path("data/processed/gutenberg"),
            Path("data/processed/gutenberg/expansion"),
        ],
        hinglish_jsonl=args.hinglish,
        output_dir=args.output_dir,
        seed=args.seed,
    )
    print(
        f"Staging ready | unique={meta['unique_records_total']:,} | "
        f"dups_removed={meta['duplicate_records_removed']} | "
        f"words={meta['total_words']:,} | "
        f"measured_pct={meta['measured_language_word_pct']}"
    )
    print(f"Splits: {meta['splits']} | overlap={meta['overlap_check']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
