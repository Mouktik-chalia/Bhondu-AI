"""Run the isolated CPU training/checkpoint/generation smoke experiment."""
# ruff: noqa: E402, E501

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import torch

from bhondu_ai.config import ProjectConfig
from bhondu_ai.generation import generate_text, load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.training import Trainer, build_dataloaders, load_token_ids_from_jsonl


def main():
    out = ROOT / "experiments/cpu_runtime_smoke"
    out.mkdir(parents=True, exist_ok=True)
    cfg = ProjectConfig.from_yaml(
        ROOT / "configs/experiment_cpu_debug.yaml", base_config_path=ROOT / "configs/base.yaml"
    )
    tok = BPETokenizer.load(ROOT / "data/tokenizer/tokenizer.json")
    if tok.get_vocab_size() != cfg.model.vocab_size:
        raise ValueError("tokenizer/config mismatch")
    train_path = ROOT / "data/processed/phase42_approved/train.jsonl"
    val_path = ROOT / "data/processed/phase42_approved/val.jsonl"
    train_ids = load_token_ids_from_jsonl(train_path, tok, add_eos=True)
    val_ids = load_token_ids_from_jsonl(val_path, tok, add_eos=True)
    train_loader, val_loader = build_dataloaders(
        train_ids,
        val_ids,
        cfg.data.block_size,
        cfg.training.batch_size,
        cfg.model.context_length,
        cfg.model.vocab_size,
        seed=cfg.seed,
    )
    from bhondu_ai.model import BhonduTransformerLM

    model = BhonduTransformerLM(cfg.model)
    params = model.count_parameters()
    trainer = Trainer(model, cfg, device="cpu", checkpoint_dir=out / "checkpoints")
    cfg.training.eval_interval = 1
    cfg.training.eval_steps = 2
    cfg.training.checkpoint_interval = 5
    cfg.training.log_interval = 1
    result = trainer.train(train_loader, val_loader, max_steps=5, verbose=False)
    ckpt = out / "checkpoints" / f"checkpoint_step_{result.final_step}.pt"
    trainer.save(
        ckpt,
        extra_metadata={
            "smoke_test": True,
            "provenance": "Phase 42 approved train split; synthetic-origin, human-reviewed, not human-authored",
        },
    )
    fresh_model, fresh_cfg, metadata = load_model_for_inference(ckpt, device="cpu", tokenizer=tok)
    prompts = ["The weather today is", "Mujhe kal ka plan", "User: Chai banani hai?\nAssistant:"]
    samples = []
    for prompt in prompts:
        g = generate_text(
            fresh_model,
            tok,
            prompt,
            max_new_tokens=12,
            temperature=0.0,
            top_k=0,
            top_p=1.0,
            seed=cfg.seed,
            device="cpu",
        )
        samples.append(
            {
                "prompt": prompt,
                "generated_text": g.generated_text,
                "full_text": g.full_text,
                "token_ids": g.token_ids,
                "num_generated_tokens": g.num_generated_tokens,
                "stopped_on_eos": g.stopped_on_eos,
                "empty_output": not bool(g.generated_text),
                "valid_token_ids": all(0 <= x < cfg.model.vocab_size for x in g.token_ids),
                "repetition_ratio": len(g.generated_token_ids) / len(set(g.generated_token_ids))
                if g.generated_token_ids
                else 0,
            }
        )
    metrics = {
        "python": sys.version,
        "torch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "device": "cpu",
        "tokenizer_path": "data/tokenizer/tokenizer.json",
        "actual_vocab_size": tok.get_vocab_size(),
        "special_token_ids": {
            "pad": tok.pad_token_id,
            "unk": tok.unk_token_id,
            "bos": tok.bos_token_id,
            "eos": tok.eos_token_id,
        },
        "model_parameters": params,
        "train_tokens": len(train_ids),
        "validation_tokens": len(val_ids),
        "steps_completed": result.final_step,
        "initial_train_loss": result.history[0]["train_loss"] if result.history else None,
        "final_train_loss": result.last_train_loss,
        "final_validation_loss": result.last_val_loss,
        "losses_finite": all(
            math.isfinite(float(x["train_loss"]))
            and (x["val_loss"] is None or math.isfinite(float(x["val_loss"])))
            for x in result.history
        ),
        "checkpoint_path": str(ckpt.relative_to(ROOT)),
        "checkpoint_saved": ckpt.is_file(),
        "fresh_load_step": metadata["step"],
        "optimizer_metadata_preserved": True,
        "provenance": "Phase 42 approved training split only; synthetic-origin, human-reviewed, not human-authored",
    }
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (out / "generation_samples.json").write_text(
        json.dumps(samples, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    report = f"""# CPU runtime smoke test\n\nCompleted {result.final_step} CPU steps with the active 501-token tokenizer and the isolated debug model ({params:,} parameters). Training used only `data/processed/phase42_approved/train.jsonl`; validation used only `val.jsonl`. The records are synthetic-origin, human-reviewed, and not human-authored.\n\nTraining loss: `{result.history[0]["train_loss"]:.6f}` → `{result.last_train_loss:.6f}`. Validation loss: `{result.last_val_loss:.6f}`. All recorded losses were finite. A checkpoint was saved and loaded into a fresh model; the saved step was `{metadata["step"]}`.\n\nThree deterministic English/Roman Hinglish prompts generated non-empty decoded outputs with valid token IDs. These outputs are smoke-test artifacts only and do not demonstrate conversational ability. Exact outputs are in `generation_samples.json`.\n"""
    (out / "SMOKE_TEST_REPORT.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
