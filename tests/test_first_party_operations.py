# ruff: noqa
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import pytest
from bhondu_ai.data.operations import export_records, progress, register_contributor, review_record

def record(status="PENDING", consent_status="active", verified=True):
    return {"record_id":"r1","content":"one two three","language":"english","author":{"contributor_id":"c1"},"consent":{"reference":"x","status":consent_status},"rights":{"verified":verified},"review":{"status":status}}

def test_approval_requires_rights_and_review_history():
    with TemporaryDirectory() as tmp:
        r = record(verified=False)
        with pytest.raises(ValueError): review_record(r, "rev", "APPROVED", {"naturalness":5}, "no rights", Path(tmp)/"audit.jsonl")
        r["rights"]["verified"] = True; review_record(r, "rev", "APPROVED", {"naturalness":5}, "approved", Path(tmp)/"audit.jsonl")
        assert len(r["review"]["history"]) == 1

def test_withdrawn_consent_cannot_export_and_exports_are_deterministic():
    with TemporaryDirectory() as tmp:
        r = record("APPROVED", "withdrawn"); out = Path(tmp)/"out.jsonl"
        assert export_records([r], out, Path(tmp)/"audit", "rev") == 0
        r["consent"]["status"] = "active"; r["rights"]["verified"] = True
        assert export_records([r], out, Path(tmp)/"audit", "rev") == 1
        assert json.loads(out.read_text())["record_id"] == "r1"

def test_contributor_registration_rejects_duplicate_ids_and_progress_counts_words():
    with TemporaryDirectory() as tmp:
        root=Path(tmp); c={"contributor_id":"c1","consent_status":"active","consent_reference":"x","agreement_version":"1","permitted_rights":{"commercial_training":True}}
        register_contributor(root/"contributors.jsonl", c, root/"audit", "admin")
        with pytest.raises(ValueError): register_contributor(root/"contributors.jsonl", c, root/"audit", "admin")
        assert progress([record("APPROVED")])["approved_words"] == 3
