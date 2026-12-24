"""Unit tests for Phase 43 source registry, legal gates, quarantine, and download defaults."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from phase43_source_registry import (  # noqa: E402
    VALID_CLASSIFICATIONS,
    build_corpus_targets,
    check_acquisition_gate,
    generate_phase43_reports,
    get_source_registry,
    screen_record_for_quarantine,
    validate_source_entry,
)


class TestPhase43SourcePipeline(unittest.TestCase):
    def test_all_registry_sources_valid_and_download_disabled_by_default(self) -> None:
        registry = get_source_registry()
        self.assertGreaterEqual(len(registry), 10)
        seen_ids: set[str] = set()
        for entry in registry:
            sid = entry["source_id"]
            self.assertNotIn(sid, seen_ids)
            seen_ids.add(sid)
            errs = validate_source_entry(entry)
            self.assertEqual(errs, [], f"Invalid entry {sid}: {errs}")
            self.assertIn(entry["classification"], VALID_CLASSIFICATIONS)
            self.assertFalse(entry["download_enabled"], f"{sid} must default to download disabled")

            gate = check_acquisition_gate(entry)
            self.assertFalse(gate["allowed"])
            self.assertTrue(gate["quarantined"])

    def test_acquisition_gate_enforces_classification_and_per_source_approval(self) -> None:
        approved = {
            "source_id": "test_src",
            "classification": "APPROVED",
            "download_enabled": True,
            "non_commercial_restriction": False,
        }
        # Global default still blocks
        self.assertFalse(check_acquisition_gate(approved, downloads_enabled=False)["allowed"])
        # Explicitly enabled + APPROVED passes
        self.assertTrue(check_acquisition_gate(approved, downloads_enabled=True)["allowed"])

        # Non-APPROVED blocked even when downloads enabled
        for cls_name in ("CONDITIONAL", "NEEDS_LEGAL_REVIEW", "REJECTED"):
            bad = {**approved, "classification": cls_name}
            self.assertFalse(check_acquisition_gate(bad, downloads_enabled=True)["allowed"])

        # NC restriction blocked
        nc = {**approved, "non_commercial_restriction": True}
        self.assertFalse(check_acquisition_gate(nc, downloads_enabled=True)["allowed"])

    def test_quarantine_screens_devanagari_pii_and_empty(self) -> None:
        self.assertTrue(screen_record_for_quarantine("")["quarantined"])
        self.assertIn(
            "devanagari_script_excluded",
            screen_record_for_quarantine("नमस्ते bhai")["reasons"],
        )
        self.assertIn(
            "pii_pattern_detected",
            screen_record_for_quarantine("email me at user@example.com")["reasons"],
        )
        self.assertIn(
            "pii_pattern_detected",
            screen_record_for_quarantine("call 9876543210 now")["reasons"],
        )
        self.assertFalse(
            screen_record_for_quarantine("Aaj chai peene chale kya yaar?")["quarantined"]
        )

    def test_corpus_targets_and_report_generation(self) -> None:
        targets = build_corpus_targets(approved_hinglish_words=20421, approved_english_words=0)
        stage2 = targets["staged_targets"][1]
        self.assertEqual(stage2["english_gap_words"], 3_500_000)
        self.assertEqual(stage2["roman_hinglish_gap_words"], 1_479_579)

        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            audit_path, targets_path = generate_phase43_reports(root)
            audit = json.loads(audit_path.read_text(encoding="utf-8"))
            self.assertFalse(audit["downloads_executed"])
            self.assertFalse(audit["downloads_enabled_default"])
            self.assertEqual(audit["validation_errors"], {})
            self.assertTrue(targets_path.is_file())


if __name__ == "__main__":
    unittest.main()
