"""Phase 37 corpus quality validator and report generator.

Reuses ``scripts/score_hinglish_quality.py`` for duplicate, near-duplicate,
skeleton, and cross-split leakage checks. Never converts Devanagari Hindi
into Roman Hinglish automatically — Devanagari rows are quarantined cleanly.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from score_hinglish_quality import check_cross_split_leakage, score_corpus  # noqa: E402

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_WORD_RE = re.compile(r"[A-Za-z0-9']+")
_BOILERPLATE_RE = re.compile(
    r"(all rights reserved|cookie policy|terms of service|subscribe to our newsletter)",
    re.IGNORECASE,
)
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


def clean_preserve_structure(text: str) -> str:
    """Unicode NFC normalize and collapse redundant horizontal whitespace only."""
    normalized = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in normalized.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def classify_language_group(text: str) -> str:
    """Distinguish english, roman_hinglish, mixed, and devanagari_quarantined."""
    if _DEVANAGARI_RE.search(text):
        return "devanagari_quarantined"
    words = [w.lower() for w in _WORD_RE.findall(text)]
    if not words:
        return "invalid_empty"
    hits = sum(1 for w in words if w in _HINGLISH_MARKERS)
    if hits == 0:
        return "english"
    if hits / len(words) >= 0.12:
        return "roman_hinglish"
    return "mixed"


def detect_low_info_or_boilerplate(text: str) -> list[str]:
    reasons: list[str] = []
    if not text.strip():
        return ["empty_text"]
    if _DEVANAGARI_RE.search(text):
        reasons.append("devanagari_quarantined")
    if _BOILERPLATE_RE.search(text):
        reasons.append("boilerplate_detected")
    words = _WORD_RE.findall(text)
    if len(words) < 5:
        reasons.append("low_information_too_short")
    elif len({w.lower() for w in words}) / len(words) < 0.25 and len(words) >= 12:
        reasons.append("excessive_word_repetition")
    return reasons


def validate_staging_corpus(
    staging_dir: Path,
    output_path: Path | None = None,
) -> dict[str, Any]:
    """Validate train/val/test JSONLs for language balance, quality, and leakage."""

    def _read_split(name: str) -> list[dict[str, Any]]:
        p = staging_dir / f"{name}.jsonl"
        if not p.is_file():
            return []
        with p.open("r", encoding="utf-8") as fh:
            return [json.loads(ln) for ln in fh if ln.strip()]

    train = _read_split("train")
    val = _read_split("val")
    test = _read_split("test")
    all_rows = train + val + test

    lang_counts: Counter[str] = Counter()
    lang_words: Counter[str] = Counter()
    rejection_counts: Counter[str] = Counter()

    for rec in all_rows:
        cleaned = clean_preserve_structure(str(rec.get("text", "")))
        lang = classify_language_group(cleaned)
        lang_counts[lang] += 1
        lang_words[lang] += len(_WORD_RE.findall(cleaned))
        for r in detect_low_info_or_boilerplate(cleaned):
            rejection_counts[r] += 1

    total_words = sum(lang_words.values())
    word_pct = {
        k: round((v / total_words) * 100.0, 2) if total_words else 0.0
        for k, v in sorted(lang_words.items())
    }
    leakage = check_cross_split_leakage(train, val, test, near_dup_threshold=0.55)
    score_summary, _ = score_corpus(all_rows, review_sample_size=25, seed=42)
    score_summary.pop("_record_details", None)

    report: dict[str, Any] = {
        "schema_version": 37,
        "staging_dir": str(staging_dir).replace("\\", "/"),
        "approved_for_commercial_training": False,
        "split_sizes": {"train": len(train), "val": len(val), "test": len(test)},
        "total_records": len(all_rows),
        "total_words": total_words,
        "language_record_counts": dict(lang_counts),
        "language_word_counts": dict(lang_words),
        "language_word_pct": word_pct,
        "quality_flags": dict(rejection_counts),
        "exact_duplicates": score_summary.get("exact_duplicate_rows", 0),
        "near_duplicates": score_summary.get("near_duplicate_rows_jaccard_075", 0),
        "type_token_ratio": score_summary.get("type_token_ratio", 0.0),
        "leakage_check": leakage,
    }
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Phase 37 staging corpus quality.")
    parser.add_argument(
        "--staging-dir",
        type=Path,
        default=Path("data/processed/bilingual_balanced_staging_v5"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/audits/phase37/corpus_quality_report.json"),
    )
    args = parser.parse_args(argv)

    rep = validate_staging_corpus(args.staging_dir, args.output)
    print(
        f"Phase 37 Quality | total={rep['total_records']} | words={rep['total_words']:,} | "
        f"lang_word_pct={rep['language_word_pct']} | exact_dups={rep['exact_duplicates']} | "
        f"near_dups={rep['near_duplicates']} | flags={rep['quality_flags']} | "
        f"leakage={rep['leakage_check']['near_duplicate_leakage']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
