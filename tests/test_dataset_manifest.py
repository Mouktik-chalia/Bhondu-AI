"""Unit tests for Bhondu AI's dataset manifest and provenance validation."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from bhondu_ai.data import (
    MANIFEST_CATEGORIES,
    MANIFEST_VERSION,
    DatasetManifest,
    DatasetProvenance,
    load_dataset_manifest,
    verify_manifest_for_category,
)


def _approved_entry(**overrides: str) -> dict[str, str]:
    entry = {
        "name": "Synthetic Public Domain Sample",
        "source_url": "https://example.org/synthetic-corpus",
        "publisher": "Example Research Group",
        "license_name": "CC0-1.0",
        "commercial_use": "allowed",
        "ai_ml_training": "allowed",
        "attribution_requirements": "None",
        "share_alike_requirements": "None",
        "restrictions": "None",
        "verification_date": "2026-12-24",
        "provenance_notes": "Synthetic example entry for unit tests only.",
        "approval_status": "approved",
    }
    entry.update(overrides)
    return entry


class TestDatasetManifest(unittest.TestCase):
    def test_template_manifest_schema_valid_but_not_approved(self) -> None:
        template_path = Path("data/manifest_template.json")
        manifest = load_dataset_manifest(template_path, require_approved=False)
        self.assertEqual(manifest.manifest_version, MANIFEST_VERSION)
        self.assertEqual(len(manifest.pretraining_text), 1)
        self.assertEqual(manifest.sft_conversations, [])
        self.assertEqual(manifest.validation_data, [])
        self.assertEqual(manifest.test_data, [])

        # Template contains placeholder with unknown/pending status and must fail approval gate.
        with self.assertRaises(ValueError):
            load_dataset_manifest(template_path, require_approved=True)

    def test_valid_approved_manifest_passes_strict_validation(self) -> None:
        payload = {
            "manifest_version": MANIFEST_VERSION,
            "project_name": "bhondu-ai",
            "pretraining_text": [_approved_entry()],
            "sft_conversations": [_approved_entry(name="SFT Sample")],
            "validation_data": [_approved_entry(name="Val Sample")],
            "test_data": [_approved_entry(name="Test Sample")],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "manifest.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            manifest = load_dataset_manifest(path, require_approved=True)
            for category in MANIFEST_CATEGORIES:
                self.assertEqual(len(getattr(manifest, category)), 1)

    def test_missing_required_field_raises(self) -> None:
        bad = _approved_entry()
        del bad["license_name"]
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(bad)

    def test_invalid_url_date_and_statuses_raise(self) -> None:
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(_approved_entry(source_url="not-a-url"))
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(_approved_entry(verification_date="24-12-2026"))
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(_approved_entry(commercial_use="maybe"))
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(_approved_entry(ai_ml_training="maybe"))
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(_approved_entry(approval_status="draft"))

    def test_unclear_or_prohibited_terms_fail_approval_gate(self) -> None:
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(
                _approved_entry(ai_ml_training="unknown"),
                require_approved=True,
            )
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(
                _approved_entry(ai_ml_training="prohibited"),
                require_approved=True,
            )
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(
                _approved_entry(commercial_use="unknown"),
                require_approved=True,
            )
        with self.assertRaises(ValueError):
            DatasetProvenance.from_dict(
                _approved_entry(approval_status="pending_review"),
                require_approved=True,
            )

    def test_missing_manifest_and_bad_version_raise(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_dataset_manifest("data/does_not_exist.json")
        with self.assertRaises(ValueError):
            DatasetManifest.from_dict({"manifest_version": 999})

    def test_verify_manifest_for_category_enforces_approval_and_separation(self) -> None:
        payload = {
            "manifest_version": MANIFEST_VERSION,
            "project_name": "bhondu-ai",
            "pretraining_text": [_approved_entry(name="Approved Pretrain")],
            "sft_conversations": [],
            "validation_data": [],
            "test_data": [],
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "manifest.json"
            path.write_text(json.dumps(payload), encoding="utf-8")

            entries = verify_manifest_for_category(
                path,
                category="pretraining_text",
                dataset_name="Approved Pretrain",
            )
            self.assertEqual(len(entries), 1)

            # Empty category rejected.
            with self.assertRaises(ValueError):
                verify_manifest_for_category(path, category="sft_conversations")
            # Pretraining dataset cannot be used as SFT dataset.
            with self.assertRaises(ValueError):
                verify_manifest_for_category(
                    path,
                    category="sft_conversations",
                    dataset_name="Approved Pretrain",
                )
            # Template manifest rejected.
            with self.assertRaises(ValueError):
                verify_manifest_for_category("data/manifest_template.json", "pretraining_text")


if __name__ == "__main__":
    unittest.main()
