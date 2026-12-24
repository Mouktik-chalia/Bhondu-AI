"""Unit and regression tests for Phase 34 audit, v4 pipeline, leakage, and tokenizer checks."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_tokenizer_phase34 import audit_tokenizer  # noqa: E402
from balance_bilingual_corpus import balance_corpus  # noqa: E402
from generate_hinglish_v4 import assemble_from_batches, detect_providers  # noqa: E402
from score_hinglish_quality import check_cross_split_leakage, score_corpus  # noqa: E402


class TestPhase34Hinglish(unittest.TestCase):
    def test_detect_providers_returns_honest_structure_without_secrets(self) -> None:
        status = detect_providers()
        self.assertIn("any_llm_provider_ready", status)
        self.assertIn("semantic_embedding_available", status)
        self.assertIn("providers", status)
        serialized = json.dumps(status)
        self.assertNotIn("sk-", serialized)

    def test_assemble_from_batches_dedups_and_preserves_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            batches = root / "batches"
            batches.mkdir()
            (batches / "casual_daily.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"u": "Bhai chai peene chale?", "a": "Haan 5 min mein nikal."}),
                        json.dumps({"u": "Bhai chai peene chale?", "a": "Haan 5 min mein nikal."}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            out_j = root / "v4.jsonl"
            out_m = root / "v4_meta.json"
            meta = assemble_from_batches(batches, out_j, out_m, seed=42)
            self.assertEqual(meta["total_records"], 1)
            self.assertEqual(meta["skipped_exact_duplicates"], 1)
            self.assertEqual(meta["origin"], "synthetic")
            self.assertFalse(meta["is_human_written"])
            self.assertFalse(meta["approved_for_commercial_training"])

    def test_assemble_from_batches_rejects_devanagari_and_pii(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            batches = root / "batches"
            batches.mkdir()
            (batches / "casual_daily.jsonl").write_text(
                json.dumps({"u": "नमस्ते", "a": "email a@b.com"}) + "\n", encoding="utf-8"
            )
            with self.assertRaises(ValueError):
                assemble_from_batches(batches, root / "v4.jsonl", root / "v4_meta.json")

    def test_cross_split_leakage_detects_exact_and_near_duplicates(self) -> None:
        train = [
            {
                "text": (
                    "User: Python mein virtual environment kaise banate hain bhai?\n"
                    "Assistant: python -m venv .venv command run kar aur uske baad activate kar le."
                )
            }
        ]
        val = [
            {
                "text": (
                    "User: Python mein virtual environment kaise banate hain bhai?\n"
                    "Assistant: python -m venv .venv command run kar aur uske baad activate kar le."
                )
            }
        ]
        test = [
            {
                "text": (
                    "User: Actually Python mein virtual environment kaise banate hain bhai?\n"
                    "Assistant: python -m venv .venv command run kar aur uske baad activate kar le!"
                )
            }
        ]
        res = check_cross_split_leakage(train, val, test, near_dup_threshold=0.55)
        self.assertEqual(res["exact_overlap"]["train_val"], 1)
        self.assertGreaterEqual(res["near_duplicate_leakage"]["train_test"], 1)
        self.assertFalse(res["semantic_embedding_checked"])

    def test_score_corpus_v4_fields_present_and_honest(self) -> None:
        rows = [
            {
                "id": "r1",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": (
                    "User: Aaj dinner mein kya banayein?\n"
                    "Assistant: Dal chawal simple aur best."
                ),
            },
            {
                "id": "r2",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": (
                    "User: Git reset soft kya karta hai?\n"
                    "Assistant: Commit undo, changes staged."
                ),
            },
        ]
        summary, _ = score_corpus(rows, review_sample_size=2, seed=42)
        self.assertIn("scores_v4", summary)
        self.assertIn("category_diversity", summary)
        self.assertIn("response_length_diversity", summary)
        self.assertFalse(summary["semantic_embedding_available"])
        self.assertFalse(summary["semantic_dedup_performed"])

    def test_tokenizer_audit_roundtrip_on_synthetic_split(self) -> None:
        tok_path = Path("data/tokenizer/tokenizer.json")
        if not tok_path.is_file():
            self.skipTest("tokenizer.json not present")
        with tempfile.TemporaryDirectory() as tmpdir:
            sp = Path(tmpdir) / "train.jsonl"
            sp.write_text(
                "\n".join(
                    [
                        json.dumps({"text": "Hello world!", "language_class": "english"}),
                        json.dumps(
                            {"text": "Bhai kya haal hai?", "language_class": "roman_hinglish"}
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            rep = audit_tokenizer(tok_path, [sp])
            self.assertEqual(rep["roundtrip_ok_pct"], 100.0)
            self.assertFalse(rep["tokenizer_modified"])
            self.assertEqual(rep["unk_token_count"], 0)

    def test_balance_reproducible_and_zero_duplication(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            en_dir = root / "en"
            en_dir.mkdir()
            (en_dir / "doc.txt").write_text(
                "\n\n".join(
                    f"English paragraph {i} covering science and daily reasoning cleanly."
                    for i in range(30)
                ),
                encoding="utf-8",
            )
            hg = root / "hg.jsonl"
            hg.write_text(
                "\n".join(
                    json.dumps(
                        {
                            "id": f"h{i}",
                            "origin": "synthetic",
                            "text": (
                                f"User: Topic {i} samjha na bhai.\n"
                                f"Assistant: Simple example dekh {i}."
                            ),
                        }
                    )
                    for i in range(10)
                )
                + "\n",
                encoding="utf-8",
            )
            s1 = balance_corpus([en_dir], [hg], root / "o1", target_english_word_ratio=0.7, seed=42)
            s2 = balance_corpus([en_dir], [hg], root / "o2", target_english_word_ratio=0.7, seed=42)
            self.assertEqual(s1["splits"], s2["splits"])
            self.assertEqual(s1["overlap_check"], {"train_val": 0, "train_test": 0, "val_test": 0})
            self.assertFalse(s1["approved_for_commercial_training"])


if __name__ == "__main__":
    unittest.main()
