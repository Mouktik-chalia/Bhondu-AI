# ruff: noqa: E402, I001
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus_expansion_pipeline import enforce_license_gate, grouped_split, normalize


def test_gate_rejects_unresolved_and_noncommercial():
    with pytest.raises(PermissionError):
        enforce_license_gate({"source_id": "x", "status": "REQUIRES_LEGAL_REVIEW"})
    with pytest.raises(PermissionError):
        enforce_license_gate(
            {
                "source_id": "x",
                "status": "APPROVED_CC0",
                "license": "CC0",
                "license_url": "u",
                "commercial_use": False,
                "evidence_url": "u",
            }
        )


def test_grouped_split_is_deterministic_and_leak_free():
    records = [
        {"source_id": "b", "document_id": "2"},
        {"source_id": "a", "document_id": "1"},
        {"source_id": "c", "document_id": "3"},
    ]
    result = grouped_split(records)
    assert grouped_split(records) == result
    assert not (
        {r["source_id"] for r in result["train"]} & {r["source_id"] for r in result["test"]}
    )


def test_normalized_duplicate_key():
    assert normalize(" A\n B ") == "a b"
