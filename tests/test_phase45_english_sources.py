"""Unit tests for Phase 45 English corpus expansion registry and commercial-use gates."""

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
    check_acquisition_gate,
    generate_phase45_reports,
    get_phase45_english_expansion_sources,
    validate_source_entry,
)


class TestPhase45EnglishSources(unittest.TestCase):
    def test_phase45_sources_valid_and_download_disabled(self) -> None:
        sources = get_phase45_english_expansion_sources()
        self.assertGreaterEqual(len(sources), 6)
        by_id = {s["source_id"]: s for s in sources}
        for entry in sources:
            self.assertEqual(validate_source_entry(entry), [])
            self.assertFalse(entry["download_enabled"])
            self.assertFalse(check_acquisition_gate(entry)["allowed"])

        # Non-commercial dataset must be explicitly REJECTED
        no_robots = by_id["huggingface_no_robots"]
        self.assertEqual(no_robots["classification"], "REJECTED")
        self.assertTrue(no_robots["non_commercial_restriction"])
        self.assertFalse(
            check_acquisition_gate({**no_robots, "download_enabled": True}, downloads_enabled=True)[
                "allowed"
            ]
        )

        # OpenStax CC-BY-4.0 has no share-alike and is CONDITIONAL (never auto-approved)
        openstax = by_id["openstax_textbooks_cc_by"]
        self.assertEqual(openstax["classification"], "CONDITIONAL")
        self.assertFalse(openstax["non_commercial_restriction"])

    def test_generate_phase45_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reg_path, cmp_path = generate_phase45_reports(Path(tmpdir))
            reg = json.loads(reg_path.read_text(encoding="utf-8"))
            cmp_data = json.loads(cmp_path.read_text(encoding="utf-8"))
            self.assertFalse(reg["downloads_executed"])
            self.assertFalse(reg["downloads_enabled_default"])
            self.assertEqual(reg["validation_errors"], {})
            self.assertEqual(len(cmp_data["top_five_english_sources"]), 5)


if __name__ == "__main__":
    unittest.main()
