# ruff: noqa
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory
from bhondu_ai.data.dataset_v2 import inspect_record, prepare, split_records, export_eligible

def rec(**changes):
    r={"record_id":"r1","content":"An original English sentence.","language":"english","record_type":"text","author":{"contributor_id":"c1"},"authorship":{"original_author":True,"third_party_material":False},"created_at":"2026-01-01","provenance":{},"consent":{"reference":"x","status":"active"},"rights":{"verified":True,"commercial_training":True},"review":{"status":"APPROVED"},"quality":{},"duplicate":{}}; r.update(changes); return r

def test_duplicate_and_pii_quarantine():
    accepted, quarantine, report = prepare([rec(), rec(record_id="r2"), rec(record_id="r3", content="contact a@example.com")])
    assert len(accepted)==1 and len(quarantine)==2 and report["reasons"]["exact or normalized duplicate"]==1

def test_split_keeps_conversation_group_together():
    rows=[rec(record_id=str(i), conversation_id="same") for i in range(3)] + [rec(record_id="x", conversation_id="other")]
    parts=split_records(rows); locations=[name for name, values in parts.items() if any(r["conversation_id"]=="same" for r in values)]
    assert len(locations)==1

def test_withdrawn_consent_cannot_export():
    with TemporaryDirectory() as tmp:
        assert export_eligible([rec(consent={"reference":"x","status":"withdrawn"})], Path(tmp)/"out.jsonl") == 0

def test_invalid_record_is_quarantined():
    assert inspect_record(rec(content=""))
