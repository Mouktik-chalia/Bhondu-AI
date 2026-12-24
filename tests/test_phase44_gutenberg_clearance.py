"""Unit tests for Phase 44 Gutenberg Indian copyright evidence dossiers & sign-off ledger."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from phase44_gutenberg_clearance import (  # noqa: E402
    build_book_evidence_dossier,
    compute_india_sec22_pd_year,
    record_gutenberg_legal_decision,
    validate_gutenberg_legal_ledger,
)


class TestPhase44GutenbergClearance(unittest.TestCase):
    def test_india_section_22_term_calculation(self) -> None:
        self.assertEqual(compute_india_sec22_pd_year(1946), 2007)  # H. G. Wells
        self.assertEqual(compute_india_sec22_pd_year(1817), 1878)  # Jane Austen
        self.assertEqual(compute_india_sec22_pd_year(1898), 1959)  # Lewis Carroll
        self.assertIsNone(compute_india_sec22_pd_year(None))

    def test_dossier_never_auto_approves_and_flags_missing_evidence(self) -> None:
        entry = {
            "gutenberg_id": 11,
            "pool": "baseline",
            "title": "Alice's Adventures in Wonderland",
            "author": "Lewis Carroll",
            "author_death_year": 1898,
            "original_publication_year": 1865,
            "source_url": "https://www.gutenberg.org/ebooks/11.txt.utf-8",
            "sha256": "abc",
            "cleaned_word_count": 27429,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            dossier = build_book_evidence_dossier(entry, root=Path(tmpdir), today_year=2026)
        self.assertEqual(dossier["automated_suggested_decision"], "NEEDS_LEGAL_REVIEW")
        self.assertEqual(dossier["human_legal_decision"], "PENDING")
        self.assertEqual(dossier["approval_status"], "PENDING_LEGAL_REVIEW")
        self.assertTrue(dossier["indian_copyright_analysis"]["potentially_pd_in_india_as_of_year"])
        self.assertGreaterEqual(len(dossier["missing_evidence"]), 3)

    def test_legal_decision_ledger_validation_and_duplicate_prevention(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log = Path(tmpdir) / "gutenberg_legal_decisions_log.jsonl"
            valid_ids = {11, 84}

            # Missing evidence_checked rejected
            with self.assertRaisesRegex(ValueError, "evidence_checked"):
                record_gutenberg_legal_decision(
                    decisions_log=log,
                    valid_gutenberg_ids=valid_ids,
                    gutenberg_id=11,
                    decision="APPROVE",
                    reviewer_id="legal_reviewer",
                    decision_date="2026-12-24",
                    decision_reason="Verified Indian PD status and edition.",
                    evidence_checked=[],
                    commercial_training_permitted=True,
                )

            # APPROVE without commercial_training_permitted=True rejected
            with self.assertRaisesRegex(ValueError, "commercial_training_permitted"):
                record_gutenberg_legal_decision(
                    decisions_log=log,
                    valid_gutenberg_ids=valid_ids,
                    gutenberg_id=11,
                    decision="APPROVE",
                    reviewer_id="legal_reviewer",
                    decision_date="2026-12-24",
                    decision_reason="Verified Indian PD status and edition.",
                    evidence_checked=["India Code Sec. 22", "Gutenberg header"],
                    commercial_training_permitted=False,
                )

            # Valid decision logged
            saved = record_gutenberg_legal_decision(
                decisions_log=log,
                valid_gutenberg_ids=valid_ids,
                gutenberg_id=11,
                decision="NEEDS_LEGAL_REVIEW",
                reviewer_id="legal_reviewer",
                decision_date="2026-12-24",
                decision_reason="Waiting on edition-level illustration verification.",
                evidence_checked=["Phase 38 ledger", "Gutenberg #11 header"],
                commercial_training_permitted=False,
            )
            self.assertEqual(saved["approval_status"], "PENDING_LEGAL_REVIEW")

            # Duplicate prevented
            with self.assertRaises(FileExistsError):
                record_gutenberg_legal_decision(
                    decisions_log=log,
                    valid_gutenberg_ids=valid_ids,
                    gutenberg_id=11,
                    decision="APPROVE",
                    reviewer_id="legal_reviewer",
                    decision_date="2026-12-24",
                    decision_reason="Attempted overwrite.",
                    evidence_checked=["India Code Sec. 22"],
                    commercial_training_permitted=True,
                )

            dossiers = [{"gutenberg_id": 11}, {"gutenberg_id": 84}]
            val = validate_gutenberg_legal_ledger(dossiers, log)
            self.assertTrue(val["valid"])
            self.assertEqual(val["human_decisions_logged"], 1)
            self.assertEqual(val["legally_approved_books"], 0)
            self.assertEqual(val["pending_legal_review_books"], 1)


if __name__ == "__main__":
    unittest.main()
