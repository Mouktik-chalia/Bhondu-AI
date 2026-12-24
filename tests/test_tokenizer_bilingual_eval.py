"""Regression checks for the bilingual tokenizer benchmark pipeline."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from tokenizer_bilingual_eval import CATEGORIES, build_benchmark, evaluate, robustness  # noqa: E402
from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer  # noqa: E402


def test_benchmark_covers_all_categories_without_train_ids() -> None:
    rows = build_benchmark()
    assert set(CATEGORIES) == {row["category"] for row in rows}
    assert all(sum(row["category"] == category for row in rows) >= 1 for category in CATEGORIES)
    assert len({row["example_id"] for row in rows}) == len(rows)
    assert not any(row.get("source_split") == "train" for row in rows)
    assert all(row.get("human_written") is False for row in rows)


def test_candidate_metrics_and_round_trip_counts_are_complete() -> None:
    results, csv_rows = evaluate(build_benchmark())
    assert len(results["tokenizer_audit"]) == 5
    assert len(csv_rows) == 40
    for tokenizer in results["categories"].values():
        for category in CATEGORIES:
            metrics = tokenizer[category]
            assert metrics["round_trip_pass_count"] == metrics["examples"]
            assert metrics["unknown_token_count"] == 0


def test_robustness_regressions_round_trip_all_edge_cases() -> None:
    from tokenizer_bilingual_eval import TOKENIZER_PATHS

    tokenizers = {name: BPETokenizer.load(path) for name, path in TOKENIZER_PATHS.items()}
    report = robustness(tokenizers)
    for cases in report["results"].values():
        assert all(case["round_trip"] for case in cases.values())
        assert all(case["unknown_token_count"] == 0 for case in cases.values())
