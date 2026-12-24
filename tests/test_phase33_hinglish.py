"""Unit and regression tests for Phase 33 Hinglish quality repair and v3 rebuild."""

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
from build_hinglish_v3 import EXPECTED_CATEGORIES, build_v3_pilot  # noqa: E402
from score_hinglish_quality import filter_and_export_phase33, score_corpus  # noqa: E402


class TestPhase33Hinglish(unittest.TestCase):
    def test_repeated_templates_receive_heavy_penalty(self) -> None:
        rows = [
            {
                "id": f"rep_{i}",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": (
                    f"User: Mujhe topic{i} pe quick useful suggestion chahiye bhai.\n"
                    f"Assistant: Easy checklist: pehle exact goal define kar topic{i}, "
                    "ek realistic time slot block kar aur apna progress note karta reh."
                ),
            }
            for i in range(40)
        ]
        summary, _ = score_corpus(rows, review_sample_size=10, seed=42)
        self.assertGreater(summary["penalties"]["template_reuse_penalty"], 10.0)
        self.assertGreater(summary["penalties"]["repetition_penalty"], 10.0)
        self.assertLess(summary["overall_quality_score"], 75.0)

    def test_near_duplicates_detected_and_exported_to_rejected(self) -> None:
        rows = [
            {
                "id": "nd_1",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": (
                    "User: Python mein list comprehension kaise use karte hain?\n"
                    "Assistant: List comprehension ek compact tareeka hai nayi list banane ka "
                    "existing iterable se loop aur condition ke saath."
                ),
            },
            {
                "id": "nd_2",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": (
                    "User: Actually Python mein list comprehension kaise use karte hain?\n"
                    "Assistant: List comprehension ek compact tareeka hai nayi list banane ka "
                    "existing iterable se loop aur condition ke saath!"
                ),
            },
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            summary = filter_and_export_phase33(rows, Path(tmpdir), review_sample_size=5, seed=42)
            self.assertEqual(summary["accepted_count"], 1)
            self.assertEqual(summary["rejected_count"], 1)
            self.assertIn("near_duplicate", summary["rejection_reason_counts"])
            self.assertTrue((Path(tmpdir) / "accepted_records.jsonl").is_file())
            self.assertTrue((Path(tmpdir) / "rejected_records.jsonl").is_file())
            self.assertTrue((Path(tmpdir) / "manual_review_sample.jsonl").is_file())

    def test_artificial_marker_insertion_is_flagged_and_penalized(self) -> None:
        rows = [
            {
                "id": "art_1",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": (
                    "User: bhai bhai bhai yaar bro dude aaj toh bas "
                    "yaar bhai bro coding karni hai.\n"
                    "Assistant: haan yaar bhai bro bas toh shuru kar."
                ),
            }
        ]
        summary, _ = score_corpus(rows, review_sample_size=1, seed=42)
        self.assertGreaterEqual(summary["objective_metrics"]["artificial_marker_rows"], 1)
        self.assertGreater(summary["penalties"]["artificial_marker_penalty"], 0.0)

    def test_roman_script_compliance_rejects_devanagari(self) -> None:
        rows = [
            {
                "id": "dev_1",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: नमस्ते भाई कैसे हो\nAssistant: मैं ठीक हूँ।",
            }
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            summary = filter_and_export_phase33(rows, Path(tmpdir), review_sample_size=1, seed=42)
            self.assertEqual(summary["devanagari_contaminated_rows"], 1)
            self.assertEqual(summary["rejected_count"], 1)
            self.assertIn("devanagari_script", summary["rejection_reason_counts"])

    def test_multiturn_coherence_flags_echo_and_empty_reply(self) -> None:
        rows = [
            {
                "id": "echo_1",
                "category": "multi_turn",
                "origin": "synthetic",
                "text": (
                    "User: Bhai aaj movie dekhne chalein kya?\n"
                    "Assistant: Bhai aaj movie dekhne chalein kya?"
                ),
            }
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            summary = filter_and_export_phase33(rows, Path(tmpdir), review_sample_size=1, seed=42)
            self.assertEqual(summary["objective_metrics"]["incoherent_turn_rows"], 1)
            self.assertIn("assistant_echoes_user", summary["rejection_reason_counts"])

    def test_build_v3_pilot_preserves_synthetic_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            cat_dir = root / "cats"
            cat_dir.mkdir()
            for cat in EXPECTED_CATEGORIES:
                if cat == "multi_turn":
                    line = json.dumps(
                        {
                            "u": "Kal exam hai bhai.",
                            "a": "Kaunsa subject hai?",
                            "u2": "OS ka hai.",
                            "a2": "Deadlock aur paging revise kar le pehle.",
                        }
                    )
                else:
                    line = json.dumps(
                        {
                            "u": f"Question about {cat} in Hinglish.",
                            "a": f"Simple natural Hinglish answer covering {cat} clearly.",
                        }
                    )
                (cat_dir / f"{cat}.jsonl").write_text(line + "\n", encoding="utf-8")

            out_jsonl = root / "pilot_v3.jsonl"
            out_meta = root / "pilot_v3_meta.json"
            meta = build_v3_pilot(cat_dir, out_jsonl, out_meta, expected_per_category=1, seed=42)
            self.assertEqual(meta["total_records"], len(EXPECTED_CATEGORIES))
            self.assertEqual(meta["origin"], "synthetic")
            self.assertFalse(meta["is_human_written"])
            self.assertFalse(meta["approved_for_commercial_training"])
            loaded = [json.loads(ln) for ln in out_jsonl.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(
                all(r["generation_method"] == "model_assisted_authoring_v3" for r in loaded)
            )

    def test_balance_v3_has_no_split_leakage_or_duplication(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            en_dir = root / "en"
            en_dir.mkdir()
            (en_dir / "sample.txt").write_text(
                "\n\n".join(
                    (
                        f"Paragraph {i} contains completely distinct English prose about "
                        "astronomy, history, literature, and clear reasoning for testing."
                    )
                    for i in range(40)
                ),
                encoding="utf-8",
            )
            hg_path = root / "hg.jsonl"
            hg_rows = [
                {
                    "id": f"hg_{i}",
                    "origin": "synthetic",
                    "text": (
                        f"User: Bhai point {i} ka example bata na simple Hinglish mein.\n"
                        f"Assistant: Dekh item {i} tab samajh aata hai jab tu real case try kare."
                    ),
                }
                for i in range(15)
            ]
            hg_path.write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in hg_rows) + "\n",
                encoding="utf-8",
            )
            out_dir = root / "balanced_v3"
            summary = balance_corpus([en_dir], [hg_path], out_dir, target_english_word_ratio=0.70)
            self.assertEqual(
                summary["overlap_check"], {"train_val": 0, "train_test": 0, "val_test": 0}
            )
            # Zero duplication: Hinglish pool records == balanced Hinglish+mixed records.
            self.assertEqual(
                summary["pool_hinglish_mixed_records"],
                summary["record_level_counts"].get("roman_hinglish", 0)
                + summary["record_level_counts"].get("mixed", 0),
            )
            self.assertFalse(summary["approved_for_commercial_training"])


if __name__ == "__main__":
    unittest.main()
