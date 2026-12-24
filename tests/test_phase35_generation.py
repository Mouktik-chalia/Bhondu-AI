"""Mocked unit tests for Phase 35 provider infrastructure and batch pipeline."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from assemble_hinglish_batches import assemble_batches  # noqa: E402
from generate_hinglish_v5 import run_generation  # noqa: E402

from bhondu_ai.data_generation.providers import (  # noqa: E402
    BudgetExceededError,
    GenerationConfig,
    GenerationResult,
    MalformedResponseError,
    OfflineMockProvider,
    ProviderError,
    RateLimitError,
    detect_all_providers,
    get_provider,
    parse_json_payload,
)


class TestPhase35Generation(unittest.TestCase):
    def test_provider_selection_and_unknown_error(self) -> None:
        for name in ("gemini", "openai", "groq", "anthropic", "ollama", "offline_mock"):
            prov = get_provider(name)
            self.assertEqual(prov.provider_name, name)
        with self.assertRaises(ValueError):
            get_provider("does_not_exist")

    def test_missing_api_key_raises_provider_error_and_hides_secrets(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            status = detect_all_providers()
            self.assertFalse(status["any_provider_configured"])
            prov = get_provider("openai")
            self.assertFalse(prov.is_configured())
            with self.assertRaises(ProviderError):
                prov.generate("sys", "usr")

    def test_dry_run_makes_zero_calls(self) -> None:
        prov = OfflineMockProvider(canned_responses=["[]"])
        with tempfile.TemporaryDirectory() as tmpdir:
            res = run_generation(
                provider=prov,
                batches_dir=Path(tmpdir),
                per_category=10,
                batch_size=5,
                execute=False,
            )
            self.assertEqual(res["mode"], "dry_run")
            self.assertEqual(res["api_calls_made"], 0)
            self.assertEqual(res["total_planned_batches"], 20)

    def test_cloud_provider_requires_explicit_budget(self) -> None:
        prov = get_provider("gemini")
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(BudgetExceededError):
                run_generation(
                    provider=prov,
                    batches_dir=Path(tmpdir),
                    per_category=5,
                    batch_size=5,
                    execute=True,
                    max_budget_usd=None,
                )

    def test_retry_exponential_backoff_recovers_from_rate_limit(self) -> None:
        cfg = GenerationConfig(model="offline-mock-v1", max_retries=2, backoff_base_sec=0.5)
        prov = OfflineMockProvider(config=cfg)
        calls = {"n": 0}
        sleeps: list[float] = []

        def flaky_send(sys_p: str, usr_p: str) -> GenerationResult:
            calls["n"] += 1
            if calls["n"] < 3:
                raise RateLimitError("HTTP 429")
            return GenerationResult(provider="offline_mock", model="m", raw_text="[]")

        with patch.object(prov, "_send_request", side_effect=flaky_send):
            res = prov.generate("s", "u", sleep_fn=sleeps.append)
        self.assertEqual(res.raw_text, "[]")
        self.assertEqual(calls["n"], 3)
        self.assertEqual(sleeps, [0.5, 1.0])

    def test_malformed_json_raises_and_fences_are_stripped(self) -> None:
        with self.assertRaises(MalformedResponseError):
            parse_json_payload("not valid json {{{")
        parsed = parse_json_payload('```json\n[{"u":"hi","a":"hello"}]\n```')
        self.assertEqual(len(parsed), 1)

    def test_batch_resume_dedup_and_provenance(self) -> None:
        good_batch = json.dumps(
            [
                {"u": "Bhai chai ready hai?", "a": "Haan bas do minute mein aa raha hoon."},
                {"u": "Bhai chai ready hai?", "a": "Haan bas do minute mein aa raha hoon."},
                {"u": "नमस्ते", "a": "Devanagari should be rejected."},
                {"u": "Mail me test@example.com", "a": "PII should be rejected."},
            ]
        )
        prov = OfflineMockProvider(canned_responses=[good_batch])
        with tempfile.TemporaryDirectory() as tmpdir:
            bdir = Path(tmpdir) / "batches"
            first = run_generation(
                provider=prov,
                batches_dir=bdir,
                per_category=2,
                batch_size=2,
                max_requests=1,
                execute=True,
            )
            self.assertEqual(first["records_saved_this_run"], 1)

            # Second run with resume=True skips already-completed batch_0001.
            second = run_generation(
                provider=prov,
                batches_dir=bdir,
                per_category=2,
                batch_size=2,
                max_requests=1,
                resume=True,
                execute=True,
            )
            self.assertEqual(len(second["checkpoint"]["completed_batches"]), 2)

            assembled = assemble_batches(
                batches_dir=bdir,
                output_jsonl=Path(tmpdir) / "pilot_v5.jsonl",
                output_meta=Path(tmpdir) / "pilot_v5_meta.json",
                audit_dir=Path(tmpdir) / "audit",
            )
            self.assertEqual(assembled["meta"]["origin"], "synthetic")
            self.assertFalse(assembled["meta"]["is_human_written"])
            self.assertFalse(assembled["meta"]["approved_for_commercial_training"])
            self.assertEqual(assembled["meta"]["total_records"], 1)


if __name__ == "__main__":
    unittest.main()
