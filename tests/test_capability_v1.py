import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "experiments" / "capability_v1"

def test_learning_experiment_does_not_claim_training():
    data = json.loads((BASE / "LEARNING_EXPERIMENT.json").read_text(encoding="utf-8"))
    assert data["status"] == "blocked" and data["training_started"] is False

def test_baseline_keeps_references_separate_and_ids_valid():
    data = json.loads((BASE / "BASELINE_RESULTS.json").read_text(encoding="utf-8"))
    assert data["reference_answers_passed_to_model"] is False
    assert data["invalid_token_ids"] == 0
