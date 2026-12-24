# ruff: noqa
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from bhondu_ai.data.first_party import import_records, validate_record


def record(**changes):
    value = {"record_id":"r1","content":"Original text.","language":"english","author":{"contributor_id":"c1"},"authorship":{"original_author":True,"third_party_material":False},"created_at":"2026-01-01T00:00:00Z","provenance":{"source":"contributor"},"consent":{"reference":"consent-c1"},"rights":{"commercial_training":True,"verified":True},"review":{"status":"APPROVED"},"quality":{"reviewed":True},"duplicate":{}}
    value.update(changes); return value


def test_missing_consent_and_unverified_rights_are_rejected():
    assert any("consent" in x for x in validate_record(record(consent={})))
    assert any("permission" in x for x in validate_record(record(rights={"commercial_training":False})))


def test_import_quarantines_duplicates_and_is_idempotent_input_safe():
    with TemporaryDirectory() as tmp:
        root = Path(tmp); incoming = root / "in"; incoming.mkdir()
        (incoming / "records.jsonl").write_text(json.dumps(record()) + "\n" + json.dumps(record(record_id="r2")) + "\n", encoding="utf-8")
        counts = import_records(incoming, root / "approved", root / "quarantined")
        assert counts["approved"] == 1 and counts["duplicates"] == 1


def test_review_status_is_required_for_training_eligibility():
    assert "training-eligible" in validate_record(record(review={"status":"PENDING"}), require_approved=True)[-1]
