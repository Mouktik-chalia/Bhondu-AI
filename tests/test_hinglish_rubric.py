"""Unit tests for the structured Hinglish quality rubric, consistency checks, and audit report."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_hinglish_reviews import format_audit_report  # noqa: E402
from audit_hinglish_reviews import main as audit_main  # noqa: E402
from hinglish_review_rubric import (  # noqa: E402
    build_audit_report,
    detect_contradictory_decisions,
    detect_repeated_templates,
    objective_validation_flags,
    parse_rubric_scores,
    validate_rubric_entry,
    validate_safety_flag,
)
from review_hinglish_batch import (  # noqa: E402
    export_batch,
    load_batch_manifest,
    parse_chatgpt_decisions,
    validate_imported_decisions,
)
from review_hinglish_batch import main as review_main  # noqa: E402
from validate_phase39_reviews import validate_phase39  # noqa: E402


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + ("\n" if rows else ""),
        encoding="utf-8",
    )


class TestHinglishRubric(unittest.TestCase):
    def test_parse_rubric_scores_and_bounds(self) -> None:
        kv = parse_rubric_scores("nat=4,coh=5,rel=5,help=4,fact=5,div=3")
        self.assertEqual(kv["natural_hinglish"], 4)
        self.assertEqual(kv["language_diversity"], 3)

        pos = parse_rubric_scores("5,4,5,4,5,4")
        self.assertEqual(pos["coherence"], 4)

        with self.assertRaises(ValueError):
            parse_rubric_scores("nat=6,coh=5,rel=5,help=4,fact=5,div=3")
        with self.assertRaises(ValueError):
            parse_rubric_scores("nat=-1,coh=5,rel=5,help=4,fact=5,div=3")
        with self.assertRaises(ValueError):
            parse_rubric_scores("nat=4,coh=5,rel=5")
        with self.assertRaises(ValueError):
            parse_rubric_scores("nat=4,nat=5,coh=5,rel=5,help=4,fact=5")

    def test_safety_and_explanation_validation(self) -> None:
        self.assertEqual(validate_safety_flag("PASS"), "PASS")
        self.assertEqual(validate_safety_flag("safety=fail"), "FAIL")
        with self.assertRaises(ValueError):
            validate_safety_flag("MAYBE")

        scores = parse_rubric_scores("nat=4,coh=4,rel=4,help=4,fact=4,div=4")

        # Cannot APPROVE when safety=FAIL
        with self.assertRaisesRegex(ValueError, "safety_privacy=FAIL"):
            validate_rubric_entry(
                decision="APPROVE",
                scores=scores,
                safety_privacy="FAIL",
                reason="Looks natural but unsafe content present.",
            )

        # Generic filler reason rejected
        with self.assertRaisesRegex(ValueError, "specific"):
            validate_rubric_entry(
                decision="APPROVE",
                scores=scores,
                safety_privacy="PASS",
                reason="good",
            )

        # NEEDS_REVISION requires suggested_correction when rubric is provided
        with self.assertRaisesRegex(ValueError, "suggested_correction"):
            validate_rubric_entry(
                decision="NEEDS_REVISION",
                scores=scores,
                safety_privacy="PASS",
                reason="Reply sounds slightly robotic and translated.",
                suggested_correction="",
            )

        # Valid NEEDS_REVISION with suggested fix passes
        ok = validate_rubric_entry(
            decision="NEEDS_REVISION",
            scores=scores,
            safety_privacy="PASS",
            reason="Reply sounds slightly robotic and translated.",
            suggested_correction="Use natural phrasing like 'Tension mat le, dekh lenge.'",
        )
        self.assertEqual(ok["safety_privacy"], "PASS")
        self.assertIn("Tension mat le", ok["suggested_correction"])

        # Objective flags remain separate from subjective rubric scores
        flags = objective_validation_flags("User: नमस्ते\nAssistant: Call 9876543210")
        self.assertTrue(flags["has_devanagari"])
        self.assertTrue(flags["has_pii_pattern"])

    def test_consistency_checks_detect_templates_and_contradictions(self) -> None:
        records = [
            {
                "record_id": "r1",
                "text": "User: Chai bana le?\nAssistant: Haan bilkul bana lo yaar, maza aa jayega!",
            },
            {
                "record_id": "r2",
                "text": "User: Chai bana le?\nAssistant: Haan bilkul bana lo yaar, maza aa jayega!",
            },
            {
                "record_id": "r3",
                "text": (
                    "User: Chai banani hai?\n"
                    "Assistant: Haan bilkul bana lo yaar, bahut maza aa jayega!"
                ),
            },
            {
                "record_id": "r4",
                "text": (
                    "User: Python error aa raha hai.\n"
                    "Assistant: Traceback share kar, dekhte hain."
                ),
            },
        ]
        templates = detect_repeated_templates(records, similarity_threshold=0.85)
        self.assertEqual(len(templates["exact_duplicate_assistant_groups"]), 1)
        self.assertEqual(templates["exact_duplicate_assistant_groups"][0]["count"], 2)
        self.assertGreaterEqual(len(templates["similar_assistant_pairs"]), 1)

        decisions = [
            {"record_id": "r1", "decision": "APPROVE"},
            {"record_id": "r2", "decision": "REJECT"},
            {"record_id": "r4", "decision": "APPROVE"},
        ]
        contradictions = detect_contradictory_decisions(
            records, decisions, similarity_threshold=0.88
        )
        self.assertEqual(len(contradictions), 1)
        self.assertEqual(contradictions[0]["record_id_a"], "r1")
        self.assertEqual(contradictions[0]["record_id_b"], "r2")

    def test_rubric_export_import_commit_and_audit_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            ledger_path = root / "ledger.jsonl"
            decisions_path = root / "decisions.jsonl"
            gutenberg_path = root / "gutenberg.jsonl"
            batches_dir = root / "batches"
            import_file = root / "rubric_decisions.txt"
            audit_json = root / "audit_report.json"

            ledger = [
                {
                    "record_id": f"hg_r_{i:03d}",
                    "category": "casual_daily" if i <= 10 else "tech_programming",
                    "word_count": 24,
                    "text": (
                        f"User: Topic {i} ke baare mein baat karte hain.\n"
                        f"Assistant: Haan bilkul, topic {i} pe practical tip yeh hai."
                    ),
                }
                for i in range(1, 23)
            ]
            _write_jsonl(ledger_path, ledger)
            _write_jsonl(gutenberg_path, [])

            exported = export_batch(
                ledger,
                decided_ids=set(),
                batches_dir=batches_dir,
                batch_size=20,
            )
            md_text = exported["markdown_path"].read_text(encoding="utf-8")
            self.assertIn("Quality Evaluation Rubric", md_text)
            self.assertIn("Decision Policy", md_text)
            self.assertIn("Do NOT reject merely because a reply is short", md_text)

            manifest = load_batch_manifest(exported["latest_manifest_path"])

            # --require-rubric rejects legacy 3-column non-SKIP line
            legacy_parsed = parse_chatgpt_decisions(
                "hg_r_001 | APPROVE | Natural everyday Hinglish reply."
            )
            with self.assertRaisesRegex(ValueError, "Rubric scores are required"):
                validate_imported_decisions(
                    legacy_parsed,
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                    require_rubric=True,
                )

            import_file.write_text(
                "\n".join(
                    [
                        "hg_r_001 | APPROVE | nat=5,coh=5,rel=5,help=4,fact=5,div=4 | PASS | "
                        "Natural Roman Hinglish and relevant reply. | -",
                        "hg_r_002 | NEEDS_REVISION | nat=3,coh=4,rel=4,help=3,fact=4,div=2 | "
                        "PASS | Assistant phrasing feels slightly template-like. | "
                        "Vary wording to sound more conversational.",
                        "hg_r_003 | REJECT | nat=2,coh=1,rel=1,help=1,fact=2,div=1 | FAIL | "
                        "Serious safety issue and off-topic response. | -",
                        "hg_r_004 | SKIP | Insufficient context to evaluate reliably.",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            buf = io.StringIO()
            with patch("builtins.input", return_value="y"), redirect_stdout(buf):
                rc = review_main(
                    [
                        "--ledger",
                        str(ledger_path),
                        "--decisions-log",
                        str(decisions_path),
                        "--batches-dir",
                        str(batches_dir),
                        "--import-decisions",
                        "--input-file",
                        str(import_file),
                        "--reviewer-id",
                        "rev_human",
                        "--decision-date",
                        "2026-12-24",
                        "--require-rubric",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertIn("rubric=nat=5,coh=5,rel=5,help=4,fact=5,div=4", buf.getvalue())
            self.assertIn("Suggested fix: Vary wording", buf.getvalue())

            # Backward-compatible with Phase 39 validator
            val = validate_phase39(ledger_path, decisions_path, gutenberg_path)
            self.assertTrue(val["valid"])
            self.assertEqual(val["hinglish"]["approved"], 1)
            self.assertEqual(val["hinglish"]["needs_revision"], 1)
            self.assertEqual(val["hinglish"]["rejected"], 1)
            self.assertEqual(val["hinglish"]["pending"], 19)

            # Audit report CLI and JSON verification
            audit_buf = io.StringIO()
            with redirect_stdout(audit_buf):
                audit_rc = audit_main(
                    [
                        "--ledger",
                        str(ledger_path),
                        "--decisions-log",
                        str(decisions_path),
                        "--output",
                        str(audit_json),
                    ]
                )
            self.assertEqual(audit_rc, 0)
            self.assertTrue(audit_json.is_file())
            report = json.loads(audit_json.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["pending_human_review"], 19)
            self.assertEqual(report["summary"]["unreviewed_counted_as_approved"], 0)
            self.assertEqual(report["rubric_coverage"]["scored_records"], 3)
            self.assertEqual(report["safety_compliance_counts"]["PASS"], 2)
            self.assertEqual(report["safety_compliance_counts"]["FAIL"], 1)
            self.assertIn("casual_daily", report["category_stats"])
            self.assertIn("NEVER counted as approved", format_audit_report(report))

            # Verify legacy unscored decision rows are handled gracefully in audit report
            direct = build_audit_report(
                ledger,
                [{"record_id": "hg_r_005", "decision": "APPROVE", "decision_reason": "Legacy ok."}],
            )
            self.assertEqual(direct["rubric_coverage"]["unscored_legacy_records"], 1)
            self.assertEqual(direct["rubric_coverage"]["scored_records"], 0)


if __name__ == "__main__":
    unittest.main()
