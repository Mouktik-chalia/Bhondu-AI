"""Safe, manifest-checked training CLI for Bhondu AI.

Defaults to ``dry-run`` mode: validates configuration, approved dataset
manifest provenance, dataset splits, tokenizer compatibility, and checkpoint
paths without starting training. Actual training requires explicit ``--execute``.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from bhondu_ai.config import ProjectConfig
from bhondu_ai.data.manifest import verify_manifest_for_category
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.training import (
    TokenSequenceDataset,
    Trainer,
    build_dataloaders,
    load_token_ids_from_jsonl,
    resolve_device,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate prerequisites and optionally train Bhondu AI. "
            "Runs in dry-run mode by default; pass --execute to start training."
        )
    )
    parser.add_argument(
        "--config",
        required=True,
        type=Path,
        help="Path to the training YAML configuration file (e.g., configs/train_colab.yaml).",
    )
    parser.add_argument(
        "--base-config",
        default=Path("configs/base.yaml"),
        type=Path,
        help="Optional base YAML configuration to layer beneath --config.",
    )
    parser.add_argument(
        "--manifest",
        default=Path("data/manifest.json"),
        type=Path,
        help="Path to the approved dataset manifest JSON (default: data/manifest.json).",
    )
    parser.add_argument(
        "--train-data",
        default=None,
        type=Path,
        help="Path to train.jsonl (defaults to <paths.processed_data_dir>/train.jsonl).",
    )
    parser.add_argument(
        "--val-data",
        default=None,
        type=Path,
        help="Path to val.jsonl (defaults to <paths.processed_data_dir>/val.jsonl).",
    )
    parser.add_argument(
        "--test-data",
        default=None,
        type=Path,
        help="Path to test.jsonl (defaults to <paths.processed_data_dir>/test.jsonl).",
    )
    parser.add_argument(
        "--tokenizer",
        default=None,
        type=Path,
        help="Path to tokenizer dir or JSON (defaults to paths.tokenizer_dir).",
    )
    parser.add_argument(
        "--checkpoint-dir",
        default=None,
        type=Path,
        help="Checkpoint directory (defaults to paths.checkpoint_dir).",
    )
    parser.add_argument(
        "--resume",
        default=None,
        type=Path,
        help="Optional checkpoint .pt path to resume training from.",
    )
    parser.add_argument(
        "--max-steps",
        default=None,
        type=int,
        help="Optional override for training.max_steps.",
    )
    parser.add_argument(
        "--device",
        default=None,
        type=str,
        help="Optional override for device (auto, cpu, cuda, mps).",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Explicitly start training after all checks pass (default is dry-run).",
    )
    parser.add_argument(
        "--allow-existing-checkpoints",
        action="store_true",
        help="Allow running without --resume when checkpoint_dir already contains .pt files.",
    )
    return parser


def _require_jsonl_file(path: Path, label: str) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"{label} file not found: {path}")
    if path.suffix.lower() != ".jsonl":
        raise ValueError(f"{label} must be a .jsonl file, got {path}")
    return path


def validate_training_prerequisites(
    config_path: Path,
    base_config_path: Path | None = Path("configs/base.yaml"),
    manifest_path: Path = Path("data/manifest.json"),
    train_data: Path | None = None,
    val_data: Path | None = None,
    test_data: Path | None = None,
    tokenizer_path: Path | None = None,
    checkpoint_dir: Path | None = None,
    resume_path: Path | None = None,
    max_steps: int | None = None,
    device: str | None = None,
    allow_existing_checkpoints: bool = False,
) -> dict[str, Any]:
    """Validate config, manifest approvals, datasets, tokenizer, and checkpoint safety."""
    base_cfg = (
        base_config_path
        if (base_config_path is not None and base_config_path.is_file())
        else None
    )
    project_config = ProjectConfig.from_yaml(
        config_path,
        base_config_path=base_cfg,
        validate=True,
    )
    if max_steps is not None:
        if max_steps < 1:
            raise ValueError(f"max_steps must be >= 1, got {max_steps}.")
        project_config.training.max_steps = max_steps
    if device is not None:
        project_config.device = device
        project_config.validate()

    # Enforce approved provenance across train, validation, and test categories.
    approved_train = verify_manifest_for_category(manifest_path, category="pretraining_text")
    approved_val = verify_manifest_for_category(manifest_path, category="validation_data")
    approved_test = verify_manifest_for_category(manifest_path, category="test_data")

    processed_dir = Path(project_config.paths.processed_data_dir)
    train_path = _require_jsonl_file(train_data or processed_dir / "train.jsonl", "train_data")
    val_path = _require_jsonl_file(val_data or processed_dir / "val.jsonl", "val_data")
    test_path = _require_jsonl_file(test_data or processed_dir / "test.jsonl", "test_data")

    tok_path = tokenizer_path or Path(project_config.paths.tokenizer_dir)
    tokenizer = BPETokenizer.load(tok_path)
    active_vocab = tokenizer.get_vocab_size()
    model_vocab = project_config.model.vocab_size
    if active_vocab != model_vocab:
        raise ValueError(
            f"Tokenizer active vocabulary ({active_vocab}) must exactly match "
            f"model.vocab_size ({model_vocab}); refusing a silent embedding mismatch."
        )

    seq_len = project_config.data.block_size
    train_tokens = load_token_ids_from_jsonl(train_path, tokenizer, add_eos=True)
    val_tokens = load_token_ids_from_jsonl(val_path, tokenizer, add_eos=True)
    test_tokens = load_token_ids_from_jsonl(test_path, tokenizer, add_eos=True)

    # Validate bounds and minimum length for all three splits without training.
    train_ds = TokenSequenceDataset(
        train_tokens,
        seq_len=seq_len,
        max_context_length=project_config.model.context_length,
        vocab_size=model_vocab,
        split_name="train split",
    )
    val_ds = TokenSequenceDataset(
        val_tokens,
        seq_len=seq_len,
        max_context_length=project_config.model.context_length,
        vocab_size=model_vocab,
        split_name="validation split",
    )
    test_ds = TokenSequenceDataset(
        test_tokens,
        seq_len=seq_len,
        max_context_length=project_config.model.context_length,
        vocab_size=model_vocab,
        split_name="test split",
    )

    ckpt_dir = checkpoint_dir or Path(project_config.paths.checkpoint_dir)
    if resume_path is not None and not resume_path.is_file():
        raise FileNotFoundError(f"Resume checkpoint not found: {resume_path}")

    existing_ckpts = sorted(ckpt_dir.glob("*.pt")) if ckpt_dir.is_dir() else []
    if existing_ckpts and resume_path is None and not allow_existing_checkpoints:
        raise FileExistsError(
            f"Checkpoint directory {ckpt_dir} already contains {len(existing_ckpts)} .pt "
            "file(s). Pass --resume <path> to continue or --allow-existing-checkpoints "
            "to explicitly allow writing alongside existing checkpoints."
        )

    resolved_device = resolve_device(project_config.device)

    return {
        "project_config": project_config,
        "tokenizer": tokenizer,
        "active_vocab_size": active_vocab,
        "model_vocab_size": model_vocab,
        "device": str(resolved_device),
        "manifest_path": str(manifest_path),
        "approved_counts": {
            "pretraining_text": len(approved_train),
            "validation_data": len(approved_val),
            "test_data": len(approved_test),
        },
        "train_path": str(train_path),
        "val_path": str(val_path),
        "test_path": str(test_path),
        "train_tokens": train_tokens,
        "val_tokens": val_tokens,
        "test_tokens": test_tokens,
        "window_counts": {
            "train": len(train_ds),
            "val": len(val_ds),
            "test": len(test_ds),
        },
        "checkpoint_dir": str(ckpt_dir),
        "resume_path": str(resume_path) if resume_path is not None else None,
        "existing_checkpoints": [str(p) for p in existing_ckpts],
    }


def print_summary(summary: dict[str, Any], execute: bool) -> None:
    cfg: ProjectConfig = summary["project_config"]
    mode_label = "EXECUTE" if execute else "DRY-RUN (no training started)"
    print(f"=== Bhondu AI Training CLI — {mode_label} ===")
    print(f"Device:             {summary['device']}")
    print(f"Precision:          {cfg.training.precision}")
    print(f"Model:              layers={cfg.model.n_layers}, heads={cfg.model.n_heads}, "
          f"d_model={cfg.model.d_model}, ctx={cfg.model.context_length}")
    print(f"Vocab (active/max): {summary['active_vocab_size']} / {summary['model_vocab_size']}")
    print(f"Batch / GradAccum:  {cfg.training.batch_size} / {cfg.training.grad_accum_steps}")
    print(f"Max steps / LR:     {cfg.training.max_steps} / {cfg.training.learning_rate}")
    print(f"Manifest:           {summary['manifest_path']} {summary['approved_counts']}")
    print(
        f"Windows (T/V/Test): {summary['window_counts']['train']} / "
        f"{summary['window_counts']['val']} / {summary['window_counts']['test']}"
    )
    print(f"Checkpoint dir:     {summary['checkpoint_dir']}")
    if summary["resume_path"]:
        print(f"Resume from:        {summary['resume_path']}")


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    summary = validate_training_prerequisites(
        config_path=args.config,
        base_config_path=args.base_config,
        manifest_path=args.manifest,
        train_data=args.train_data,
        val_data=args.val_data,
        test_data=args.test_data,
        tokenizer_path=args.tokenizer,
        checkpoint_dir=args.checkpoint_dir,
        resume_path=args.resume,
        max_steps=args.max_steps,
        device=args.device,
        allow_existing_checkpoints=args.allow_existing_checkpoints,
    )
    print_summary(summary, execute=args.execute)

    if not args.execute:
        print("\nDry-run passed. Re-run with --execute to start training.")
        return 0

    cfg: ProjectConfig = summary["project_config"]
    train_loader, val_loader = build_dataloaders(
        train_tokens=summary["train_tokens"],
        val_tokens=summary["val_tokens"],
        seq_len=cfg.data.block_size,
        batch_size=cfg.training.batch_size,
        max_context_length=cfg.model.context_length,
        vocab_size=cfg.model.vocab_size,
        num_workers=cfg.data.num_workers,
        seed=cfg.seed,
    )

    model = BhonduTransformerLM(cfg.model)
    trainer = Trainer(
        model=model,
        config=cfg,
        device=cfg.device,
        checkpoint_dir=summary["checkpoint_dir"],
        pad_token_id=summary["tokenizer"].pad_token_id,
    )
    result = trainer.train(
        train_loader=train_loader,
        val_loader=val_loader,
        max_steps=cfg.training.max_steps,
        resume_from=args.resume,
        verbose=True,
    )

    final_ckpt = Path(summary["checkpoint_dir"]) / f"checkpoint_final_step_{result.final_step}.pt"
    if not final_ckpt.exists():
        trainer.save(final_ckpt, extra_metadata={"final": True})
        result.checkpoints_saved.append(str(final_ckpt))

    print(
        f"\nTraining finished: step={result.final_step} | "
        f"train_loss={result.last_train_loss} | val_loss={result.last_val_loss} | "
        f"tok/s={result.tokens_per_sec:,.1f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
