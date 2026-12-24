"""Synthetic unit tests for scripts/audit_cosmopedia.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_cosmopedia import analyze_samples, main, save_subset_jsonl  # noqa: E402


class TestAuditCosmopedia(unittest.TestCase):
    def test_analyze_samples_detects_duplicates_formulaic_and_incomplete(self) -> None:
        clean_para = (
            "Photosynthesis converts light energy into chemical energy inside plant cells. "
            "Chlorophyll absorbs sunlight mainly in the blue and red wavelengths. "
        ) * 12
        records = [
            {
                "text": clean_para.strip(),
                "format": "textbook_academic_tone",
                "audience": "college_students",
                "seed_data": "openstax",
            },
            {
                # Exact duplicate of row 0.
                "text": clean_para.strip(),
                "format": "textbook_academic_tone",
                "audience": "college_students",
                "seed_data": "openstax",
            },
            {
                # Incomplete + formulaic + boilerplate.
                "text": "In conclusion, as an AI note: this cut off mid sentence",
                "format": "blogpost",
                "audience": "general",
                "seed_data": "openstax",
            },
            {
                # Devanagari detection check.
                "text": "यह एक हिंदी वाक्य है और इसमें देवनागरी लिपि है। " * 5,
                "format": "story",
                "audience": "children",
                "seed_data": "stories",
            },
        ]

        metrics = analyze_samples(records, subset_name="openstax")
        self.assertEqual(metrics["sample_count"], 4)
        self.assertEqual(metrics["exact_duplicate_rows"], 1)
        self.assertGreaterEqual(metrics["incomplete_ending_count"], 1)
        self.assertEqual(metrics["devanagari_rows"], 1)
        self.assertGreaterEqual(metrics["boilerplate_or_disclaimer_rows"], 1)
        self.assertTrue(any(p == "in conclusion" for p, _ in metrics["top_formulaic_phrases"]))
        self.assertEqual(len(metrics["good_examples"]), 1)
        self.assertGreaterEqual(len(metrics["poor_examples"]), 1)

    def test_analyze_only_cli_mode_writes_summary_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            rows = [
                {
                    "subset": "openstax",
                    "row_index": 0,
                    "text": "Energy conservation is a fundamental principle of physics. " * 10,
                    "format": "textbook",
                    "audience": "college_students",
                    "seed_data": "openstax",
                }
            ]
            save_subset_jsonl(rows, out_dir / "openstax_sample.jsonl")

            rc = main(
                [
                    "--subsets",
                    "openstax",
                    "--output-dir",
                    str(out_dir),
                    "--analyze-only",
                ]
            )
            self.assertEqual(rc, 0)
            summary_path = out_dir / "audit_summary.json"
            self.assertTrue(summary_path.is_file())
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["subsets"]["openstax"]["sample_count"], 1)


if __name__ == "__main__":
    unittest.main()
