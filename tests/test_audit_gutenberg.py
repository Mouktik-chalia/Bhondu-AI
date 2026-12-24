"""Unit tests for scripts/audit_gutenberg.py."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_gutenberg import audit_book_text, run_audit  # noqa: E402


class TestAuditGutenberg(unittest.TestCase):
    def test_audit_book_text_detects_markers_metadata_and_duplicates(self) -> None:
        sample = (
            "Title: Sample Book\n"
            "Author: Test Author\n\n"
            "*** START OF THE PROJECT GUTENBERG EBOOK SAMPLE BOOK ***\n\n"
            "This is a sufficiently long paragraph repeated exactly twice in the body text.\n\n"
            "This is a sufficiently long paragraph repeated exactly twice in the body text.\n\n"
            "A unique closing paragraph finishes the sample text cleanly.\n\n"
            "*** END OF THE PROJECT GUTENBERG EBOOK SAMPLE BOOK ***\n"
            "Footer boilerplate text here.\n"
        )
        raw = sample.encode("utf-8")
        sha = hashlib.sha256(raw).hexdigest()
        meta = {
            "gutenberg_id": 11,
            "title": "Sample Book",
            "filename": "sample.txt",
            "source_url": "https://www.gutenberg.org/ebooks/11",
            "size_bytes": len(raw),
            "sha256": sha,
            "copyright_review_status": "human_legal_review_required",
            "approved_for_training": False,
        }
        res = audit_book_text(sample, meta, len(raw), sha)
        self.assertTrue(res["sha256_matches_manifest"])
        self.assertTrue(res["size_matches_manifest"])
        self.assertTrue(res["has_gutenberg_start_marker"])
        self.assertTrue(res["has_gutenberg_end_marker"])
        self.assertEqual(res["detected_title"], "Sample Book")
        self.assertEqual(res["detected_author"], "Test Author")
        self.assertEqual(res["duplicate_paragraphs_long_60plus"], 1)
        self.assertEqual(res["replacement_char_count"], 0)
        self.assertGreater(res["header_chars_detected"], 0)
        self.assertGreater(res["footer_chars_detected"], 0)

    def test_run_audit_preserves_raw_file_and_writes_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            raw_dir = root / "raw"
            raw_dir.mkdir()
            content = (
                b"*** START OF THE PROJECT GUTENBERG EBOOK X ***\n"
                b"Hello world paragraph.\n"
                b"*** END OF THE PROJECT GUTENBERG EBOOK X ***\n"
            )
            book_path = raw_dir / "pg11.txt"
            book_path.write_bytes(content)

            manifest_path = raw_dir / "acquisition_manifest.json"
            manifest_path.write_text(
                json.dumps(
                    {
                        "books": [
                            {
                                "gutenberg_id": 11,
                                "title": "X",
                                "filename": "pg11.txt",
                                "source_url": "https://www.gutenberg.org/ebooks/11",
                                "size_bytes": len(content),
                                "sha256": hashlib.sha256(content).hexdigest(),
                                "copyright_review_status": "human_legal_review_required",
                                "approved_for_training": False,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            out_path = root / "audit" / "audit_summary.json"
            summary = run_audit(raw_dir, manifest_path, out_path)
            self.assertEqual(summary["total_books"], 1)
            self.assertTrue(out_path.is_file())
            self.assertEqual(book_path.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
