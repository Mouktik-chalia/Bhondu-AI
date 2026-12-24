"""Unit tests for Phase 37 commercial-safe corpus audit, license gate, and quality validator."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_corpus_sources import audit_existing_sources  # noqa: E402
from ingest_approved_datasets import (  # noqa: E402
    LicenseGateError,
    check_license_gate,
    ingest_manifest_entry,
)
from validate_corpus_quality import (  # noqa: E402
    classify_language_group,
    clean_preserve_structure,
    detect_low_info_or_boilerplate,
    validate_staging_corpus,
)


class TestPhase37Corpus(unittest.TestCase):
    def test_license_gate_blocks_unapproved_or_unverified_sources(self) -> None:
        bad_entry = {
            "dataset_id": "repo_with_mit_badge_only",
            "approval_status": "approved",
            "commercial_use_permitted": True,
            "source_rights_verified": False,  # Repo badge alone MUST be rejected!
            "ai_training_status": "permitted",
            "license_name": "MIT",
            "source_url": "https://example.com/data.jsonl",
        }
        with self.assertRaises(LicenseGateError):
            check_license_gate(bad_entry)

        pending_entry = dict(bad_entry, source_rights_verified=True, approval_status="pending")
        with self.assertRaises(LicenseGateError):
            check_license_gate(pending_entry)

    def test_ingest_dry_run_passes_only_for_verified_approved_entry(self) -> None:
        good_entry = {
            "dataset_id": "verified_test_ds",
            "approval_status": "approved",
            "commercial_use_permitted": True,
            "source_rights_verified": True,
            "ai_training_status": "permitted",
            "license_name": "CC0-1.0",
            "source_url": "https://example.com/verified.jsonl",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            res = ingest_manifest_entry(good_entry, output_root=Path(tmpdir), execute=False)
            self.assertEqual(res["mode"], "dry_run")
            self.assertFalse(res["downloaded"])

    def test_devanagari_is_quarantined_never_transliterated(self) -> None:
        txt = "यह हिंदी टेक्स्ट है।"
        self.assertEqual(classify_language_group(txt), "devanagari_quarantined")
        self.assertIn("devanagari_quarantined", detect_low_info_or_boilerplate(txt))
        self.assertEqual(clean_preserve_structure(txt), txt)

    def test_language_classification_distinguishes_en_hinglish_mixed(self) -> None:
        self.assertEqual(
            classify_language_group("Photosynthesis converts light energy into chemical energy."),
            "english",
        )
        self.assertEqual(
            classify_language_group("Bhai aaj ka plan kya hai aur hum kab milenge?"),
            "roman_hinglish",
        )
        self.assertEqual(
            classify_language_group(
                "Automated software testing ensures long-term reliability and prevents "
                "regressions across production releases, aur team confidence badhta hai."
            ),
            "mixed",
        )

    def test_low_info_and_boilerplate_detection(self) -> None:
        self.assertIn("low_information_too_short", detect_low_info_or_boilerplate("hi there"))
        self.assertIn(
            "boilerplate_detected",
            detect_low_info_or_boilerplate("Read our cookie policy and all rights reserved."),
        )
        self.assertIn(
            "excessive_word_repetition",
            detect_low_info_or_boilerplate(" ".join(["test"] * 15)),
        )

    def test_validate_staging_corpus_reports_zero_leakage(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            d = Path(tmpdir)
            (d / "train.jsonl").write_text(
                json.dumps(
                    {
                        "text": (
                            "User: Bhai python virtual env kaise banaye?\n"
                            "Assistant: python -m venv .venv command run kar."
                        )
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (d / "val.jsonl").write_text(
                json.dumps(
                    {
                        "text": (
                            "User: Explain Newton's first law of motion simply.\n"
                            "Assistant: An object stays at rest or moves unless acted on."
                        )
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            (d / "test.jsonl").write_text(
                json.dumps(
                    {
                        "text": (
                            "User: Aaj dinner mein dal chawal bana dein kya?\n"
                            "Assistant: Haan best option hai, simple aur healthy."
                        )
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            rep = validate_staging_corpus(d)
            self.assertEqual(rep["total_records"], 3)
            self.assertFalse(rep["approved_for_commercial_training"])
            self.assertEqual(
                rep["leakage_check"]["exact_overlap"],
                {"train_val": 0, "train_test": 0, "val_test": 0},
            )

    def test_audit_existing_sources_does_not_claim_commercial_approval(self) -> None:
        rep = audit_existing_sources(Path("."))
        self.assertFalse(rep["approved_for_commercial_training"])
        self.assertIn("summary_counts", rep)


if __name__ == "__main__":
    unittest.main()
