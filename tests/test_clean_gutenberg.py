"""Unit tests for scripts/clean_gutenberg.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from clean_gutenberg import clean_gutenberg_text, process_books  # noqa: E402


class TestCleanGutenberg(unittest.TestCase):
    def test_strips_boilerplate_and_copyright_caption_while_preserving_literature(self) -> None:
        raw = (
            "Title: Demo\r\n"
            "*** START OF THE PROJECT GUTENBERG EBOOK DEMO ***\r\n"
            "\r\n\r\n\r\n"
            "Chapter I\r\n\r\n"
            "  _To Mrs. Saville, England._\r\n\r\n"
            "[_Copyright 1894 by George Allen._]]\r\n\r\n"
            "“Beau—ootiful Soo—oop!”\r\n"
            "“Beau—ootiful Soo—oop!”\r\n"
            "“Beau—ootiful Soo—oop!”\r\n\r\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK DEMO ***\r\n"
            "License boilerplate footer.\r\n"
        )
        cleaned1, stats1 = clean_gutenberg_text(raw)
        cleaned2, _ = clean_gutenberg_text(raw)

        # Deterministic
        self.assertEqual(cleaned1, cleaned2)
        # Boilerplate & caption removed
        self.assertNotIn("START OF THE PROJECT GUTENBERG", cleaned1)
        self.assertNotIn("END OF THE PROJECT GUTENBERG", cleaned1)
        self.assertNotIn("License boilerplate footer", cleaned1)
        self.assertNotIn("Copyright 1894 by George Allen", cleaned1)
        self.assertEqual(stats1["removals"]["copyright_caption_lines"], 1)
        self.assertGreater(stats1["removals"]["gutenberg_header_chars"], 0)
        self.assertGreater(stats1["removals"]["gutenberg_footer_chars"], 0)
        # Literary content, indentation, and repeated refrains preserved
        self.assertIn("Chapter I", cleaned1)
        self.assertIn("  _To Mrs. Saville, England._", cleaned1)
        self.assertEqual(cleaned1.count("“Beau—ootiful Soo—oop!”"), 3)
        self.assertNotIn("\r", cleaned1)
        self.assertNotIn("\n\n\n", cleaned1)

    def test_strips_inline_and_multiline_1894_copyright_without_damaging_text(self) -> None:
        raw = (
            "*** START OF THE PROJECT GUTENBERG EBOOK PRIDE ***\n\n"
            "Some literary sentence about Elizabeth.\n\n"
            "[Illustration: [_Copyright 1894 by George Allen._]]\n\n"
            "[Illustration: “The entreaties of several” [_Copyright 1894 by George\nAllen._]]\n\n"
            "A legitimate sentence mentioning copyright law stays intact.\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK PRIDE ***\n"
        )
        cleaned, stats = clean_gutenberg_text(raw)
        self.assertNotIn("Copyright 1894 by George", cleaned)
        self.assertEqual(stats["removals"]["copyright_caption_lines"], 2)
        self.assertIn("“The entreaties of several”", cleaned)
        self.assertIn("A legitimate sentence mentioning copyright law stays intact.", cleaned)

    def test_dry_run_and_execute_preserve_raw_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            raw_dir = root / "raw"
            out_dir = root / "processed"
            summary_path = root / "audit" / "cleaning_summary.json"
            raw_dir.mkdir()

            raw_bytes = (
                b"*** START OF THE PROJECT GUTENBERG EBOOK T ***\n"
                b"Hello literary world.\n"
                b"*** END OF THE PROJECT GUTENBERG EBOOK T ***\n"
                b"Footer.\n"
            )
            book_file = raw_dir / "pg11.txt"
            book_file.write_bytes(raw_bytes)
            manifest = raw_dir / "acquisition_manifest.json"
            manifest.write_text(
                json.dumps(
                    {
                        "books": [
                            {
                                "gutenberg_id": 11,
                                "title": "T",
                                "filename": "pg11.txt",
                                "copyright_review_status": "human_legal_review_required",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            # Dry-run writes nothing.
            process_books(raw_dir, manifest, out_dir, summary_path, execute=False)
            self.assertFalse((out_dir / "pg11.txt").exists())
            self.assertFalse(summary_path.exists())
            self.assertEqual(book_file.read_bytes(), raw_bytes)

            # Execute writes cleaned file and summary, keeping raw untouched.
            summary = process_books(raw_dir, manifest, out_dir, summary_path, execute=True)
            self.assertEqual(summary["mode"], "execute")
            self.assertTrue((out_dir / "pg11.txt").is_file())
            self.assertTrue(summary_path.is_file())
            self.assertEqual(book_file.read_bytes(), raw_bytes)
            self.assertFalse(summary["books"][0]["approved_for_training"])


if __name__ == "__main__":
    unittest.main()
