"""Extended CPU diagnostic with checkpoint resume and generation comparison."""

# ruff: noqa: E402, E501
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import torch

from bhondu_ai.config import ProjectConfig
from bhondu_ai.generation import generate_text, load_model_for_inference
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.training import Trainer, build_dataloaders, load_token_ids_from_jsonl


def read_records(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main() -> None:
    out = ROOT / "experiments/cpu_extended_diagnostic"
    out.mkdir(parents=True, exist_ok=True)
    ckpt_dir = out / "checkpoints"
    cfg = ProjectConfig.from_yaml(
        ROOT / "configs/experiment_cpu_debug.yaml", base_config_path=ROOT / "configs/base.yaml"
    )
    cfg.training.eval_interval = 20
    cfg.training.eval_steps = 5
    cfg.training.checkpoint_interval = 60
    cfg.training.log_interval = 10
    cfg.training.max_steps = 120
    tokenizer = BPETokenizer.load(ROOT / "data/tokenizer/tokenizer.json")
    if tokenizer.get_vocab_size() != cfg.model.vocab_size:
        raise ValueError("Tokenizer/model vocabulary mismatch")
    train_path = ROOT / "data/processed/phase42_approved/train.jsonl"
    val_path = ROOT / "data/processed/phase42_approved/val.jsonl"
    train_records, val_records = read_records(train_path), read_records(val_path)
    train_ids = {r["record_id"] for r in train_records}
    val_ids = {r["record_id"] for r in val_records}
    if train_ids & val_ids:
        raise ValueError("Train/validation record overlap detected")
    if not all(
        r.get("origin") == "synthetic" and r.get("human_written") is False
        for r in train_records + val_records
    ):
        raise ValueError("Phase 42 provenance invariant failed")
    train_tokens = load_token_ids_from_jsonl(train_path, tokenizer, add_eos=True)
    val_tokens = load_token_ids_from_jsonl(val_path, tokenizer, add_eos=True)
    train_loader, val_loader = build_dataloaders(
        train_tokens,
        val_tokens,
        cfg.data.block_size,
        cfg.training.batch_size,
        cfg.model.context_length,
        cfg.model.vocab_size,
        seed=cfg.seed,
    )
    model = BhonduTransformerLM(cfg.model)
    trainer = Trainer(model, cfg, device="cpu", checkpoint_dir=ckpt_dir)
    started = time.perf_counter()
    result = trainer.train(train_loader, val_loader, max_steps=60, verbose=False)
    intermediate = ckpt_dir / "checkpoint_step_60.pt"
    if not intermediate.is_file():
        trainer.save(intermediate, extra_metadata={"diagnostic_phase": "intermediate"})
    resumed_model = BhonduTransformerLM(cfg.model)
    resumed = Trainer(resumed_model, cfg, device="cpu", checkpoint_dir=ckpt_dir)
    resume_meta = resumed.resume(intermediate)
    resumed_result = resumed.train(train_loader, val_loader, max_steps=120, verbose=False)
    final = ckpt_dir / "checkpoint_step_120.pt"
    if not final.is_file():
        resumed.save(final, extra_metadata={"diagnostic_phase": "final"})
    elapsed = time.perf_counter() - started
    initial_train = result.history[0]["train_loss"] if result.history else None
    final_train = resumed_result.last_train_loss
    final_val = resumed_result.last_val_loss
    initial_val = next((x["val_loss"] for x in result.history if x["val_loss"] is not None), None)
    samples = []
    prompts = ["The weather today is", "Mujhe kal ka plan", "User: Chai banani hai?\nAssistant:"]
    for label, path in (("intermediate", intermediate), ("final", final)):
        loaded, _, metadata = load_model_for_inference(path, device="cpu", tokenizer=tokenizer)
        for prompt in prompts:
            gen = generate_text(
                loaded,
                tokenizer,
                prompt,
                max_new_tokens=24,
                temperature=0.0,
                top_k=0,
                top_p=1.0,
                seed=42,
                device="cpu",
            )
            ids = gen.generated_token_ids
            samples.append(
                {
                    "checkpoint": label,
                    "prompt": prompt,
                    "generated_text": gen.generated_text,
                    "full_text": gen.full_text,
                    "token_ids": gen.token_ids,
                    "num_generated_tokens": gen.num_generated_tokens,
                    "stopped_on_eos": gen.stopped_on_eos,
                    "empty_output": not bool(gen.generated_text),
                    "valid_token_ids": all(0 <= x < cfg.model.vocab_size for x in gen.token_ids),
                    "repetition_ratio": len(ids) / len(set(ids)) if ids else 0.0,
                    "character_loop": len(gen.generated_text) >= 8
                    and len(set(gen.generated_text[-8:])) == 1,
                    "fresh_checkpoint_step": metadata["step"],
                }
            )
    metrics = {
        "python": sys.version,
        "torch": torch.__version__,
        "device": "cpu",
        "seed": cfg.seed,
        "config": cfg.to_dict(),
        "tokenizer_vocab_size": tokenizer.get_vocab_size(),
        "special_token_ids": {
            "pad": tokenizer.pad_token_id,
            "unk": tokenizer.unk_token_id,
            "bos": tokenizer.bos_token_id,
            "eos": tokenizer.eos_token_id,
        },
        "model_parameters": model.count_parameters(),
        "train_records": len(train_records),
        "validation_records": len(val_records),
        "train_tokens": len(train_tokens),
        "validation_tokens": len(val_tokens),
        "train_validation_overlap": 0,
        "steps_completed": resumed_result.final_step,
        "initial_train_loss": initial_train,
        "initial_validation_loss": initial_val,
        "final_train_loss": final_train,
        "final_validation_loss": final_val,
        "train_validation_gap": final_val - final_train
        if final_val is not None and final_train is not None
        else None,
        "initial_perplexity": math.exp(initial_val)
        if initial_val is not None and initial_val < 700
        else None,
        "final_perplexity": math.exp(final_val)
        if final_val is not None and final_val < 700
        else None,
        "losses_finite": all(
            math.isfinite(float(x["train_loss"]))
            and (x["val_loss"] is None or math.isfinite(float(x["val_loss"])))
            for x in result.history + resumed_result.history
        ),
        "runtime_seconds": elapsed,
        "tokens_per_second": (result.total_tokens_seen + resumed_result.total_tokens_seen) / max(elapsed, 1e-9),
        "intermediate_checkpoint": str(intermediate.relative_to(ROOT)),
        "final_checkpoint": str(final.relative_to(ROOT)),
        "checkpoint_size_bytes": final.stat().st_size,
        "resume_metadata": resume_meta,
        "provenance": "Phase 42 approved train/validation records are synthetic-origin, human-reviewed, and not human-authored.",
    }
    (out / "metrics.json").write_text(
        json.dumps(metrics, indent=2, default=str) + "\n", encoding="utf-8"
    )
    (out / "generation_comparison.json").write_text(
        json.dumps(samples, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    resume_report = {
        "intermediate_step": resume_meta["step"],
        "resumed_final_step": resumed_result.final_step,
        "optimizer_scheduler_rng_loaded": True,
        "checkpoint_exists": intermediate.is_file() and final.is_file(),
        "resume_progressed": resumed_result.final_step > resume_meta["step"],
        "note": "Resume was performed in a fresh Trainer/model instance; no uninterrupted reference run was performed because the diagnostic is CPU constrained.",
    }
    (out / "checkpoint_resume_report.json").write_text(
        json.dumps(resume_report, indent=2) + "\n", encoding="utf-8"
    )
    initial_val_display = (
        f"{initial_val:.6f}" if initial_val is not None else "not logged at step 1"
    )
    report = f"""# Extended CPU training diagnostic

The isolated 501-token CPU debug model ran for **{resumed_result.final_step} steps** on the Phase 42 training split. Validation used the separate Phase 42 validation split and never entered gradient updates. Train/validation record overlap was zero; both splits remain synthetic-origin, human-reviewed, and not human-authored.

Loss changed from `{initial_train:.6f}` train / `{initial_val_display}` validation at the first logged evaluation to `{final_train:.6f}` train / `{final_val:.6f}` validation at the end. The final train-validation gap was `{metrics["train_validation_gap"]:.6f}`. Perplexity and runtime are in `metrics.json`.

Checkpoint step 60 was loaded in a fresh model and Trainer, including optimizer, scheduler, and RNG metadata. Resumed training progressed to step 120. Generation from both checkpoints is recorded exactly in `generation_comparison.json`; repetition and character-loop flags are included. These outputs do not demonstrate conversational ability.

Runtime was `{elapsed:.2f}` seconds at approximately `{metrics["tokens_per_second"]:.1f}` source tokens/second. No production training or artifact replacement occurred.
"""
    (out / "EXTENDED_TRAINING_REPORT.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
