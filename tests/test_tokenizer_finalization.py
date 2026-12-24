import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "experiments" / "tokenizer_finalization"


def test_decision_matrix_does_not_promote_1536_or_8000():
    data = json.loads((BASE / "TOKENIZER_DECISION_MATRIX.json").read_text(encoding="utf-8"))
    assert data["production_status"] == "retain_501_unchanged"
    assert data["candidates"]["1536"]["status"].startswith("not_promoted")


def test_configuration_has_exact_vocab_comparisons():
    data = json.loads((BASE / "MODEL_CONFIGURATION_COMPARISON.json").read_text(encoding="utf-8"))
    for counts in data["parameter_counts_tied_embeddings"].values():
        assert set(counts) == {"501", "512", "768", "1024", "1536", "8000"}
