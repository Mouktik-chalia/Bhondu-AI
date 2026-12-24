"""Unit tests for Phase 40 batch-oriented Hinglish human review interface."""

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

from review_hinglish_batch import (  # noqa: E402
    DEFAULT_BATCH_SIZE,
    DEFAULT_REASONS,
    commit_batch,
    export_batch,
    filter_records,
    format_staged_summary,
    load_batch_manifest,
    load_cumulative_stats,
    load_decided_ids,
    main,
    parse_chatgpt_decisions,
    parse_keyboard_decision,
    split_conversation,
    validate_batch_size,
    validate_imported_decisions,
)
from validate_phase39_reviews import validate_phase39  # noqa: E402


def _make_ledger(count: int) -> list[dict[str, object]]:
    return [
        {
            "record_id": f"hg_test_{i:03d}",
            "category": "casual_daily" if i % 2 == 0 else "tech_programming",
            "word_count": 20 + (i % 5),
            "text": f"User: Hello bhai message {i}\nAssistant: Haan batao reply {i}",
        }
        for i in range(1, count + 1)
    ]


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + ("\n" if rows else ""),
        encoding="utf-8",
    )


class TestPhase40BatchReview(unittest.TestCase):
    def test_keyboard_shortcuts_map_correctly(self) -> None:
        self.assertEqual(parse_keyboard_decision("a"), "APPROVE")
        self.assertEqual(parse_keyboard_decision("R"), "REJECT")
        self.assertEqual(parse_keyboard_decision("n"), "NEEDS_REVISION")
        self.assertEqual(parse_keyboard_decision("s"), "SKIP")
        self.assertEqual(parse_keyboard_decision("q"), "QUIT")
        with self.assertRaises(ValueError):
            parse_keyboard_decision("x")

    def test_commit_batch_saves_skips_and_prevents_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            log = Path(tmpdir) / "decisions.jsonl"
            staged = [
                {"record_id": "r1", "action": "APPROVE", "reason": "", "word_count": 20},
                {"record_id": "r2", "action": "REJECT", "reason": "Repetitive.", "word_count": 15},
                {"record_id": "r3", "action": "SKIP", "reason": "", "word_count": 18},
                {"record_id": "r4", "action": "NEEDS_REVISION", "reason": "", "word_count": 22},
            ]
            res = commit_batch(
                decisions_log=log,
                staged=staged,
                reviewer_id="rev_human",
                decision_date="2026-12-24",
            )
            self.assertEqual(res["saved"], 3)
            self.assertEqual(res["skipped"], 1)
            self.assertEqual(res["duplicates_prevented"], 0)

            # Re-committing same batch blocks duplicates cleanly.
            res2 = commit_batch(
                decisions_log=log,
                staged=staged,
                reviewer_id="rev_human",
                decision_date="2026-12-24",
            )
            self.assertEqual(res2["saved"], 0)
            self.assertEqual(res2["duplicates_prevented"], 3)

            stats = load_cumulative_stats(log, total_ledger=5)
            self.assertEqual(stats["approved"], 1)
            self.assertEqual(stats["rejected"], 1)
            self.assertEqual(stats["needs_revision"], 1)
            self.assertEqual(stats["pending"], 2)

            # Resume returns skipped + unseen records only.
            ledger = [{"record_id": f"r{i}", "category": "c", "text": "t"} for i in range(1, 6)]
            remaining = filter_records(
                ledger, decided_ids=load_decided_ids(log), status="pending"
            )
            self.assertEqual([r["record_id"] for r in remaining], ["r3", "r5"])

    def test_default_reasons_present_for_all_non_skip_decisions(self) -> None:
        for key in ("APPROVE", "REJECT", "NEEDS_REVISION"):
            self.assertTrue(DEFAULT_REASONS[key].strip())

    def test_batch_size_validation(self) -> None:
        self.assertEqual(DEFAULT_BATCH_SIZE, 30)
        self.assertEqual(validate_batch_size(1), 1)
        self.assertEqual(validate_batch_size(30), 30)
        self.assertEqual(validate_batch_size(100), 100)
        self.assertEqual(validate_batch_size(500), 500)
        with self.assertRaises(ValueError):
            validate_batch_size(0)
        with self.assertRaises(ValueError):
            validate_batch_size(-5)

    def test_split_conversation_and_export_batch(self) -> None:
        user, assistant = split_conversation("User: Hi yaar\nAssistant: Hey, kya scene hai?")
        self.assertEqual(user, "Hi yaar")
        self.assertEqual(assistant, "Hey, kya scene hai?")

        with tempfile.TemporaryDirectory() as tmpdir:
            batches_dir = Path(tmpdir) / "batches"
            ledger = _make_ledger(45)
            # Add Devanagari and PII flags on two records inside exported range.
            ledger[2]["text"] = "User: नमस्ते bhai\nAssistant: Hello yaar!"
            ledger[3]["text"] = "User: Email me at test@example.com\nAssistant: Got it."
            decided = {"hg_test_001", "hg_test_002"}

            exported = export_batch(
                ledger,
                decided_ids=decided,
                batches_dir=batches_dir,
                batch_size=30,
                stats={
                    "total_ledger": 45,
                    "decided": 2,
                    "approved": 2,
                    "rejected": 0,
                    "needs_revision": 0,
                    "pending": 43,
                },
            )
            self.assertEqual(exported["batch_id"], "hinglish_batch_001")
            self.assertEqual(len(exported["records"]), 30)
            exported_ids = [r["record_id"] for r in exported["records"]]
            self.assertNotIn("hg_test_001", exported_ids)
            self.assertNotIn("hg_test_002", exported_ids)
            self.assertEqual(exported_ids[0], "hg_test_003")

            md_path = exported["markdown_path"]
            manifest_path = exported["manifest_path"]
            latest_path = exported["latest_manifest_path"]
            self.assertTrue(md_path.is_file())
            self.assertTrue(manifest_path.is_file())
            self.assertTrue(latest_path.is_file())

            md_text = md_path.read_text(encoding="utf-8")
            self.assertIn("hg_test_003", md_text)
            self.assertIn("devanagari=YES", md_text)
            self.assertIn("pii=YES", md_text)
            self.assertIn("User: नमस्ते bhai", md_text)
            self.assertIn("Assistant: Hello yaar!", md_text)
            self.assertIn("RECORD_ID | DECISION | nat=X,coh=X,rel=X,help=X,fact=X,div=X", md_text)

            manifest = load_batch_manifest(latest_path)
            self.assertEqual(manifest["batch_id"], "hinglish_batch_001")
            self.assertEqual(len(manifest["records"]), 30)

    def test_import_validation_rejects_unknown_duplicate_invalid_and_missing_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            batches_dir = Path(tmpdir) / "batches"
            ledger = _make_ledger(35)
            exported = export_batch(
                ledger,
                decided_ids=set(),
                batches_dir=batches_dir,
                batch_size=20,
            )
            manifest = load_batch_manifest(exported["latest_manifest_path"])

            # Unknown ID (both fabricated and valid ledger ID outside current batch)
            with self.assertRaisesRegex(ValueError, "unknown record_id"):
                validate_imported_decisions(
                    parse_chatgpt_decisions("does_not_exist | APPROVE | Good."),
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )
            with self.assertRaisesRegex(ValueError, "not in batch"):
                validate_imported_decisions(
                    parse_chatgpt_decisions("hg_test_025 | APPROVE | Good."),
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )

            # Duplicate ID inside submitted batch
            dup_text = (
                "hg_test_001 | APPROVE | Looks natural.\n"
                "hg_test_001 | REJECT | Changed mind.\n"
            )
            with self.assertRaisesRegex(ValueError, "duplicate record_id"):
                validate_imported_decisions(
                    parse_chatgpt_decisions(dup_text),
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )

            # Already decided ID in append-only log
            with self.assertRaisesRegex(ValueError, "already has a logged decision"):
                validate_imported_decisions(
                    parse_chatgpt_decisions("hg_test_001 | APPROVE | Natural."),
                    manifest=manifest,
                    decided_ids={"hg_test_001"},
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )

            # Invalid decision
            with self.assertRaisesRegex(ValueError, "invalid decision"):
                validate_imported_decisions(
                    parse_chatgpt_decisions("hg_test_001 | MAYBE | Unsure."),
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )

            # Missing required reason for APPROVE / REJECT / NEEDS_REVISION
            for dec in ("APPROVE", "REJECT", "NEEDS_REVISION"):
                with self.assertRaisesRegex(ValueError, "missing required decision_reason"):
                    validate_imported_decisions(
                        parse_chatgpt_decisions(f"hg_test_001 | {dec} |"),
                        manifest=manifest,
                        decided_ids=set(),
                        reviewer_id="rev_human",
                        decision_date="2026-12-24",
                    )

            # Empty submission rejected
            with self.assertRaisesRegex(ValueError, "No decisions submitted"):
                validate_imported_decisions(
                    parse_chatgpt_decisions("# only a comment\n\n"),
                    manifest=manifest,
                    decided_ids=set(),
                    reviewer_id="rev_human",
                    decision_date="2026-12-24",
                )

            # SKIP allowed without reason; APPROVE with reason succeeds
            staged = validate_imported_decisions(
                parse_chatgpt_decisions(
                    "# comment\nhg_test_001 | APPROVE | Natural Hinglish.\nhg_test_002 | SKIP\n"
                ),
                manifest=manifest,
                decided_ids=set(),
                reviewer_id="rev_human",
                decision_date="2026-12-24",
            )
            self.assertEqual(len(staged), 2)
            self.assertEqual(staged[0]["criteria_notes"]["batch_id"], "hinglish_batch_001")
            summary = format_staged_summary(
                staged,
                batch_id="hinglish_batch_001",
                reviewer_id="rev_human",
                decision_date="2026-12-24",
                batch_record_count=20,
            )
            self.assertIn("unsubmitted_pending=18", summary)
            self.assertIn("never auto-approved", summary)

    def test_cli_export_import_confirmation_and_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            ledger_path = root / "ledger.jsonl"
            decisions_path = root / "decisions.jsonl"
            gutenberg_path = root / "gutenberg.jsonl"
            batches_dir = root / "batches"
            import_file = root / "chatgpt_decisions.txt"

            _write_jsonl(ledger_path, _make_ledger(25))
            _write_jsonl(gutenberg_path, [])

            # Default mode exports a batch (no flags needed beyond paths/batch-size).
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main(
                    [
                        "--ledger",
                        str(ledger_path),
                        "--decisions-log",
                        str(decisions_path),
                        "--batches-dir",
                        str(batches_dir),
                        "--batch-size",
                        "20",
                    ]
                )
            self.assertEqual(rc, 0)
            self.assertIn("hinglish_batch_001", buf.getvalue())
            self.assertFalse(decisions_path.exists())

            import_file.write_text(
                "\n".join(
                    [
                        "hg_test_001 | APPROVE | Natural and clear.",
                        "hg_test_002 | REJECT | Stiff phrasing.",
                        "hg_test_003 | NEEDS_REVISION | Slight typo in reply.",
                        "hg_test_004 | SKIP | Needs second opinion.",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            # Cancel confirmation writes nothing.
            buf_cancel = io.StringIO()
            with patch("builtins.input", return_value="n"), redirect_stdout(buf_cancel):
                rc_cancel = main(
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
                    ]
                )
            self.assertEqual(rc_cancel, 0)
            self.assertIn("Batch cancelled", buf_cancel.getvalue())
            self.assertFalse(decisions_path.exists())

            # Confirm 'y' commits only non-SKIP records and preserves provenance.
            buf_commit = io.StringIO()
            with patch("builtins.input", return_value="y"), redirect_stdout(buf_commit):
                rc_commit = main(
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
                    ]
                )
            self.assertEqual(rc_commit, 0)
            self.assertIn("saved=3", buf_commit.getvalue())
            self.assertIn("skipped=1", buf_commit.getvalue())

            # Phase 39 validator stays fully compatible with committed records.
            report = validate_phase39(ledger_path, decisions_path, gutenberg_path)
            self.assertTrue(report["valid"])
            self.assertEqual(report["hinglish"]["approved"], 1)
            self.assertEqual(report["hinglish"]["rejected"], 1)
            self.assertEqual(report["hinglish"]["needs_revision"], 1)
            self.assertEqual(report["hinglish"]["pending"], 22)

            # Next exported batch resumes cleanly with skipped + unseen records only.
            buf_next = io.StringIO()
            with redirect_stdout(buf_next):
                rc_next = main(
                    [
                        "--ledger",
                        str(ledger_path),
                        "--decisions-log",
                        str(decisions_path),
                        "--batches-dir",
                        str(batches_dir),
                        "--batch-size",
                        "20",
                    ]
                )
            self.assertEqual(rc_next, 0)
            self.assertIn("hinglish_batch_002", buf_next.getvalue())
            next_manifest = load_batch_manifest(batches_dir / "latest_batch.json")
            next_ids = [r["record_id"] for r in next_manifest["records"]]
            self.assertNotIn("hg_test_001", next_ids)
            self.assertNotIn("hg_test_002", next_ids)
            self.assertNotIn("hg_test_003", next_ids)
            self.assertEqual(next_ids[0], "hg_test_004")

            # Legacy preview mode remains available.
            buf_prev = io.StringIO()
            with redirect_stdout(buf_prev):
                rc_prev = main(
                    [
                        "--ledger",
                        str(ledger_path),
                        "--decisions-log",
                        str(decisions_path),
                        "--preview",
                        "--page-size",
                        "5",
                    ]
                )
            self.assertEqual(rc_prev, 0)
            self.assertIn("hg_test_004", buf_prev.getvalue())


if __name__ == "__main__":
    unittest.main()
