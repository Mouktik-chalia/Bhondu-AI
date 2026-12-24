"""Unit tests for Phase 38 human/legal review ledgers and approval gates."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from create_human_review import (  # noqa: E402
    build_gutenberg_review_ledger,
    build_hinglish_review_ledger,
)
from export_review_report import build_review_report  # noqa: E402
from validate_approval_status import (  # noqa: E402
    filter_approved_for_ingestion,
    is_approved_for_training,
    validate_review_record,
)


class TestPhase38Review(unittest.TestCase):
    def test_defaults_are_never_approved(self) -> None:
        hg_rows = build_hinglish_review_ledger()
        gb_rows = build_gutenberg_review_ledger(Path("."))
        self.assertEqual(len(hg_rows), 999)
        self.assertEqual(len(gb_rows), 23)
        self.assertTrue(all(r["approval_status"] == "PENDING_HUMAN_REVIEW" for r in hg_rows))
        self.assertTrue(all(r["approval_status"] == "PENDING_LEGAL_REVIEW" for r in gb_rows))
        self.assertTrue(all(not is_approved_for_training(r) for r in hg_rows))
        self.assertTrue(all(not is_approved_for_training(r, is_gutenberg=True) for r in gb_rows))

    def test_incomplete_approval_is_rejected_and_quarantined(self) -> None:
        incomplete = {
            "record_id": "r1",
            "word_count": 25,
            "review_decision": "ACCEPT",
            "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
            "reviewer_id": "",
            "decision_date": "not-a-date",
            "decision_reason": "",
        }
        errs = validate_review_record(incomplete, is_gutenberg=False)
        self.assertGreaterEqual(len(errs), 3)
        self.assertFalse(is_approved_for_training(incomplete, is_gutenberg=False))

        approved, quarantined = filter_approved_for_ingestion([incomplete], is_gutenberg=False)
        self.assertEqual(len(approved), 0)
        self.assertEqual(len(quarantined), 1)

    def test_complete_hinglish_and_gutenberg_approvals_pass(self) -> None:
        hg_ok = {
            "record_id": "r1",
            "word_count": 20,
            "review_decision": "ACCEPT",
            "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
            "reviewer_id": "reviewer_a",
            "decision_date": "2026-12-24",
            "decision_reason": "Natural Roman Hinglish, checked manually.",
        }
        gb_ok = {
            "gutenberg_id": 11,
            "cleaned_word_count": 26000,
            "indian_copyright_review": "APPROVED",
            "edition_specific_rights": "APPROVED",
            "final_legal_decision": "APPROVED",
            "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
            "reviewer_id": "legal_reviewer",
            "decision_date": "2026-12-24",
            "decision_reason": "Verified public domain in India and clean edition.",
        }
        self.assertTrue(is_approved_for_training(hg_ok, is_gutenberg=False))
        self.assertTrue(is_approved_for_training(gb_ok, is_gutenberg=True))

    def test_gutenberg_approval_requires_all_legal_fields(self) -> None:
        gb_missing = {
            "gutenberg_id": 84,
            "cleaned_word_count": 75000,
            "indian_copyright_review": "PENDING",
            "edition_specific_rights": "APPROVED",
            "final_legal_decision": "APPROVED",
            "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
            "reviewer_id": "legal_reviewer",
            "decision_date": "2026-12-24",
            "decision_reason": "Attempted partial approval.",
        }
        self.assertFalse(is_approved_for_training(gb_missing, is_gutenberg=True))

    def test_report_counts_only_valid_approved_words(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            hg_p = d / "hg.jsonl"
            gb_p = d / "gb.jsonl"
            hg_p.write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "record_id": "a",
                                "word_count": 100,
                                "review_decision": "ACCEPT",
                                "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
                                "reviewer_id": "rev1",
                                "decision_date": "2026-12-24",
                                "decision_reason": "OK",
                            }
                        ),
                        json.dumps(
                            {
                                "record_id": "b",
                                "word_count": 500,
                                "review_decision": "ACCEPT",
                                "approval_status": "APPROVED_FOR_COMMERCIAL_TRAINING",
                                "reviewer_id": "",
                                "decision_date": "",
                                "decision_reason": "",
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            gb_p.write_text("", encoding="utf-8")
            rep = build_review_report(hg_p, gb_p)
            self.assertEqual(rep["hinglish_review"]["approved_records"], 1)
            self.assertEqual(rep["hinglish_review"]["approved_word_count"], 100)
            self.assertEqual(rep["total_approved_word_count"], 100)


if __name__ == "__main__":
    unittest.main()
