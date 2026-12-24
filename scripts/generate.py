"""CLI script to generate text from a saved Bhondu AI checkpoint."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from bhondu_ai.generation import generate_text, load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate text autoregressively from a Bhondu AI checkpoint."
    )
    parser.add_argument("--checkpoint", required=True, help="Path to a .pt checkpoint file.")
    parser.add_argument(
        "--tokenizer",
        default="data/tokenizer",
        help="Path to the tokenizer directory or tokenizer.json file.",
    )
    parser.add_argument("--prompt", required=True, help="Input prompt text.")
    parser.add_argument("--max-new-tokens", type=int, default=None, help="Max tokens to generate.")
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Sampling temperature (0 for greedy decoding).",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=None,
        help="Top-k sampling cutoff (0 disables).",
    )
    parser.add_argument("--top-p", type=float, default=None, help="Top-p nucleus cutoff in (0, 1].")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for sampling.")
    parser.add_argument(
        "--device",
        default="auto",
        help="Inference device: auto, cpu, cuda, or mps.",
    )
    parser.add_argument(
        "--no-eos",
        action="store_true",
        help="Do not stop generation early on the EOS token.",
    )
    parser.add_argument(
        "--skip-special-tokens",
        action="store_true",
        help="Omit special tokens when decoding output text.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    tokenizer = BPETokenizer.load(args.tokenizer)
    model, project_config, meta = load_model_for_inference(
        checkpoint_path=args.checkpoint,
        device=args.device,
        tokenizer=tokenizer,
    )

    result = generate_text(
        model=model,
        tokenizer=tokenizer,
        prompt=args.prompt,
        config=project_config.generation,
        max_new_tokens=args.max_new_tokens,
        temperature=args.temperature,
        top_k=args.top_k,
        top_p=args.top_p,
        stop_on_eos=not args.no_eos,
        seed=args.seed,
        device=args.device,
        skip_special_tokens=args.skip_special_tokens,
    )

    print(
        f"Loaded checkpoint step={meta['step']} | device={result.device} | "
        f"generated_tokens={result.num_generated_tokens} | stopped_on_eos={result.stopped_on_eos}"
    )
    print("-" * 60)
    print(result.full_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
