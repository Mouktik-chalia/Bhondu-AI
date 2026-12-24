"""Tiny CPU-only experimental smoke checkpoint trainer for local chat testing.

Strictly isolated:
  - Uses ONLY first-party synthetic records from
    ``data/audits/hinglish/phase33/accepted_records.jsonl``.
  - Does NOT touch ``data/manifest.json``, ``data/tokenizer/tokenizer.json``,
    or any Gutenberg dataset.
  - Saves to ``experiments/local_smoke_chat/checkpoint.pt``.
  - NOT a production or commercial model — intended only to verify the
    end-to-end generation/chat pipeline locally.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import torch
import torch.nn.functional as F

from bhondu_ai.config import ModelConfig, ProjectConfig
from bhondu_ai.model.transformer import BhonduTransformerLM
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.training.checkpoint import save_checkpoint


def main() -> int:
    parser = argparse.ArgumentParser(description="Train a tiny experimental local smoke model.")
    parser.add_argument(
        "--data",
        type=Path,
        default=Path("data/audits/hinglish/phase33/accepted_records.jsonl"),
    )
    parser.add_argument("--tokenizer", type=Path, default=Path("data/tokenizer"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("experiments/local_smoke_chat/checkpoint.pt"),
    )
    parser.add_argument("--steps", type=int, default=150)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--seq-len", type=int, default=128)
    parser.add_argument("--lr", type=float, default=3e-3)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    tokenizer = BPETokenizer.load(args.tokenizer)
    vocab_size = tokenizer.get_vocab_size()

    rows = [
        json.loads(line)["text"]
        for line in args.data.open(encoding="utf-8")
        if line.strip()
    ]
    eos_id = getattr(tokenizer, "eos_token_id", 259)
    stream: list[int] = []
    for txt in rows:
        stream.extend(tokenizer.encode(txt))
        stream.append(eos_id)
    data_tensor = torch.tensor(stream, dtype=torch.long)

    model_cfg = ModelConfig(
        vocab_size=vocab_size,
        context_length=args.seq_len,
        n_layers=2,
        n_heads=4,
        d_model=128,
        dropout=0.1,
    )
    project_cfg = ProjectConfig(model=model_cfg)
    model = BhonduTransformerLM(model_cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)

    n_params = sum(p.numel() for p in model.parameters())
    print(
        f"EXPERIMENTAL SMOKE RUN | device=cpu | params={n_params:,} | "
        f"tokens={len(data_tensor):,} | steps={args.steps}"
    )

    model.train()
    max_start = len(data_tensor) - args.seq_len - 1
    if max_start <= 0:
        raise ValueError("Not enough tokens for the requested seq_len.")

    for step in range(1, args.steps + 1):
        starts = torch.randint(0, max_start, (args.batch_size,))
        x = torch.stack([data_tensor[s : s + args.seq_len] for s in starts])
        y = torch.stack([data_tensor[s + 1 : s + 1 + args.seq_len] for s in starts])

        optimizer.zero_grad(set_to_none=True)
        out = model(x)
        logits = out[0] if isinstance(out, tuple) else out
        loss = F.cross_entropy(logits.view(-1, vocab_size), y.view(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1 or step % 30 == 0 or step == args.steps:
            print(f"  step {step:3d}/{args.steps} | loss={loss.item():.4f}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    save_checkpoint(
        path=args.output,
        model=model,
        optimizer=optimizer,
        step=args.steps,
        config=project_cfg,
        extra_metadata={
            "experiment": "local_smoke_chat",
            "approved_for_commercial_use": False,
            "data_source": str(args.data).replace("\\", "/"),
        },
    )
    print(f"Saved experimental smoke checkpoint -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
