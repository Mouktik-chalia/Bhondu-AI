"""Unit tests for Phase 31 inventory, Roman Hinglish pilot, and bilingual staging."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from generate_hinglish_corpus import CATEGORY_TARGETS, generate_pilot  # noqa: E402
from prepare_bilingual_corpus import (  # noqa: E402
    classify_language_script,
    prepare_bilingual_staging,
)
from validate_hinglish_corpus import validate_corpus_file, validate_record  # noqa: E402


class TestPhase31HinglishAndBilingual(unittest.TestCase):
    def test_generate_pilot_deterministic_and_exact_category_counts(self) -> None:
        r1 = generate_pilot(seed=42)
        r2 = generate_pilot(seed=42)
        self.assertEqual(len(r1), 500)
        self.assertEqual([r["text"] for r in r1], [r["text"] for r in r2])

        counts: dict[str, int] = {}
        for row in r1:
            self.assertEqual(row["origin"], "synthetic")
            self.assertFalse(row["is_human_written"])
            self.assertEqual(validate_record(row), [])
            counts[row["category"]] = counts.get(row["category"], 0) + 1
        self.assertEqual(counts, CATEGORY_TARGETS)

    def test_validator_rejects_devanagari_pii_and_duplicates(self) -> None:
        base = generate_pilot(seed=42)[0]
        bad_dev = dict(base, text="User: नमस्ते\nAssistant: ठीक है")
        self.assertIn("contains_devanagari", validate_record(bad_dev))

        bad_email = dict(base, text="User: Contact me at test@example.com\nAssistant: Okay yaar.")
        self.assertIn("contains_pii_pattern", validate_record(bad_email))

        bad_phone = dict(base, text="User: Call me on 9876543210\nAssistant: Sure bhai.")
        self.assertIn("contains_pii_pattern", validate_record(bad_phone))

        bad_origin = dict(base, origin="synthetic", is_human_written=True)
        self.assertIn("synthetic_falsely_marked_human", validate_record(bad_origin))

        with tempfile.TemporaryDirectory() as tmpdir:
            p = Path(tmpdir) / "dup.jsonl"
            p.write_text(json.dumps(base) + "\n" + json.dumps(base) + "\n", encoding="utf-8")
            summary = validate_corpus_file(p)
            self.assertFalse(summary["passed"])
            self.assertEqual(summary["duplicate_records"], 1)

    def test_classify_and_bilingual_staging_zero_overlap(self) -> None:
        self.assertEqual(
            classify_language_script("This is a purely English sentence about physics."),
            "english",
        )
        self.assertEqual(
            classify_language_script("Bhai kya haal hai, aaj ka plan kya hai yaar?"),
            "roman_hinglish",
        )
        self.assertEqual(
            classify_language_script("यह देवनागरी हिंदी वाक्य है।"),
            "devanagari_rejected",
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            en_dir = root / "en"
            en_dir.mkdir()
            (en_dir / "book.txt").write_text(
                "\n\n".join(
                    f"English paragraph number {i} discussing science and history clearly."
                    for i in range(15)
                ),
                encoding="utf-8",
            )
            hg_path = root / "hg.jsonl"
            hg_rows = generate_pilot(seed=42)[:15]
            hg_path.write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in hg_rows) + "\n",
                encoding="utf-8",
            )

            out_dir = root / "staging"
            meta = prepare_bilingual_staging([en_dir], hg_path, out_dir, seed=42)
            self.assertFalse(meta["approved_for_commercial_training"])
            self.assertEqual(
                meta["overlap_check"], {"train_val": 0, "train_test": 0, "val_test": 0}
            )
            self.assertEqual(
                sum(s["records"] for s in meta["splits"].values()),
                meta["unique_records_total"],
            )


if __name__ == "__main__":
    unittest.main()
