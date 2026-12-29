"""Train a tiny from-scratch MiniGPT model on prepared oasst1 data."""

from __future__ import annotations

import argparse
import math
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np
import torch

from model import GPTConfig, MiniGPT
from tokenizer import ByteBPETokenizer

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CKPT_DIR = ROOT / "checkpoints"


def prepare_tokens(
    data_dir: Path,
    vocab_size: int,
    max_train_chars: int,
    reencode: bool = False,
    stage: str = "sft",
) -> tuple[ByteBPETokenizer, np.ndarray, np.ndarray]:
    tok_path = data_dir / "tokenizer.json"
    if stage == "pretrain":
        train_txt = data_dir / "pretrain_train.txt"
        val_txt = data_dir / "pretrain_val.txt"
        if not train_txt.exists():
            train_txt = data_dir / "tinystories_train.txt"
            val_txt = data_dir / "tinystories_val.txt"
        train_npy = data_dir / "pretrain_train_tokens.npy"
        val_npy = data_dir / "pretrain_val_tokens.npy"
    else:
        train_txt = data_dir / "train.txt"
        val_txt = data_dir / "val.txt"
        train_npy = data_dir / "train_tokens.npy"
        val_npy = data_dir / "val_tokens.npy"

    train_text = train_txt.read_text(encoding="utf-8")
    val_text = val_txt.read_text(encoding="utf-8")

    if tok_path.exists():
        tokenizer = ByteBPETokenizer.load(tok_path)
        print(f"Loaded tokenizer from {tok_path} (vocab={tokenizer.vocab_size})")
    else:
        t0 = time.time()
        print(f"Training byte-BPE tokenizer (target vocab={vocab_size})...")
        tokenizer = ByteBPETokenizer.train(train_text, vocab_size=vocab_size)
        tokenizer.save(tok_path)
        print(f"Trained & saved tokenizer in {time.time() - t0:.1f}s (vocab={tokenizer.vocab_size})")

    if not reencode and train_npy.exists() and val_npy.exists():
        train_ids = np.load(train_npy)
        val_ids = np.load(val_npy)
        print(f"Loaded cached {stage} tokens: train={len(train_ids):,}, val={len(val_ids):,}")
    else:
        t0 = time.time()
        sub_train = train_text[:max_train_chars] if max_train_chars > 0 else train_text
        print(f"Encoding {stage} train ({len(sub_train):,} chars) and val ({len(val_text):,} chars)...")
        train_ids = np.array(tokenizer.encode(sub_train), dtype=np.uint16)
        val_ids = np.array(tokenizer.encode(val_text), dtype=np.uint16)
        np.save(train_npy, train_ids)
        np.save(val_npy, val_ids)
        print(f"Encoded in {time.time() - t0:.1f}s: train={len(train_ids):,} tokens, val={len(val_ids):,} tokens")

    return tokenizer, train_ids, val_ids


def get_batch(data: np.ndarray, block_size: int, batch_size: int, device: torch.device) -> tuple[torch.Tensor, torch.Tensor]:
    max_start = len(data) - block_size - 1
    ix = np.random.randint(0, max_start, size=(batch_size,))
    x = np.stack([data[i : i + block_size] for i in ix]).astype(np.int64)
    y = np.stack([data[i + 1 : i + 1 + block_size] for i in ix]).astype(np.int64)
    return torch.from_numpy(x).to(device), torch.from_numpy(y).to(device)


@torch.no_grad()
def estimate_loss(model: MiniGPT, train_ids: np.ndarray, val_ids: np.ndarray, block_size: int, batch_size: int, eval_iters: int, device: torch.device) -> dict[str, float]:
    model.eval()
    out: dict[str, float] = {}
    for split, arr in [("train", train_ids), ("val", val_ids)]:
        losses = []
        for _ in range(eval_iters):
            x, y = get_batch(arr, block_size, batch_size, device)
            _, loss = model(x, y)
            losses.append(float(loss.item()))
        out[split] = sum(losses) / len(losses)
    model.train()
    return out


def get_lr(step: int, max_steps: int, warmup_steps: int, max_lr: float, min_lr: float) -> float:
    if step < warmup_steps:
        return max_lr * (step + 1) / max(1, warmup_steps)
    if step >= max_steps:
        return min_lr
    decay_ratio = (step - warmup_steps) / max(1, max_steps - warmup_steps)
    coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
    return min_lr + coeff * (max_lr - min_lr)


def main() -> None:
    parser = argparse.ArgumentParser(description="Train MiniGPT on oasst1.")
    parser.add_argument("--vocab-size", type=int, default=1024)
    parser.add_argument("--max-train-chars", type=int, default=3_000_000)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--n-layer", type=int, default=4)
    parser.add_argument("--n-head", type=int, default=4)
    parser.add_argument("--n-embd", type=int, default=128)
    parser.add_argument("--dropout", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--eval-interval", type=int, default=100)
    parser.add_argument("--eval-iters", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--stage", choices=["pretrain", "sft"], default="sft", help="pretrain (TinyStories) or sft (oasst1)")
    parser.add_argument("--resume", type=Path, default=None, help="Path to checkpoint to resume from (e.g., checkpoints/last.pt)")
    parser.add_argument("--reencode", action="store_true", help="Re-encode train/val text instead of using cached .npy files")
    parser.add_argument("--reset-step", action="store_true", help="Reset step counter & optimizer when switching from pretrain to SFT")
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = torch.device(args.device)
    CKPT_DIR.mkdir(parents=True, exist_ok=True)

    tokenizer, train_ids, val_ids = prepare_tokens(
        DATA_DIR, args.vocab_size, args.max_train_chars, reencode=args.reencode, stage=args.stage
    )

    start_step = 0
    best_val = float("inf")
    ckpt = None
    if args.resume is not None and args.resume.exists():
        ckpt = torch.load(args.resume, map_location=device, weights_only=True)
        config = GPTConfig(**ckpt["config"])
        model = MiniGPT(config).to(device)
        model.load_state_dict(ckpt["model"])
        if not args.reset_step:
            start_step = int(ckpt.get("step", 0))
            best_val = float(ckpt.get("val_loss", float("inf")))
        print(f"Loaded weights from {args.resume} (stage={args.stage}, start_step={start_step})")
    else:
        config = GPTConfig(
            vocab_size=tokenizer.vocab_size,
            block_size=args.block_size,
            n_layer=args.n_layer,
            n_head=args.n_head,
            n_embd=args.n_embd,
            dropout=args.dropout,
        )
        model = MiniGPT(config).to(device)

    print(f"Device: {device} | Parameters: {model.count_parameters():,} | Config: {asdict(config)}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, betas=(0.9, 0.95), weight_decay=0.01)
    if ckpt is not None and not args.reset_step and "optimizer" in ckpt:
        optimizer.load_state_dict(ckpt["optimizer"])

    total_steps = start_step + args.steps
    warmup_steps = 0 if start_step > 0 else min(50, max(10, args.steps // 10))
    min_lr = args.lr * 0.1
    t_start = time.time()
    tokens_per_step = config.block_size * args.batch_size

    for local_step in range(1, args.steps + 1):
        step = start_step + local_step
        lr = get_lr(local_step - 1, args.steps, warmup_steps, args.lr, min_lr)
        for pg in optimizer.param_groups:
            pg["lr"] = lr

        x, y = get_batch(train_ids, config.block_size, args.batch_size, device)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if local_step == 1 or local_step % args.eval_interval == 0 or local_step == args.steps:
            metrics = estimate_loss(model, train_ids, val_ids, config.block_size, args.batch_size, args.eval_iters, device)
            elapsed = time.time() - t_start
            tok_s = (local_step * tokens_per_step) / max(elapsed, 1e-6)
            print(
                f"step {step:4d}/{total_steps} | lr {lr:.2e} | "
                f"train {metrics['train']:.3f} | val {metrics['val']:.3f} | "
                f"{tok_s:,.0f} tok/s | {elapsed:.1f}s"
            )
            save_ckpt = {
                "model": model.state_dict(),
                "optimizer": optimizer.state_dict(),
                "config": asdict(config),
                "step": step,
                "val_loss": metrics["val"],
            }
            torch.save(save_ckpt, CKPT_DIR / "last.pt")
            if metrics["val"] < best_val:
                best_val = metrics["val"]
                torch.save(save_ckpt, CKPT_DIR / "best.pt")

    print(f"\nDone in {time.time() - t_start:.1f}s | Best val loss: {best_val:.3f}")
    print(f"Saved checkpoints in {CKPT_DIR}")

    # Quick sample generation
    prompt = "<|user|>\nWhat is Python?\n<|assistant|>\n"
    idx = torch.tensor([tokenizer.encode(prompt)], dtype=torch.long, device=device)
    out = model.generate(idx, max_new_tokens=80, temperature=0.6, top_k=25, repetition_penalty=1.15, eos_id=tokenizer.eos_id)
    print("\n--- Sample Output ---")
    print(tokenizer.decode(out[0].tolist()))


if __name__ == "__main__":
    main()
