"""Stream a clean, CPU-friendly subset of TinyStories from Hugging Face."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from datasets import load_dataset

DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "data"


def main() -> None:
    parser = argparse.ArgumentParser(description="Download a TinyStories subset for local pretraining.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--train-stories", type=int, default=25000)
    parser.add_argument("--val-stories", type=int, default=1000)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Streaming {args.train_stories:,} train + {args.val_stories:,} val stories from roneneldan/TinyStories...")

    ds = load_dataset("roneneldan/TinyStories", split="train", streaming=True)
    val_stories: list[str] = []
    train_stories: list[str] = []

    for i, row in enumerate(ds):
        text = (row.get("text") or "").strip()
        if not text:
            continue
        formatted = text + "\n<|eos|>\n"
        if len(val_stories) < args.val_stories:
            val_stories.append(formatted)
        elif len(train_stories) < args.train_stories:
            train_stories.append(formatted)
        else:
            break
        if (i + 1) % 5000 == 0:
            print(f"  collected {len(train_stories):,} train / {len(val_stories):,} val...")

    train_text = "\n".join(train_stories)
    val_text = "\n".join(val_stories)

    train_path = args.out_dir / "tinystories_train.txt"
    val_path = args.out_dir / "tinystories_val.txt"
    train_path.write_text(train_text, encoding="utf-8")
    val_path.write_text(val_text, encoding="utf-8")

    stats = {
        "source": "roneneldan/TinyStories",
        "train_stories": len(train_stories),
        "val_stories": len(val_stories),
        "train_mb": round(len(train_text.encode("utf-8")) / (1024 * 1024), 2),
        "val_mb": round(len(val_text.encode("utf-8")) / (1024 * 1024), 2),
    }
    (args.out_dir / "tinystories_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))
    print(f"Saved: {train_path} and {val_path}")


if __name__ == "__main__":
    main()
