"""Configurable English + Roman Hinglish corpus balancer (Phase 32).

Integrates existing cleaned English staging data with both Hinglish pilots
(500 + 5,000), WITHOUT duplicating examples to inflate language ratios and
WITHOUT silently discarding English records (any pool records excluded by
target ratio are transparently reported).

Does NOT approve any dataset or modify ``data/manifest.json``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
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
        "dekh",
        "rakh",
    }
)


def _classify(text: str) -> str:
    if _DEVANAGARI_RE.search(text):
        return "devanagari_rejected"
    words = [w.lower() for w in _WORD_RE.findall(text)]
    if not words:
        return "invalid_empty"
    hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    if hits == 0:
        return "english"
    if hits / len(words) >= 0.12:
        return "roman_hinglish"
    return "mixed"


def _load_english_dirs(dirs: Sequence[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for d in dirs:
        if not d.is_dir():
            continue
        for path in sorted(d.glob("*.txt")):
            content = path.read_text(encoding="utf-8")
            for para in re.split(r"\n\s*\n", content):
                cleaned = normalize_text(para)
                if len(cleaned) < 40:
                    continue
                rows.append(
                    {
                        "text": cleaned,
                        "source": path.name,
                        "origin": "gutenberg_cleaned_unapproved",
                        "license_status": "human_legal_review_required",
                    }
                )
    return rows


def _load_hinglish_files(paths: Sequence[Path]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for p in paths:
        if not p.is_file():
            raise FileNotFoundError(f"Hinglish file not found: {p}")
        with p.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                rec = json.loads(line)
                rows.append(
                    {
                        "text": normalize_text(str(rec["text"])),
                        "source": rec.get("id", p.name),
                        "origin": rec.get("origin", "synthetic"),
                        "license_status": rec.get("approval_status", "pending_review"),
                    }
                )
    return rows


def balance_corpus(
    english_dirs: Sequence[Path],
    hinglish_files: Sequence[Path],
    output_dir: Path,
    target_english_word_ratio: float = 0.70,
    seed: int = 42,
    use_all_english: bool = False,
) -> dict[str, Any]:
    if not (0.1 <= target_english_word_ratio <= 0.99):
        raise ValueError(
            f"target_english_word_ratio must be in [0.1, 0.99], got {target_english_word_ratio}."
        )

    raw_en = _load_english_dirs(english_dirs)
    raw_hg = _load_hinglish_files(hinglish_files)
    all_raw = raw_en + raw_hg

    rejected: Counter[str] = Counter()
    cleaned_pool: list[dict[str, Any]] = []
    for rec in all_raw:
        text = rec["text"]
        if len(text) < 20:
            rejected["too_short"] += 1
            continue
        cls = _classify(text)
        if cls in ("devanagari_rejected", "invalid_empty"):
            rejected[cls] += 1
            continue
        enriched = dict(rec)
        enriched["language_class"] = cls
        enriched["word_count"] = len(_WORD_RE.findall(text))
        cleaned_pool.append(enriched)

    # Exact deduplication BEFORE balancing and splitting.
    unique_texts, dup_count = deduplicate_exact([r["text"] for r in cleaned_pool])
    by_text: dict[str, dict[str, Any]] = {}
    for r in cleaned_pool:
        by_text.setdefault(r["text"], r)
    unique_pool = [by_text[t] for t in unique_texts]

    en_pool = [r for r in unique_pool if r["language_class"] == "english"]
    hg_pool = [r for r in unique_pool if r["language_class"] in ("roman_hinglish", "mixed")]

    hg_total_words = sum(r["word_count"] for r in hg_pool)
    en_total_words = sum(r["word_count"] for r in en_pool)

    # Never duplicate Hinglish to hit 30%. Instead, when use_all_english=False,
    # transparently select a deterministic English subset sized to match the target
    # word ratio against the REAL Hinglish word pool, and record unused English count.
    rng = random.Random(seed)
    rng.shuffle(en_pool)
    if use_all_english or hg_total_words == 0:
        selected_en = en_pool
        excluded_en_count = 0
    else:
        target_en_words = int(
            round(hg_total_words * (target_english_word_ratio / (1.0 - target_english_word_ratio)))
        )
        selected_en = []
        acc_words = 0
        for rec in en_pool:
            if acc_words >= target_en_words:
                break
            selected_en.append(rec)
            acc_words += rec["word_count"]
        excluded_en_count = len(en_pool) - len(selected_en)

    balanced_records = selected_en + hg_pool
    rng.shuffle(balanced_records)

    rec_counts: Counter[str] = Counter()
    word_counts: Counter[str] = Counter()
    for r in balanced_records:
        rec_counts[r["language_class"]] += 1
        word_counts[r["language_class"]] += r["word_count"]

    total_recs = len(balanced_records)
    total_words = sum(word_counts.values())
    rec_pct = {
        k: round((v / total_recs) * 100.0, 2) if total_recs else 0.0 for k, v in rec_counts.items()
    }
    word_pct = {
        k: round((v / total_words) * 100.0, 2) if total_words else 0.0
        for k, v in word_counts.items()
    }

    # Deterministic 80/10/10 split with zero cross-split overlap.
    keys = [hashlib.sha256(r["text"].encode("utf-8")).hexdigest() for r in balanced_records]
    key_to_rec = dict(zip(keys, balanced_records, strict=True))
    train_k, val_k, test_k = split_train_val_test(keys, 0.8, 0.1, 0.1, seed=seed)

    output_dir.mkdir(parents=True, exist_ok=True)
    split_stats: dict[str, dict[str, int]] = {}
    for split_name, split_keys in (("train", train_k), ("val", val_k), ("test", test_k)):
        p = output_dir / f"{split_name}.jsonl"
        w = 0
        with p.open("w", encoding="utf-8", newline="\n") as handle:
            for k in split_keys:
                rec = key_to_rec[k]
                w += rec["word_count"]
                handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
        split_stats[split_name] = {"records": len(split_keys), "words": w}

    # Save unselected English records transparently so nothing is silently discarded.
    if excluded_en_count > 0:
        unused_path = output_dir / "unselected_english_pool.jsonl"
        with unused_path.open("w", encoding="utf-8", newline="\n") as handle:
            for rec in en_pool[len(selected_en) :]:
                handle.write(json.dumps(rec, ensure_ascii=False) + "\n")

    summary: dict[str, Any] = {
        "schema_version": 1,
        "staging_only": True,
        "approved_for_commercial_training": False,
        "target_english_word_ratio": target_english_word_ratio,
        "use_all_english": use_all_english,
        "seed": seed,
        "pool_english_records": len(en_pool),
        "pool_english_words": en_total_words,
        "pool_hinglish_mixed_records": len(hg_pool),
        "pool_hinglish_mixed_words": hg_total_words,
        "selected_english_records": len(selected_en),
        "excluded_english_records_saved_separately": excluded_en_count,
        "duplicate_records_removed": dup_count,
        "rejected_counts": dict(rejected),
        "total_balanced_records": total_recs,
        "total_balanced_words": total_words,
        "record_level_counts": dict(rec_counts),
        "record_level_pct": rec_pct,
        "word_level_counts": dict(word_counts),
        "word_level_pct": word_pct,
        "splits": split_stats,
        "overlap_check": {
            "train_val": len(set(train_k) & set(val_k)),
            "train_test": len(set(train_k) & set(test_k)),
            "val_test": len(set(val_k) & set(test_k)),
        },
    }
    summary_path = output_dir / "balance_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Balance English + Roman Hinglish staging corpus.")
    parser.add_argument(
        "--hinglish",
        nargs="+",
        type=Path,
        default=[
            Path("data/synthetic/hinglish/pilot_500.jsonl"),
            Path("data/synthetic/hinglish/pilot_5000.jsonl"),
        ],
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed/bilingual_balanced_staging"),
    )
    parser.add_argument("--target-english-ratio", type=float, default=0.70)
    parser.add_argument("--use-all-english", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    summary = balance_corpus(
        english_dirs=[
            Path("data/processed/gutenberg"),
            Path("data/processed/gutenberg/expansion"),
        ],
        hinglish_files=args.hinglish,
        output_dir=args.output_dir,
        target_english_word_ratio=args.target_english_ratio,
        seed=args.seed,
        use_all_english=args.use_all_english,
    )
    print(
        f"Balanced | records={summary['total_balanced_records']:,} | "
        f"words={summary['total_balanced_words']:,} | "
        f"word_pct={summary['word_level_pct']} | "
        f"rec_pct={summary['record_level_pct']}"
    )
    print(
        f"Excluded EN saved separately={summary['excluded_english_records_saved_separately']:,} | "
        f"overlap={summary['overlap_check']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
