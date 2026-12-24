"""CLI script to train and save Bhondu AI's custom byte-level BPE tokenizer.

Example usage:
    python -m bhondu_ai.tokenizer.train_tokenizer ^
        --corpus tests/data/sample_corpus.txt ^
        --output data/tokenizer ^
        --vocab-size 8000 ^
        --min-frequency 2 ^
        --seed 42
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from bhondu_ai.tokenizer.bpe_tokenizer import BPETokenizer
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train Bhondu AI's custom byte-level BPE tokenizer from scratch."
    )
    parser.add_argument(
        "--corpus",
        type=Path,
        required=True,
        help="Path to a UTF-8 text corpus file.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/tokenizer"),
        help="Output directory or .json file path (default: data/tokenizer).",
    )
    parser.add_argument(
        "--vocab-size",
        type=int,
        default=8000,
        help="Target vocabulary size including 256 byte tokens and special tokens (default: 8000).",
    )
    parser.add_argument(
        "--min-frequency",
        type=int,
        default=2,
        help="Minimum pair frequency required to learn a merge (default: 2).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed recorded in tokenizer metadata (default: 42).",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print periodic merge progress during training.",
    )
    return parser.parse_args()


def train_tokenizer(
    corpus_path: Path,
    output_path: Path,
    vocab_size: int = 8000,
    min_frequency: int = 2,
    seed: int = 42,
    verbose: bool = False,
) -> tuple[BPETokenizer, dict[str, int], Path]:
    """Train a BPETokenizer from a corpus file and save it to disk."""
    config = BPETokenizerConfig(
        vocab_size=vocab_size,
        min_frequency=min_frequency,
        seed=seed,
    )
    tokenizer = BPETokenizer(config=config)
    start = time.perf_counter()
    stats = tokenizer.train(corpus_path, verbose=verbose)
    elapsed = time.perf_counter() - start
    saved_path = tokenizer.save(output_path)

    print(f"Trained BPE tokenizer in {elapsed:.2f}s")
    print(f"  Corpus:            {corpus_path}")
    print(f"  Target vocab size: {stats['target_vocab_size']}")
    print(f"  Final vocab size:  {stats['vocab_size']}")
    print(f"  Merges learned:    {stats['num_merges']}")
    print(f"  Unique chunks:     {stats['unique_chunks']}")
    print(f"  Saved to:          {saved_path}")
    return tokenizer, stats, saved_path


def main() -> None:
    args = parse_args()
    train_tokenizer(
        corpus_path=args.corpus,
        output_path=args.output,
        vocab_size=args.vocab_size,
        min_frequency=args.min_frequency,
        seed=args.seed,
        verbose=args.verbose,
    )


if __name__ == "__main__":
    main()
