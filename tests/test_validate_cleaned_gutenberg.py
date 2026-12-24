"""Unit tests for scripts/validate_cleaned_gutenberg.py."""

from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_cleaned_gutenberg import validate_pair  # noqa: E402


class TestValidateCleanedGutenberg(unittest.TestCase):
    def test_valid_cleaned_book_passes_all_checks(self) -> None:
        body_text = (
            "Chapter I\n\n"
            "“Hello there,” said Alice with great curiosity and joy. "
            "She looked around the quiet garden and noticed the bright flowers, "
            "the warm afternoon sunlight, the gentle breeze moving through the tall trees, "
            "and the winding path leading toward a tiny wooden door beside the hedge. "
            "Everything felt peaceful, wondrous, and wonderfully clear to her eyes. "
            "She took a deep breath, adjusted her ribbon, smiled warmly to herself, "
            "and walked forward along the cobblestones with quiet determination to see "
            "what curious adventures awaited her beyond the old garden wall.\n\n"
        )
        # Build a realistic book where the single caption line is < 2% of body words.
        long_body = body_text * 5
        raw = (
            "*** START OF THE PROJECT GUTENBERG EBOOK DEMO ***\n\n"
            + long_body
            + "[_Copyright 1894 by George Allen._]]\n\n"
            + "The story ended peacefully under the bright stars.\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK DEMO ***\n"
            "Project Gutenberg Literary Archive Foundation footer.\n"
        )
        cleaned = long_body + "The story ended peacefully under the bright stars.\n"
        rb = raw.encode("utf-8")
        cb = cleaned.encode("utf-8")
        meta = {
            "gutenberg_id": 11,
            "title": "Demo",
            "filename": "demo.txt",
            "input_sha256": hashlib.sha256(rb).hexdigest(),
            "output_sha256": hashlib.sha256(cb).hexdigest(),
        }
        res = validate_pair(raw, cleaned, meta, rb, cb, sample_passages=20, seed=42)
        self.assertTrue(res["passed"])
        self.assertEqual(res["remaining_boilerplate_hits"], 0)
        self.assertEqual(res["remaining_1894_copyright_hits"], 0)
        self.assertEqual(res["matched_passages"], res["sampled_passages"])

    def test_detects_remaining_boilerplate_and_excessive_deletion(self) -> None:
        raw = (
            "*** START OF THE PROJECT GUTENBERG EBOOK DEMO ***\n\n"
            "Chapter I\n\n"
            "This is a long enough literary sentence to measure deletion.\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK DEMO ***\n"
        )
        bad_cleaned = "Project Gutenberg Literary Archive Foundation."
        rb = raw.encode("utf-8")
        cb = bad_cleaned.encode("utf-8")
        meta = {
            "gutenberg_id": 11,
            "title": "Demo",
            "filename": "demo.txt",
            "input_sha256": hashlib.sha256(rb).hexdigest(),
            "output_sha256": hashlib.sha256(cb).hexdigest(),
        }
        res = validate_pair(raw, bad_cleaned, meta, rb, cb)
        self.assertFalse(res["passed"])
        self.assertGreater(res["remaining_boilerplate_hits"], 0)
        self.assertTrue(res["suspicious_excessive_deletion"])

    def test_standalone_the_end_is_valid_ending(self) -> None:
        raw = (
            "*** START OF THE PROJECT GUTENBERG EBOOK ALICE ***\n\n"
            "The happy summer days passed peacefully.\n\n"
            "THE END\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK ALICE ***\n"
        )
        cleaned = "The happy summer days passed peacefully.\n\nTHE END\n"
        rb = raw.encode("utf-8")
        cb = cleaned.encode("utf-8")
        meta = {
            "gutenberg_id": 11,
            "title": "Alice",
            "filename": "alice.txt",
            "input_sha256": hashlib.sha256(rb).hexdigest(),
            "output_sha256": hashlib.sha256(cb).hexdigest(),
        }
        res = validate_pair(raw, cleaned, meta, rb, cb)
        self.assertTrue(res["ends_cleanly"])
        self.assertTrue(res["passed"])

    def test_standalone_finis_is_valid_ending(self) -> None:
        raw = (
            "*** START OF THE PROJECT GUTENBERG EBOOK EMMA ***\n\n"
            "The wedding was fully answered in the perfect happiness of the union.\n\n"
            "FINIS\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK EMMA ***\n"
        )
        cleaned = "The wedding was fully answered in the perfect happiness of the union.\n\nFINIS\n"
        rb = raw.encode("utf-8")
        cb = cleaned.encode("utf-8")
        meta = {
            "gutenberg_id": 158,
            "title": "Emma",
            "filename": "pg158_emma.txt",
            "input_sha256": hashlib.sha256(rb).hexdigest(),
            "output_sha256": hashlib.sha256(cb).hexdigest(),
        }
        res = validate_pair(raw, cleaned, meta, rb, cb)
        self.assertTrue(res["ends_cleanly"])
        self.assertTrue(res["passed"])


if __name__ == "__main__":
    unittest.main()
