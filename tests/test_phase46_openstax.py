"""Unit tests for Phase 46 OpenStax pilot approval gates, cleaning, and checksums."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from phase46_openstax_pilot import (  # noqa: E402
    check_openstax_book_gate,
    extract_openstax_text,
    generate_phase46_reports,
    get_openstax_pilot_candidates,
    validate_cleaned_openstax,
)


class TestPhase46OpenStaxPilot(unittest.TestCase):
    def test_default_candidates_disabled_and_unapproved(self) -> None:
        books = get_openstax_pilot_candidates()
        self.assertEqual(len(books), 3)
        for book in books:
            self.assertEqual(book["approval_status"], "PENDING_SOURCE_REVIEW")
            self.assertFalse(book["download_enabled"])
            self.assertEqual(book["origin_type"], "licensed_third_party")
            self.assertEqual(book["dataset_stream"], "pretraining_text")
            gate = check_openstax_book_gate(book, execute=True)
            self.assertFalse(gate["allowed"])
            self.assertEqual(gate["mode"], "blocked")

    def test_gate_allows_only_complete_explicit_approval_with_execute(self) -> None:
        book = {
            **get_openstax_pilot_candidates()[0],
            "approval_status": "APPROVED",
            "download_enabled": True,
            "edition_verified": True,
            "reviewer_id": "human_reviewer",
            "approval_date": "2026-12-24",
        }
        dry = check_openstax_book_gate(book, execute=False)
        self.assertFalse(dry["allowed"])
        self.assertEqual(dry["mode"], "dry_run")

        live = check_openstax_book_gate(book, execute=True)
        self.assertTrue(live["allowed"])
        self.assertEqual(live["mode"], "execute")

        bad_lic = {**book, "license_name": "CC-BY-NC-4.0"}
        self.assertFalse(check_openstax_book_gate(bad_lic, execute=True)["allowed"])

    def test_html_extraction_and_checksum_provenance(self) -> None:
        raw_html = (
            "<html><head><style>body{}</style></head><body>"
            "<h1>Variables in Python</h1>"
            "<p>A variable stores a value.</p>"
            "<figure><img src='third_party.png'/><figcaption>Credit X</figcaption></figure>"
            "<aside>External sidebar ad</aside>"
            "<script>alert(1)</script>"
            "</body></html>"
        )
        cleaned = extract_openstax_text(raw_html)
        self.assertIn("Variables in Python", cleaned)
        self.assertIn("A variable stores a value.", cleaned)
        self.assertNotIn("Credit X", cleaned)
        self.assertNotIn("External sidebar ad", cleaned)
        self.assertNotIn("alert(1)", cleaned)

        book = get_openstax_pilot_candidates()[0]
        meta = validate_cleaned_openstax(raw_html.encode("utf-8"), cleaned, book=book)
        self.assertEqual(len(meta["raw_sha256"]), 64)
        self.assertEqual(len(meta["cleaned_sha256"]), 64)
        self.assertTrue(meta["separate_from_hinglish_sft"])
        self.assertFalse(meta["suspicious_deletion"])

    def test_generate_phase46_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            json_path, csv_path = generate_phase46_reports(Path(tmpdir))
            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertFalse(data["downloads_executed"])
            self.assertEqual(data["summary"]["approved_books"], 0)
            self.assertTrue(csv_path.is_file())


if __name__ == "__main__":
    unittest.main()
