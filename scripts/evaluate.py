"""CLI script to evaluate a saved Bhondu AI checkpoint on validation data."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from torch.utils.data import DataLoader

from bhondu_ai.evaluation import evaluate_model
from bhondu_ai.generation import load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.training import TokenSequenceDataset, load_token_ids_from_jsonl


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate a Bhondu AI checkpoint and print cross-entropy loss and perplexity."
    )
    parser.add_argument("--checkpoint", required=True, help="Path to a .pt checkpoint file.")
    parser.add_argument(
        "--tokenizer",
        default="data/tokenizer",
        help="Path to the tokenizer directory or tokenizer.json file.",
    )
    parser.add_argument(
        "--data",
        required=True,
        help="Path to validation data (.jsonl with {'text': ...} records or plain .txt file).",
    )
    parser.add_argument("--batch-size", type=int, default=8, help="Evaluation batch size.")
    parser.add_argument(
        "--seq-len",
        type=int,
        default=None,
        help="Sequence window length (defaults to checkpoint model.context_length).",
    )
    parser.add_argument(
        "--max-batches",
        type=int,
        default=None,
        help="Optional cap on the number of validation batches.",
    )
    parser.add_argument(
        "--device",
        default="auto",
        help="Evaluation device: auto, cpu, cuda, or mps.",
    )
    return parser


def _load_validation_tokens(data_path: Path, tokenizer: BPETokenizer) -> list[int]:
    if not data_path.is_file():
        raise FileNotFoundError(f"Validation data file not found: {data_path}")
    if data_path.suffix.lower() == ".jsonl":
        return load_token_ids_from_jsonl(data_path, tokenizer, add_eos=True)
    text = data_path.read_text(encoding="utf-8")
    if not text:
        raise ValueError(f"Validation text file is empty: {data_path}")
    return tokenizer.encode(text, add_eos=True)


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.batch_size < 1:
        raise ValueError(f"batch_size must be >= 1, got {args.batch_size}.")

    tokenizer = BPETokenizer.load(args.tokenizer)
    model, project_config, meta = load_model_for_inference(
        checkpoint_path=args.checkpoint,
        device=args.device,
        tokenizer=tokenizer,
    )

    seq_len = args.seq_len if args.seq_len is not None else project_config.model.context_length
    token_ids = _load_validation_tokens(Path(args.data), tokenizer)

    dataset = TokenSequenceDataset(
        token_ids=token_ids,
        seq_len=seq_len,
        max_context_length=project_config.model.context_length,
        vocab_size=project_config.model.vocab_size,
        split_name="validation data",
    )
    val_loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=False)

    result = evaluate_model(
        model=model,
        dataloader=val_loader,
        device=args.device,
        max_batches=args.max_batches,
    )

    print(
        f"Checkpoint step={meta['step']} | device={result.device} | "
        f"batches={result.num_batches} | tokens={result.num_tokens}"
    )
    print(f"Loss:       {result.loss:.6f}")
    print(f"Perplexity: {result.perplexity:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
