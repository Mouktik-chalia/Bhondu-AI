"""Unit tests for scripts/validate_gutenberg_manifest.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from validate_gutenberg_manifest import (  # noqa: E402
    india_section22_public_domain_year,
    validate_book_entry,
    validate_gutenberg_manifest,
)


def _sample_book(**overrides: object) -> dict[str, object]:
    book: dict[str, object] = {
        "gutenberg_id": 11,
        "title": "Alice's Adventures in Wonderland",
        "author": "Lewis Carroll (Charles Lutwidge Dodgson)",
        "author_death_year": 1898,
        "original_publication_year": 1865,
        "translator_or_editor": None,
        "source_url": "https://www.gutenberg.org/ebooks/11",
        "copyright_review_status": "human_legal_review_required",
        "acquisition_status": "not_downloaded",
        "content_sha256": None,
        "metadata_verification_status": "verified",
        "metadata_sources": [
            "https://www.gutenberg.org/ebooks/11",
            "https://www.britannica.com/biography/Lewis-Carroll",
        ],
        "verification_notes": "Cross-checked author death year and publication year.",
    }
    book.update(overrides)
    return book


class TestGutenbergManifest(unittest.TestCase):
    def test_template_validates_schema_but_fails_require_approved(self) -> None:
        template = Path("data/gutenberg_candidates_template.json")
        summary = validate_gutenberg_manifest(template, reference_year=2026, require_approved=False)
        self.assertEqual(summary["total_books"], 10)
        self.assertEqual(summary["approved_count"], 0)
        self.assertEqual(summary["needs_review_count"], 10)

        with self.assertRaises(ValueError):
            validate_gutenberg_manifest(template, reference_year=2026, require_approved=True)

    def test_india_section22_term_calculation_and_gate(self) -> None:
        self.assertEqual(india_section22_public_domain_year(1965), 2026)
        self.assertEqual(india_section22_public_domain_year(1946), 2007)

        recent_author = _sample_book(
            gutenberg_id=999999,
            title="Modern Book",
            author="Recent Author",
            author_death_year=1970,
            original_publication_year=1960,
            source_url="https://www.gutenberg.org/ebooks/999999",
            copyright_review_status="approved_for_commercial_training",
        )
        with self.assertRaises(ValueError):
            validate_book_entry(recent_author, reference_year=2026, require_approved=True)

    def test_duplicate_ids_and_invalid_fields_rejected(self) -> None:
        valid_book = _sample_book()
        with tempfile.TemporaryDirectory() as tmpdir:
            dup_path = Path(tmpdir) / "dup.json"
            dup_path.write_text(
                json.dumps({"schema_version": 1, "books": [valid_book, valid_book]}),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                validate_gutenberg_manifest(dup_path)

        with self.assertRaises(ValueError):
            validate_book_entry(_sample_book(source_url="http://example.com/11"))
        with self.assertRaises(ValueError):
            validate_book_entry(_sample_book(content_sha256="not-a-sha"))

    def test_metadata_verification_fields_and_invalid_sources_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_book_entry(_sample_book(metadata_verification_status="maybe"))
        with self.assertRaises(ValueError):
            validate_book_entry(
                _sample_book(metadata_verification_status="verified", metadata_sources=[])
            )
        with self.assertRaises(ValueError):
            validate_book_entry(_sample_book(metadata_sources=["not-a-url"]))
        with self.assertRaises(ValueError):
            validate_book_entry(_sample_book(verification_notes="   "))


if __name__ == "__main__":
    unittest.main()
