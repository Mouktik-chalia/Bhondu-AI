"""Reproducible small-sample quality audit for HuggingFaceTB/cosmopedia.

Streams a bounded number of rows per subset (default 1,000 each from ``openstax``
and ``stories``) without downloading the full dataset, saves them with metadata
under ``data/audits/cosmopedia/``, and computes deterministic quality metrics.

Does NOT modify ``data/manifest.json`` or approve any dataset.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

DEFAULT_SUBSETS: tuple[str, ...] = ("openstax", "stories")

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_NON_ASCII_LETTER_RE = re.compile(r"[^\x00-\x7F]")
_WORD_RE = re.compile(r"[A-Za-z']+")
_FORMULAIC_PHRASES: tuple[str, ...] = (
    "in conclusion",
    "in the realm of",
    "it is important to note",
    "delve into",
    "in summary",
    "as we have seen",
    "let's explore",
    "tapestry",
    "testament to",
    "crucial role",
    "pivotal role",
    "ever-evolving",
    "once upon a time",
)
_HALLUCINATION_OR_BOILERPLATE_MARKERS: tuple[str, ...] = (
    "as an ai",
    "i cannot fulfill",
    "i apologize",
    "lorem ipsum",
    "[insert",
    "your name]",
    "note:",
    "disclaimer:",
)


def _normalize_for_dedup(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _ngram_shingles(text: str, n: int = 5) -> set[str]:
    words = _WORD_RE.findall(text.lower())
    if len(words) < n:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


def _has_line_repetition(text: str, min_repeats: int = 3) -> bool:
    lines = [ln.strip().lower() for ln in text.splitlines() if len(ln.strip()) >= 25]
    if not lines:
        return False
    counts = Counter(lines)
    return counts.most_common(1)[0][1] >= min_repeats


def _looks_incomplete(text: str) -> bool:
    stripped = text.strip()
    if len(stripped) < 80:
        return True
    # Common sentence terminators (allow trailing quotes/brackets/parens).
    tail = stripped.rstrip("\"'”’)]}*_")
    if not tail:
        return True
    return tail[-1] not in ".!?:;>"


def analyze_samples(records: Sequence[dict[str, Any]], subset_name: str) -> dict[str, Any]:
    """Compute deterministic quality, repetition, and risk indicators for ``records``."""
    count = len(records)
    if count == 0:
        return {"subset": subset_name, "sample_count": 0}

    char_lengths: list[int] = []
    word_counts: list[int] = []
    non_ascii_count = 0
    devanagari_count = 0
    empty_count = 0
    short_count = 0
    incomplete_count = 0
    line_repeat_count = 0
    boilerplate_count = 0

    exact_hashes: Counter[str] = Counter()
    seen_prefixes: Counter[str] = Counter()
    formulaic_hits: Counter[str] = Counter()
    format_counts: Counter[str] = Counter()
    audience_counts: Counter[str] = Counter()
    seed_counts: Counter[str] = Counter()

    good_examples: list[dict[str, Any]] = []
    poor_examples: list[dict[str, Any]] = []

    for idx, rec in enumerate(records):
        text = str(rec.get("text") or "")
        stripped = text.strip()
        char_len = len(stripped)
        words = _WORD_RE.findall(stripped)
        word_len = len(words)

        char_lengths.append(char_len)
        word_counts.append(word_len)

        if rec.get("format"):
            format_counts[str(rec["format"])] += 1
        if rec.get("audience"):
            audience_counts[str(rec["audience"])] += 1
        if rec.get("seed_data"):
            seed_counts[str(rec["seed_data"])] += 1

        if char_len == 0:
            empty_count += 1
            if len(poor_examples) < 3:
                poor_examples.append({"index": idx, "reason": "empty", "snippet": ""})
            continue

        norm = _normalize_for_dedup(stripped)
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        exact_hashes[digest] += 1
        prefix = " ".join(words[:12]).lower()
        if prefix:
            seen_prefixes[prefix] += 1

        if _NON_ASCII_LETTER_RE.search(stripped):
            non_ascii_count += 1
        if _DEVANAGARI_RE.search(stripped):
            devanagari_count += 1

        is_short = char_len < 200
        if is_short:
            short_count += 1
        is_incomplete = _looks_incomplete(stripped)
        if is_incomplete:
            incomplete_count += 1
        has_repeat = _has_line_repetition(stripped)
        if has_repeat:
            line_repeat_count += 1

        lower = stripped.lower()
        has_formulaic = False
        for phrase in _FORMULAIC_PHRASES:
            if phrase in lower:
                formulaic_hits[phrase] += 1
                has_formulaic = True

        matched_marker: str | None = None
        for marker in _HALLUCINATION_OR_BOILERPLATE_MARKERS:
            if marker in lower:
                boilerplate_count += 1
                matched_marker = marker
                break

        reasons: list[str] = []
        if is_short:
            reasons.append("very_short")
        if is_incomplete:
            reasons.append("incomplete_ending")
        if has_repeat:
            reasons.append("repeated_lines")
        if matched_marker is not None:
            reasons.append(f"marker:{matched_marker}")

        if reasons and len(poor_examples) < 3:
            poor_examples.append(
                {
                    "index": idx,
                    "reason": ",".join(reasons),
                    "word_count": word_len,
                    "snippet": stripped[:240],
                }
            )
        elif (
            exact_hashes[digest] == 1
            and not reasons
            and not has_formulaic
            and 150 <= word_len <= 600
            and len(good_examples) < 3
        ):
            good_examples.append(
                {
                    "index": idx,
                    "word_count": word_len,
                    "format": rec.get("format"),
                    "audience": rec.get("audience"),
                    "snippet": stripped[:240],
                }
            )

    exact_duplicate_rows = sum(c - 1 for c in exact_hashes.values() if c > 1)
    near_dup_prefix_rows = sum(c - 1 for c in seen_prefixes.values() if c > 1)

    return {
        "subset": subset_name,
        "sample_count": count,
        "total_chars": sum(char_lengths),
        "avg_chars": round(sum(char_lengths) / count, 1),
        "min_chars": min(char_lengths),
        "max_chars": max(char_lengths),
        "total_words": sum(word_counts),
        "avg_words": round(sum(word_counts) / count, 1),
        "empty_count": empty_count,
        "short_under_200_chars": short_count,
        "incomplete_ending_count": incomplete_count,
        "repeated_line_count": line_repeat_count,
        "exact_duplicate_rows": exact_duplicate_rows,
        "repeated_12word_prefix_rows": near_dup_prefix_rows,
        "non_ascii_rows": non_ascii_count,
        "devanagari_rows": devanagari_count,
        "boilerplate_or_disclaimer_rows": boilerplate_count,
        "top_formulaic_phrases": formulaic_hits.most_common(10),
        "formats": format_counts.most_common(10),
        "audiences": audience_counts.most_common(10),
        "seed_data_values": seed_counts.most_common(10),
        "good_examples": good_examples,
        "poor_examples": poor_examples,
    }


def save_subset_jsonl(records: Iterable[dict[str, Any]], output_path: Path) -> int:
    """Save streamed audit records to JSONL and return file size in bytes."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in records:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    return output_path.stat().st_size


def stream_subset_samples(
    subset: str,
    limit: int = 1000,
    repo_id: str = "HuggingFaceTB/cosmopedia",
) -> list[dict[str, Any]]:
    """Stream up to ``limit`` rows from one Cosmopedia subset via Hugging Face ``datasets``."""
    try:
        from datasets import load_dataset  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError(
            "Streaming requires the 'datasets' package. "
            "Install it in your environment with: pip install datasets"
        ) from exc

    ds = load_dataset(repo_id, name=subset, split="train", streaming=True)
    rows: list[dict[str, Any]] = []
    for idx, row in enumerate(ds):
        if idx >= limit:
            break
        rows.append(
            {
                "subset": subset,
                "row_index": idx,
                "prompt": row.get("prompt"),
                "text": row.get("text"),
                "text_token_length": row.get("text_token_length"),
                "seed_data": row.get("seed_data"),
                "format": row.get("format"),
                "audience": row.get("audience"),
            }
        )
    return rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Stream a small sample of HuggingFaceTB/cosmopedia for quality auditing."
    )
    parser.add_argument(
        "--subsets",
        nargs="+",
        default=list(DEFAULT_SUBSETS),
        help="Subsets to stream (default: openstax stories).",
    )
    parser.add_argument(
        "--samples-per-subset",
        type=int,
        default=1000,
        help="Maximum rows to stream per subset (default: 1000).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/audits/cosmopedia"),
        help="Directory to write audit JSONL and metrics summary JSON.",
    )
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="Analyze already-saved JSONL files under --output-dir without network access.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.samples_per_subset < 1:
        raise ValueError(f"samples_per_subset must be >= 1, got {args.samples_per_subset}.")

    summary: dict[str, Any] = {
        "dataset": "HuggingFaceTB/cosmopedia",
        "samples_per_subset_requested": args.samples_per_subset,
        "subsets": {},
    }

    for subset in args.subsets:
        jsonl_path = args.output_dir / f"{subset}_sample.jsonl"
        if args.analyze_only:
            if not jsonl_path.is_file():
                raise FileNotFoundError(f"Saved sample file not found: {jsonl_path}")
            records = [
                json.loads(line)
                for line in jsonl_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            byte_size = jsonl_path.stat().st_size
        else:
            records = stream_subset_samples(subset=subset, limit=args.samples_per_subset)
            byte_size = save_subset_jsonl(records, jsonl_path)

        metrics = analyze_samples(records, subset_name=subset)
        metrics["saved_file"] = str(jsonl_path)
        metrics["file_size_bytes"] = byte_size
        summary["subsets"][subset] = metrics
        print(
            f"[{subset}] samples={metrics['sample_count']} | "
            f"bytes={byte_size:,} | avg_words={metrics.get('avg_words', 0)} | "
            f"exact_dups={metrics.get('exact_duplicate_rows', 0)} | "
            f"incomplete={metrics.get('incomplete_ending_count', 0)}"
        )

    summary_path = args.output_dir / "audit_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved audit summary to {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
