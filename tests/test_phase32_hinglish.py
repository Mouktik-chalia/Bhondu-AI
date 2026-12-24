"""Unit tests for Phase 32 expanded Hinglish generation, quality scoring, and balancing."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from balance_bilingual_corpus import balance_corpus  # noqa: E402
from generate_hinglish_corpus import generate_expanded_pilot  # noqa: E402
from score_hinglish_quality import score_corpus  # noqa: E402


class TestPhase32Hinglish(unittest.TestCase):
    def test_generate_expanded_pilot_5000_unique_and_labelled_synthetic(self) -> None:
        rows_a = generate_expanded_pilot(count=5000, seed=42)
        rows_b = generate_expanded_pilot(count=5000, seed=42)
        self.assertEqual(len(rows_a), 5000)
        self.assertEqual(len({r["text"] for r in rows_a}), 5000)
        self.assertEqual([r["id"] for r in rows_a], [r["id"] for r in rows_b])
        for row in rows_a[:50]:
            self.assertEqual(row["origin"], "synthetic")
            self.assertFalse(row["is_human_written"])
            self.assertEqual(row["script"], "latin")

    def test_score_corpus_detects_duplicates_devanagari_and_pii(self) -> None:
        rows = [
            {
                "id": "1",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: Bhai kya haal hai aaj?\nAssistant: Sab badhiya yaar, tu bata.",
            },
            {
                "id": "2",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: Bhai kya haal hai aaj?\nAssistant: Sab badhiya yaar, tu bata.",
            },
            {
                "id": "3",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: नमस्ते\nAssistant: email test@example.com",
            },
        ]
        summary, review = score_corpus(rows, review_sample_size=2, seed=42)
        self.assertEqual(summary["total_records"], 3)
        self.assertEqual(summary["exact_duplicate_rows"], 1)
        self.assertEqual(summary["devanagari_contaminated_rows"], 1)
        self.assertEqual(summary["pii_pattern_rows"], 1)
        self.assertEqual(len(review), 2)

    def test_balance_corpus_achieves_target_without_duplicating_or_discarding_silently(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            en_dir = root / "en"
            en_dir.mkdir()
            (en_dir / "book.txt").write_text(
                "\n\n".join(
                    (
                        f"English paragraph number {i} explaining science and literature "
                        "with clear natural prose and varied sentence structure for testing."
                    )
                    for i in range(60)
                ),
                encoding="utf-8",
            )
            hg_path = root / "hg.jsonl"
            hg_rows = generate_expanded_pilot(count=20, seed=42)
            hg_path.write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in hg_rows) + "\n",
                encoding="utf-8",
            )
            out_dir = root / "balanced"
            summary = balance_corpus([en_dir], [hg_path], out_dir, target_english_word_ratio=0.70)
            self.assertFalse(summary["approved_for_commercial_training"])
            self.assertEqual(
                summary["overlap_check"], {"train_val": 0, "train_test": 0, "val_test": 0}
            )
            self.assertEqual(
                sum(s["records"] for s in summary["splits"].values()),
                summary["total_balanced_records"],
            )
            # No silent discarding: excluded English rows are saved separately.
            if summary["excluded_english_records_saved_separately"] > 0:
                self.assertTrue((out_dir / "unselected_english_pool.jsonl").is_file())


if __name__ == "__main__":
    unittest.main()
