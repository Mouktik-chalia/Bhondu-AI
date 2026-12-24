"""Unit tests for Phase 18 scripts/train.py CLI and safety checks."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from train import main as train_cli_main  # noqa: E402
from train import validate_training_prerequisites  # noqa: E402

from bhondu_ai.config import ProjectConfig  # noqa: E402
from bhondu_ai.model import BhonduTransformerLM  # noqa: E402
from bhondu_ai.tokenizer import BPETokenizer  # noqa: E402
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig  # noqa: E402


def _approved_entry(name: str) -> dict[str, str]:
    return {
        "name": name,
        "source_url": "https://example.org/synthetic",
        "publisher": "Synthetic Test",
        "license_name": "CC0-1.0",
        "commercial_use": "allowed",
        "ai_ml_training": "allowed",
        "attribution_requirements": "None",
        "share_alike_requirements": "None",
        "restrictions": "None",
        "verification_date": "2026-12-24",
        "provenance_notes": "Synthetic fixture for unit tests only.",
        "approval_status": "approved",
    }


def _create_fixture(root: Path, approved: bool = True) -> dict[str, Path]:
    tok_dir = root / "tokenizer"
    tok = BPETokenizer(BPETokenizerConfig(vocab_size=300, min_frequency=1))
    tok.train(["hello world bhondu ai synthetic training fixture sentence"])
    tok.save(tok_dir)

    data_dir = root / "processed"
    data_dir.mkdir(parents=True, exist_ok=True)
    line = json.dumps({"text": "hello world bhondu ai synthetic training fixture sentence"})
    for split in ("train.jsonl", "val.jsonl", "test.jsonl"):
        (data_dir / split).write_text((line + "\n") * 4, encoding="utf-8")

    entry_status = "approved" if approved else "pending_review"
    train_entry = _approved_entry("Train Fixture")
    train_entry["approval_status"] = entry_status
    manifest_path = root / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "manifest_version": 1,
                "project_name": "bhondu-ai",
                "pretraining_text": [train_entry],
                "sft_conversations": [],
                "validation_data": [_approved_entry("Val Fixture")],
                "test_data": [_approved_entry("Test Fixture")],
            }
        ),
        encoding="utf-8",
    )

    ckpt_dir = root / "checkpoints"
    cfg_path = root / "train_test.yaml"
    cfg = ProjectConfig(device="cpu")
    fixture_vocab = tok.get_vocab_size()
    cfg.tokenizer.vocab_size = fixture_vocab
    cfg.model.vocab_size = fixture_vocab
    cfg.model.context_length = 16
    cfg.model.n_layers = 1
    cfg.model.n_heads = 2
    cfg.model.d_model = 16
    cfg.data.block_size = 16
    cfg.training.batch_size = 2
    cfg.training.grad_accum_steps = 1
    cfg.training.max_steps = 1
    cfg.training.warmup_steps = 1
    cfg.paths.processed_data_dir = str(data_dir)
    cfg.paths.tokenizer_dir = str(tok_dir)
    cfg.paths.checkpoint_dir = str(ckpt_dir)
    cfg_path.write_text(yaml.safe_dump(cfg.to_dict()), encoding="utf-8")

    return {
        "config": cfg_path,
        "manifest": manifest_path,
        "train": data_dir / "train.jsonl",
        "val": data_dir / "val.jsonl",
        "test": data_dir / "test.jsonl",
        "tokenizer": tok_dir,
        "checkpoints": ckpt_dir,
    }


class TestTrainCLI(unittest.TestCase):
    def test_missing_manifest_and_unapproved_dataset_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            fx = _create_fixture(root, approved=True)

            with self.assertRaises(FileNotFoundError):
                validate_training_prerequisites(
                    config_path=fx["config"],
                    base_config_path=None,
                    manifest_path=root / "does_not_exist.json",
                )

            fx_unapproved = _create_fixture(root / "unapproved", approved=False)
            with self.assertRaises(ValueError):
                validate_training_prerequisites(
                    config_path=fx_unapproved["config"],
                    base_config_path=None,
                    manifest_path=fx_unapproved["manifest"],
                )

    def test_invalid_dataset_path_and_existing_checkpoint_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            fx = _create_fixture(root, approved=True)

            with self.assertRaises(FileNotFoundError):
                validate_training_prerequisites(
                    config_path=fx["config"],
                    base_config_path=None,
                    manifest_path=fx["manifest"],
                    train_data=root / "missing.jsonl",
                )

            # Existing .pt file in checkpoint_dir blocks accidental overwrite.
            fx["checkpoints"].mkdir(parents=True, exist_ok=True)
            dummy_ckpt = fx["checkpoints"] / "existing.pt"
            dummy_ckpt.write_bytes(b"placeholder")
            with self.assertRaises(FileExistsError):
                validate_training_prerequisites(
                    config_path=fx["config"],
                    base_config_path=None,
                    manifest_path=fx["manifest"],
                )

    def test_dry_run_default_does_not_create_checkpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            fx = _create_fixture(root, approved=True)

            rc = train_cli_main(
                [
                    "--config",
                    str(fx["config"]),
                    "--base-config",
                    str(root / "no_base.yaml"),
                    "--manifest",
                    str(fx["manifest"]),
                ]
            )
            self.assertEqual(rc, 0)
            # Without --execute, no checkpoint directory or files are created.
            self.assertFalse(fx["checkpoints"].exists())

    def test_resume_path_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            fx = _create_fixture(root, approved=True)

            with self.assertRaises(FileNotFoundError):
                validate_training_prerequisites(
                    config_path=fx["config"],
                    base_config_path=None,
                    manifest_path=fx["manifest"],
                    resume_path=root / "missing_ckpt.pt",
                )

            # Sanity: model instantiation matches validated config without executing training.
            summary = validate_training_prerequisites(
                config_path=fx["config"],
                base_config_path=None,
                manifest_path=fx["manifest"],
            )
            model = BhonduTransformerLM(summary["project_config"].model)
            self.assertEqual(model.config.vocab_size, summary["active_vocab_size"])


if __name__ == "__main__":
    unittest.main()
