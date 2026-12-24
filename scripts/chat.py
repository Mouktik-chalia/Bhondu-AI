"""Minimal interactive terminal chat loop for a saved Bhondu AI checkpoint."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bhondu_ai.generation import generate_text, load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Interactive terminal chat with Bhondu AI.")
    parser.add_argument(
        "--checkpoint",
        default="experiments/cpu_extended_diagnostic/checkpoints/checkpoint_step_120.pt",
        help="Path to a .pt checkpoint file.",
    )
    parser.add_argument("--tokenizer", default="data/tokenizer")
    parser.add_argument("--max-new-tokens", type=int, default=64)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--top-p", type=float, default=0.9)
    parser.add_argument("--top-k", type=int, default=40)
    parser.add_argument("--repetition-penalty", type=float, default=1.15)
    parser.add_argument("--no-repeat-ngram-size", type=int, default=3)
    parser.add_argument("--device", default="auto")
    args = parser.parse_args(argv)

    tokenizer = BPETokenizer.load(args.tokenizer)
    model, project_config, meta = load_model_for_inference(
        checkpoint_path=args.checkpoint,
        device=args.device,
        tokenizer=tokenizer,
    )
    print(
        f"loaded checkpoint step={meta['step']} | vocab={tokenizer.get_vocab_size()} "
        "| EXPERIMENTAL / undertrained model (type /exit to quit)"
    )
    history: list[str] = []
    while True:
        try:
            user_msg = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_msg or user_msg.lower() in {"/exit", "/quit", "exit", "quit"}:
            break

        history.append(f"User: {user_msg}")
        prompt = "\n".join(history[-8:]) + "\nAssistant:"
        result = generate_text(
            model=model,
            tokenizer=tokenizer,
            prompt=prompt,
            config=project_config.generation,
            max_new_tokens=args.max_new_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
            top_k=args.top_k,
            repetition_penalty=args.repetition_penalty,
            no_repeat_ngram_size=args.no_repeat_ngram_size,
            stop_on_eos=True,
            device=args.device,
            skip_special_tokens=True,
        )
        reply = result.generated_text.split("\nUser:", 1)[0].strip()
        history.append(f"Assistant: {reply}")
        print(f"Bhondu: {reply}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
