"""Prepare English conversations from OpenAssistant (oasst1) for LLM training."""

from __future__ import annotations

import argparse
import gzip
import json
import random
from pathlib import Path

USER_TAG = "<|user|>"
ASSISTANT_TAG = "<|assistant|>"
EOS_TAG = "<|eos|>"

DEFAULT_INPUT = Path(r"C:\Users\Mouktik\Desktop\oasst1\2023-04-12_oasst_ready.trees.jsonl.gz")
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "data"


def pick_best_reply(replies: list[dict]) -> dict | None:
    """Return the highest-ranked non-deleted reply (rank 0 is best)."""
    candidates = [
        r for r in replies
        if not r.get("deleted") and isinstance(r.get("text"), str) and r["text"].strip()
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda r: (r.get("rank") is None, r.get("rank", 999)))
    return candidates[0]


def extract_conversation(tree: dict, lang: str = "en", max_turns: int = 8) -> str | None:
    """Walk the top-ranked path of an oasst1 tree and format it as plain text."""
    prompt = tree.get("prompt")
    if not isinstance(prompt, dict):
        return None
    if prompt.get("deleted") or prompt.get("lang") != lang:
        return None

    parts: list[str] = []
    node: dict | None = prompt
    turns = 0
    while node is not None and turns < max_turns:
        text = (node.get("text") or "").strip()
        if not text:
            break
        role = node.get("role")
        tag = USER_TAG if role == "prompter" else ASSISTANT_TAG
        parts.append(f"{tag}\n{text}")
        turns += 1
        replies = node.get("replies") or []
        next_node = pick_best_reply(replies)
        if next_node is not None and next_node.get("lang") not in (None, lang):
            break
        node = next_node

    # Require at least one user prompt and one assistant reply
    if len(parts) < 2:
        return None
    return "\n".join(parts) + f"\n{EOS_TAG}\n"


def prepare(input_path: Path, out_dir: Path, lang: str = "en", val_ratio: float = 0.05, seed: int = 42) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    conversations: list[str] = []
    total_trees = 0

    with gzip.open(input_path, "rt", encoding="utf-8") as f:
        for line in f:
            total_trees += 1
            tree = json.loads(line)
            conv = extract_conversation(tree, lang=lang)
            if conv is not None:
                conversations.append(conv)

    rng = random.Random(seed)
    rng.shuffle(conversations)

    n_val = max(1, int(len(conversations) * val_ratio))
    val_convs = conversations[:n_val]
    train_convs = conversations[n_val:]

    train_path = out_dir / "train.txt"
    val_path = out_dir / "val.txt"
    train_text = "\n".join(train_convs)
    val_text = "\n".join(val_convs)

    train_path.write_text(train_text, encoding="utf-8")
    val_path.write_text(val_text, encoding="utf-8")

    stats = {
        "source": str(input_path),
        "lang": lang,
        "total_trees": total_trees,
        "kept_conversations": len(conversations),
        "train_conversations": len(train_convs),
        "val_conversations": len(val_convs),
        "train_chars": len(train_text),
        "val_chars": len(val_text),
        "seed": seed,
    }
    stats_path = out_dir / "stats.json"
    stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")

    print(json.dumps(stats, indent=2))
    print(f"Saved: {train_path} and {val_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare oasst1 conversations for training.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--lang", type=str, default="en")
    parser.add_argument("--val-ratio", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    prepare(args.input, args.out_dir, lang=args.lang, val_ratio=args.val_ratio, seed=args.seed)


if __name__ == "__main__":
    main()
