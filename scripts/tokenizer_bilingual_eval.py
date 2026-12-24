"""Build and evaluate a reproducible bilingual tokenizer benchmark."""

from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer

OUT = ROOT / "experiments/tokenizer_bilingual"
SPLITS = ROOT / "data/processed/phase42_approved"
TOKENIZER_PATHS = {
    "existing_501": ROOT / "data/tokenizer/tokenizer.json",
    **{f"candidate_{size}": ROOT / f"experiments/tokenizer_phase42/vocab_{size}/tokenizer.json"
       for size in (512, 768, 1024, 1536)},
}
CATEGORIES = (
    "everyday_english", "educational_english", "technical_english", "indian_context_english",
    "everyday_roman_hinglish", "educational_roman_hinglish", "technical_roman_hinglish",
    "mixed_conversation",
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise FileNotFoundError(f"Required input file is missing: {path}")
    result = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            result.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {path}:{line_no}: {exc}") from exc
    return result


def english_examples() -> list[dict[str, str]]:
    """Create 200 original, explicitly synthetic benchmark utterances."""
    groups = {
        "everyday_english": [
            "A neighbor left a note beside the shared laundry room.",
            "The kettle clicked off while the rain tapped the window.",
            "I moved the meeting because the bus was running late.",
            "She packed a light lunch before cycling to the office.",
            "We found the missing key under a stack of old magazines.",
            "The corner shop closes early on the first Sunday of each month.",
            "He watered the balcony plants before the afternoon heat arrived.",
            "A quiet walk helped me clear my head after a busy shift.",
            "They shared the last slice and saved the dishes for later.",
            "Please leave the parcel with the building manager downstairs.",
        ],
        "educational_english": [
            "Evaporation changes liquid water into vapor when molecules gain enough energy.",
            "A map scale relates a measured distance on paper to a real distance.",
            "In a fair experiment, researchers change one factor and observe another.",
            "Dividing both sides of an equation by the same nonzero value preserves equality.",
            "Roots absorb water and minerals, while leaves capture light for photosynthesis.",
            "A paragraph becomes clearer when each sentence supports one central idea.",
            "The median is the middle value after a list has been arranged in order.",
            "Sound travels as vibrations through a material such as air or water.",
            "Historical sources should be compared because each may reflect a different viewpoint.",
            "A simple circuit needs a power source and a complete conducting path.",
        ],
        "technical_english": [
            "The service retries a request only when the response indicates a temporary failure.",
            "A database index can speed up reads while increasing storage and write costs.",
            "The compiler reports a type mismatch before producing the executable file.",
            "Rotate the API key, then inspect access logs for requests made with the old credential.",
            "A cache entry should expire when its source data is no longer trustworthy.",
            "The packet arrived out of order, so the receiver buffered it until sequence gaps closed.",
            "An atomic update prevents two workers from overwriting the same counter value.",
            "The dashboard groups latency measurements by region and deployment version.",
            "A signed release records the artifact digest and the identity of its publisher.",
            "The test fixture creates a temporary directory and removes it after the run.",
        ],
        "indian_context_english": [
            "The metro interchange was crowded just before the evening office rush.",
            "A monsoon shower delayed the delivery van near the market road.",
            "The family booked train berths well ahead of the holiday weekend.",
            "At the clinic, a digital queue token displayed the expected waiting time.",
            "The apartment committee posted water-tank maintenance hours in the lift.",
            "A roadside tea stall reopened after the local power supply returned.",
            "Students compared bus passes before choosing a route to campus.",
            "The bank branch asked visitors to bring an updated address document.",
            "A farmer checked the weather bulletin before arranging irrigation work.",
            "The city library extended its hours during the examination season.",
        ],
    }
    records: list[dict[str, str]] = []
    for category, seeds in groups.items():
        # Ten distinct topics are combined with five differently worded follow-ups.
        endings = [
            "The detail made the next step easier to plan.",
            "Everyone adjusted the schedule and carried on.",
            "A short update prevented confusion later in the day.",
            "They checked the information once more before deciding.",
            "The arrangement worked without adding extra cost.",
        ]
        for index, seed in enumerate(seeds):
            for offset, ending in enumerate(endings):
                records.append({"example_id": f"en_{category}_{index * 5 + offset + 1:03}",
                                "category": category, "text": f"{seed} {ending}",
                                "source_type": "synthetic_benchmark", "human_written": False})
    return records


def build_benchmark() -> list[dict[str, Any]]:
    rows = english_examples()
    split_rows = {split: read_jsonl(SPLITS / f"{split}.jsonl") for split in ("train", "val", "test")}
    ids: dict[str, set[str]] = {}
    for split, items in split_rows.items():
        ids[split] = {str(r.get("record_id", "")) for r in items}
        if "" in ids[split]:
            raise ValueError(f"Missing record_id in {split} input")
    if ids["train"] & (ids["val"] | ids["test"]) or ids["val"] & ids["test"]:
        raise ValueError("Phase 42 record ID overlap detected between splits")

    mapping = {
        "casual_daily": "everyday_roman_hinglish",
        "friend_to_friend": "everyday_roman_hinglish",
        "college_student": "educational_roman_hinglish",
        "explanations_teaching": "educational_roman_hinglish",
        "tech_programming": "technical_roman_hinglish",
        "problem_solving": "technical_roman_hinglish",
        "qa_detailed": "mixed_conversation",
        "multi_turn": "mixed_conversation",
        "shopping_money": "mixed_conversation",
    }
    for split in ("val", "test"):
        for row in split_rows[split]:
            text = str(row.get("text", ""))
            if not text or any("\u0900" <= ch <= "\u097f" for ch in text):
                raise ValueError(f"Invalid/empty Roman-script evaluation record: {row.get('record_id')}")
            rows.append({"example_id": f"phase42_{split}_{row['record_id']}",
                         "category": mapping.get(row.get("category"), "mixed_conversation"),
                         "text": text, "source_type": "phase42_approved_existing",
                         "human_written": False, "origin": row.get("origin"),
                         "approval_status": row.get("approval_status"),
                         "reviewer_id": row.get("reviewer_id"), "decision_date": row.get("decision_date"),
                         "decision_reason": row.get("decision_reason"), "record_id": row["record_id"],
                         "source_split": split, "source_metadata": row})
    # Exact duplicate benchmark text is not allowed, including across split records.
    seen: set[str] = set()
    for row in rows:
        key = row["text"]
        if key in seen:
            raise ValueError(f"Duplicate benchmark text found: {row['example_id']}")
        seen.add(key)
    return rows


def _metrics(texts: list[str], tokenizer: BPETokenizer) -> dict[str, Any]:
    token_counts = [len(tokenizer.encode(text)) for text in texts]
    char_count = sum(len(text) for text in texts)
    words = sum(len(text.split()) for text in texts)
    roundtrip = sum(tokenizer.decode(tokenizer.encode(text)) == text for text in texts)
    unknown = sum(tokenizer.unk_token_id in tokenizer.encode(text) for text in texts)
    total_tokens = sum(token_counts)
    return {"examples": len(texts), "total_characters": char_count, "total_words": words,
            "total_tokens": total_tokens, "tokens_per_word": total_tokens / words if words else 0,
            "characters_per_token": char_count / total_tokens if total_tokens else 0,
            "average_tokens_per_example": statistics.mean(token_counts) if token_counts else 0,
            "median_tokens_per_example": statistics.median(token_counts) if token_counts else 0,
            "maximum_tokens_per_example": max(token_counts, default=0),
            "round_trip_pass_count": roundtrip, "unknown_token_count": unknown,
            "context_fit_percent": {str(limit): 100 * sum(n <= limit for n in token_counts) / len(token_counts)
                                     if token_counts else 0 for limit in (128, 256, 512, 1024)}}


def evaluate(rows: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    tokenizers = {}
    for name, path in TOKENIZER_PATHS.items():
        if not path.is_file():
            raise FileNotFoundError(f"Tokenizer artifact is missing: {path}")
        tokenizers[name] = BPETokenizer.load(path)
    expected_specials = {"<|pad|>": 256, "<|unk|>": 257, "<|bos|>": 258, "<|eos|>": 259}
    audit = {}
    for name, tok in tokenizers.items():
        specs = tok._special_to_id
        if any(specs.get(key) != value for key, value in expected_specials.items()):
            raise ValueError(f"Special token ID mismatch in {name}: {specs}")
        audit[name] = {"actual_vocab_size": tok.get_vocab_size(), "configured_target_vocab_size": tok.config.vocab_size,
                       "merge_count": tok.num_merges, "special_token_ids": specs}
    split_records = {split: read_jsonl(SPLITS / f"{split}.jsonl") for split in ("train", "val", "test")}
    split_ids = {split: {str(r.get("record_id", "")) for r in items}
                 for split, items in split_records.items()}
    if any("" in values for values in split_ids.values()):
        raise ValueError("A Phase 42 split contains a missing record_id")
    overlaps = {"train_validation": sorted(split_ids["train"] & split_ids["val"]),
                "train_test": sorted(split_ids["train"] & split_ids["test"]),
                "validation_test": sorted(split_ids["val"] & split_ids["test"])}
    if any(overlaps.values()):
        raise ValueError(f"Phase 42 record ID overlap detected: {overlaps}")
    approved_eval = [r for split in ("val", "test") for r in split_records[split]]
    required_metadata = ("origin", "human_written", "approval_status", "reviewer_id", "decision_date")
    missing_metadata = {key: sum(key not in row for row in approved_eval) for key in required_metadata}
    if any(missing_metadata.values()):
        raise ValueError(f"Required provenance/approval metadata missing from evaluation records: {missing_metadata}")
    categories: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        categories[row["category"]].append(row)
    results: dict[str, Any] = {"tokenizer_audit": audit,
                               "phase42_data_audit": {"split_counts": {k: len(v) for k, v in split_records.items()},
                                                      "unique_record_ids": {k: len(v) for k, v in split_ids.items()},
                                                      "record_id_overlaps": overlaps,
                                                      "evaluation_provenance_missing_counts": missing_metadata,
                                                      "evaluation_origin_counts": dict(Counter(str(r.get("origin")) for r in approved_eval)),
                                                      "all_evaluation_rows_not_human_written": all(r.get("human_written") is False for r in approved_eval)},
                               "categories": {}, "groups": {}}
    csv_rows = []
    for name, tok in tokenizers.items():
        results["categories"][name] = {}
        for category in CATEGORIES:
            items = categories.get(category, [])
            m = _metrics([x["text"] for x in items], tok)
            results["categories"][name][category] = m
            csv_rows.append({"tokenizer": name, "category": category, **m,
                             "context_fit_128": m["context_fit_percent"]["128"],
                             "context_fit_256": m["context_fit_percent"]["256"],
                             "context_fit_512": m["context_fit_percent"]["512"],
                             "context_fit_1024": m["context_fit_percent"]["1024"]})
        groups = {"overall_english": [r for r in rows if r["category"].endswith("english")],
                  "overall_roman_hinglish": [r for r in rows if "hinglish" in r["category"]],
                  "overall_mixed_language": [r for r in rows if r["category"] == "mixed_conversation"],
                  "combined_bilingual": rows}
        results["groups"][name] = {group: _metrics([r["text"] for r in members], tok)
                                   for group, members in groups.items()}
    return results, csv_rows


def robustness(tokenizers: dict[str, BPETokenizer]) -> dict[str, Any]:
    cases = {
        "punctuation_apostrophes": "Wait—it's ready, isn't it? O'Neill's file: (draft) [v2].",
        "numbers_urls_abbreviations": "At 09:45, Dr. Rao sent https://example.org/a?x=2 and 3.14 kg.",
        "newlines_symbols": "first line\nsecond\tline\n₹500 + 12% = $6.00; © #AI",
        "hinglish_variants": "kal/kaal, accha/achha, nahi/nahin, kya/kyaa; scene sorted hai.",
        "code_switching": "The server restart kar do, phir logs check karke error ka root cause batao.",
        "unicode_utf8": "café naïve — 日本語 🙂 e\u0301",
    }
    output = {}
    for name, tok in tokenizers.items():
        output[name] = {key: {"round_trip": tok.decode(tok.encode(value)) == value,
                             "token_count": len(tok.encode(value)),
                             "unknown_token_count": tok.encode(value).count(tok.unk_token_id)}
                        for key, value in cases.items()}
    return {"cases": cases, "results": output,
            "interpretation": "Byte-level encoding can round-trip unfamiliar Unicode without UNK; this does not establish semantic understanding."}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = build_benchmark()
    (OUT / "benchmark_dataset.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    results, flat = evaluate(rows)
    # Train/held-out gap uses the approved source splits, never the authored English benchmark.
    split_summary: dict[str, Any] = {}
    split_rows = {s: read_jsonl(SPLITS / f"{s}.jsonl") for s in ("train", "val", "test")}
    for name, path in TOKENIZER_PATHS.items():
        tok = BPETokenizer.load(path)
        split_summary[name] = {s: _metrics([r["text"] for r in rs], tok) for s, rs in split_rows.items()}
        train_tpw = split_summary[name]["train"]["tokens_per_word"]
        split_summary[name]["heldout_vs_train_tpw_gap"] = {
            s: split_summary[name][s]["tokens_per_word"] - train_tpw for s in ("val", "test")}
    results["phase42_train_validation_test_compression"] = split_summary
    (OUT / "detailed_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (OUT / "category_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    tokenizers = {name: BPETokenizer.load(path) for name, path in TOKENIZER_PATHS.items()}
    report = {"robustness_cases": robustness(tokenizers), "benchmark_count": len(rows),
              "category_counts": dict(Counter(r["category"] for r in rows)),
              "provenance": "English items are synthetic benchmark text (not human-written); Hinglish items are synthetic-origin, human-reviewed Phase 42 validation/test records, not human-authored.",
              "limitations": ["Hinglish coverage is limited to the available 142 validation/test records.",
                              "The approved Hinglish set is synthetic-origin and too small to establish broad language coverage.",
                              "Token efficiency does not measure semantic quality or conversational ability."]}
    (OUT / "robustness_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} benchmark examples across {len(CATEGORIES)} categories to {OUT}")


if __name__ == "__main__":
    main()
