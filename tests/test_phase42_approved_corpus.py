"""Unit tests for Phase 42 approved corpus preparation, leakage checks, and tokenizer eval."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
SRC_DIR = Path(__file__).resolve().parent.parent / "src"
for path in (SCRIPTS_DIR, SRC_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from prepare_phase42_approved_corpus import (  # noqa: E402
    audit_approved_corpus,
    evaluate_tokenizers,
    extract_approved_records,
    stratified_split,
)

from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer  # noqa: E402
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig  # noqa: E402


def _rubric(val: int = 5) -> dict[str, int]:
    return {
        "natural_hinglish": val,
        "coherence": val,
        "relevance": val,
        "helpfulness": val,
        "factual_reliability": val,
        "language_diversity": val,
    }


def _decision(
    rid: str,
    decision: str = "APPROVE",
    *,
    safety: str = "PASS",
    with_rubric: bool = True,
    batch_id: str = "hinglish_batch_003",
) -> dict[str, object]:
    notes: dict[str, object] = {"batch_id": batch_id}
    if with_rubric:
        notes["rubric_scores"] = _rubric(5)
        notes["safety_privacy"] = safety
    return {
        "record_id": rid,
        "decision": decision,
        "reviewer_id": "human_reviewer",
        "decision_date": "2026-12-24",
        "decision_reason": "Clear, natural Roman Hinglish conversation.",
        "criteria_notes": notes,
    }


class TestPhase42ApprovedCorpus(unittest.TestCase):
    def test_extract_filters_invalid_and_preserves_provenance(self) -> None:
        ledger = [
            {
                "record_id": "r1",
                "category": "casual_daily",
                "origin": "synthetic",
                "generation_method": "model_assisted_authoring_v3",
                "text": "User: Chai banau?\nAssistant: Haan bilkul bana lo yaar!",
            },
            {
                "record_id": "r2",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: Chai banau?\nAssistant: Haan bilkul bana lo yaar!",
            },
            {
                "record_id": "r3",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: Unsafe topic?\nAssistant: Risky advice.",
            },
            {
                "record_id": "r4",
                "category": "casual_daily",
                "origin": "synthetic",
                "text": "User: Legacy approve\nAssistant: Good reply yaar.",
            },
            {
                "record_id": "r5",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": "User: नमस्ते\nAssistant: Hello yaar.",
            },
            {
                "record_id": "r6",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": "User: Mail test@example.com\nAssistant: Done.",
            },
            {
                "record_id": "r7",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": "User: Needs fix\nAssistant: Fix me.",
            },
            {
                "record_id": "r8",
                "category": "tech_programming",
                "origin": "synthetic",
                "text": "User: Pending item\nAssistant: Still waiting.",
            },
        ]
        decisions = [
            _decision("r1", "APPROVE"),
            _decision("r1", "APPROVE"),  # duplicate decision ID
            _decision("r2", "APPROVE"),  # duplicate normalized text
            _decision("r3", "APPROVE", safety="FAIL"),
            _decision("r4", "APPROVE", with_rubric=False),
            _decision("r5", "APPROVE"),  # Devanagari
            _decision("r6", "APPROVE"),  # PII
            _decision("r7", "NEEDS_REVISION"),
        ]
        out = extract_approved_records(ledger, decisions)
        self.assertEqual([r["record_id"] for r in out["approved"]], ["r1"])
        rec = out["approved"][0]
        self.assertFalse(rec["human_written"])
        self.assertEqual(rec["origin"], "synthetic")
        self.assertEqual(rec["reviewer_id"], "human_reviewer")
        self.assertEqual(rec["safety_privacy"], "PASS")
        self.assertEqual(rec["batch_id"], "hinglish_batch_003")
        self.assertEqual(out["pending_unreviewed_count"], 1)
        self.assertEqual(out["excluded_counts"]["duplicate_decision_id"], 1)
        self.assertEqual(out["excluded_counts"]["duplicate_normalized_text"], 1)
        self.assertEqual(out["excluded_counts"]["safety_fail"], 1)
        self.assertEqual(out["excluded_counts"]["legacy_unscored_missing_rubric"], 1)
        self.assertEqual(out["excluded_counts"]["devanagari_contamination"], 1)
        self.assertEqual(out["excluded_counts"]["pii_pattern"], 1)
        self.assertEqual(out["excluded_counts"]["decision_needs_revision"], 1)

    def test_stratified_split_has_zero_leakage(self) -> None:
        rows = [
            {
                "record_id": f"id_{i:03d}",
                "category": "casual_daily" if i < 10 else "tech_programming",
                "origin": "synthetic",
                "human_written": False,
                "word_count": 10,
                "text": f"User: Unique prompt number {i}\nAssistant: Unique reply number {i} yaar.",
                "user_message": f"Unique prompt number {i}",
                "assistant_response": f"Unique reply number {i} yaar.",
                "rubric_scores": _rubric(4),
            }
            for i in range(20)
        ]
        train, val, test = stratified_split(rows, seed=42)
        self.assertEqual(len(train) + len(val) + len(test), 20)
        audit = audit_approved_corpus(rows, train, val, test)
        for key, value in audit["split_leakage"].items():
            self.assertEqual(value, 0, f"Leakage detected for {key}")

    def test_tokenizer_evaluation_preserves_active_and_special_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            active_tok = BPETokenizer(config=BPETokenizerConfig(vocab_size=300, min_frequency=1))
            train_texts = [
                "User: Chai peene chale aaj?\nAssistant: Haan yaar shaam ko milte hain.",
                "User: Python venv kaise banaye?\nAssistant: python -m venv .venv run karo.",
            ] * 5
            eval_texts = [
                "User: Aaj ka plan kya hai?\nAssistant: Thoda kaam khatam karke chai peete hain."
            ]
            active_tok.train(train_texts)
            active_path = active_tok.save(root / "active" / "tokenizer.json")
            before_bytes = active_path.read_bytes()

            report = evaluate_tokenizers(
                active_path,
                root / "exp",
                train_texts,
                eval_texts,
                train_texts + eval_texts,
            )
            self.assertEqual(active_path.read_bytes(), before_bytes)
            self.assertTrue(report["special_token_ids_preserved"])
            self.assertFalse(report["active_tokenizer_modified"])
            ev_act = report["eval_set_comparison"]["active_501"]
            ev_exp = report["eval_set_comparison"]["experimental_8k_target"]
            self.assertEqual(ev_act["roundtrip_failures"], 0)
            self.assertEqual(ev_exp["roundtrip_failures"], 0)
            self.assertEqual(ev_act["unk_tokens"], 0)
            self.assertEqual(ev_exp["unk_tokens"], 0)


if __name__ == "__main__":
    unittest.main()
