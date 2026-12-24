"""Unit tests for Phase 39 human review execution, packets, and validation."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from create_gutenberg_evidence_packets import create_evidence_packets  # noqa: E402
from review_hinglish_batch import (  # noqa: E402
    filter_records,
    paginate,
    record_decision,
)
from validate_phase39_reviews import validate_phase39  # noqa: E402


class TestPhase39Review(unittest.TestCase):
    def test_record_decision_append_only_and_prevents_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log = Path(tmpdir) / "decisions.jsonl"
            entry = record_decision(
                decisions_log=log,
                record_id="hg_v3_casual_daily_001",
                decision="APPROVE",
                reviewer_id="human_a",
                decision_date="2026-12-24",
                decision_reason="Natural everyday Roman Hinglish.",
                word_count=24,
            )
            self.assertEqual(entry["approval_status"], "APPROVED_FOR_COMMERCIAL_TRAINING")

            with self.assertRaises(FileExistsError):
                record_decision(
                    decisions_log=log,
                    record_id="hg_v3_casual_daily_001",
                    decision="REJECT",
                    reviewer_id="human_a",
                    decision_date="2026-12-24",
                    decision_reason="Attempted overwrite.",
                )

    def test_record_decision_rejects_incomplete_or_invalid_entries(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log = Path(tmpdir) / "decisions.jsonl"
            with self.assertRaises(ValueError):
                record_decision(
                    decisions_log=log,
                    record_id="r1",
                    decision="AUTO_OK",
                    reviewer_id="human_a",
                    decision_date="2026-12-24",
                    decision_reason="bad decision",
                )
            with self.assertRaises(ValueError):
                record_decision(
                    decisions_log=log,
                    record_id="r1",
                    decision="APPROVE",
                    reviewer_id="",
                    decision_date="2026-12-24",
                    decision_reason="missing reviewer",
                )
            with self.assertRaises(ValueError):
                record_decision(
                    decisions_log=log,
                    record_id="r1",
                    decision="APPROVE",
                    reviewer_id="human_a",
                    decision_date="24-12-2026",
                    decision_reason="bad date format",
                )

    def test_filter_and_paginate(self) -> None:
        rows = [
            {"record_id": "1", "category": "casual_daily", "text": "chai peene chale"},
            {"record_id": "2", "category": "tech_programming", "text": "python venv setup"},
            {"record_id": "3", "category": "casual_daily", "text": "dinner plan aaj"},
        ]
        pending = filter_records(rows, decided_ids={"1"}, category="casual_daily", status="pending")
        self.assertEqual([r["record_id"] for r in pending], ["3"])
        self.assertEqual(len(paginate(rows, page=1, page_size=2)), 2)
        self.assertEqual(len(paginate(rows, page=2, page_size=2)), 1)

    def test_create_evidence_packets_keeps_all_23_pending(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            idx = create_evidence_packets(
                gutenberg_ledger=Path("data/reviews/phase38/gutenberg_legal_review_ledger.jsonl"),
                output_dir=Path(tmpdir),
            )
            self.assertEqual(idx["packets_created"], 23)
            self.assertEqual(idx["approved_books"], 0)
            self.assertTrue(idx["all_pending_legal_review"])
            self.assertEqual(len(list(Path(tmpdir).glob("gutenberg_*.md"))), 23)

    def test_validate_phase39_detects_duplicates_and_counts_approved_words(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            hg_l = d / "hg.jsonl"
            dec_l = d / "dec.jsonl"
            gb_l = d / "gb.jsonl"
            hg_l.write_text(
                "\n".join(
                    [
                        json.dumps({"record_id": "a", "word_count": 30}),
                        json.dumps({"record_id": "b", "word_count": 20}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            dec_l.write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "record_id": "a",
                                "decision": "APPROVE",
                                "word_count": 30,
                                "reviewer_id": "rev1",
                                "decision_date": "2026-12-24",
                                "decision_reason": "Looks good.",
                            }
                        ),
                        json.dumps(
                            {
                                "record_id": "a",
                                "decision": "REJECT",
                                "word_count": 30,
                                "reviewer_id": "rev2",
                                "decision_date": "2026-12-24",
                                "decision_reason": "Duplicate test.",
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            gb_l.write_text("", encoding="utf-8")
            rep = validate_phase39(hg_l, dec_l, gb_l)
            self.assertFalse(rep["valid"])
            self.assertEqual(rep["hinglish"]["duplicate_decisions"], ["a"])
            self.assertEqual(rep["hinglish"]["approved_word_count"], 30)


if __name__ == "__main__":
    unittest.main()
