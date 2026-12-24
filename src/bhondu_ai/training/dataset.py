"""Tokenized dataset and DataLoader utilities for Bhondu AI training.

Provides next-token prediction windows with strict validation so empty,
insufficient, or out-of-range datasets fail clearly instead of being silently
discarded.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

import torch
from torch.utils.data import DataLoader, Dataset


class TextEncoder(Protocol):
    """Minimal protocol satisfied by ``BPETokenizer``."""

    def encode(
        self,
        text: str,
        add_bos: bool = False,
        add_eos: bool = False,
    ) -> list[int]: ...


class TokenSequenceDataset(Dataset[tuple[torch.Tensor, torch.Tensor]]):
    """Fixed-length causal language modeling windows over a 1D token sequence.

    Each item returns ``(input_ids, target_ids)`` of shape ``(seq_len,)`` where
    ``target_ids`` is shifted forward by one token for next-token prediction.
    """

    def __init__(
        self,
        token_ids: Sequence[int] | torch.Tensor,
        seq_len: int,
        max_context_length: int | None = None,
        vocab_size: int | None = None,
        stride: int | None = None,
        split_name: str = "dataset",
    ) -> None:
        if seq_len < 1:
            raise ValueError(f"seq_len must be >= 1, got {seq_len}.")
        if max_context_length is not None and seq_len > max_context_length:
            raise ValueError(
                f"seq_len ({seq_len}) exceeds model context_length ({max_context_length})."
            )

        effective_stride = seq_len if stride is None else stride
        if effective_stride < 1:
            raise ValueError(f"stride must be >= 1, got {effective_stride}.")

        if isinstance(token_ids, torch.Tensor):
            if token_ids.ndim != 1:
                raise ValueError(f"token_ids must be 1D, got shape {tuple(token_ids.shape)}.")
            if token_ids.dtype.is_floating_point or token_ids.dtype == torch.bool:
                raise ValueError(f"token_ids must have an integer dtype, got {token_ids.dtype}.")
            tensor = token_ids.to(dtype=torch.long).cpu()
        else:
            if len(token_ids) == 0:
                raise ValueError(f"{split_name} is empty (0 tokens).")
            for idx, tok in enumerate(token_ids):
                if isinstance(tok, bool) or not isinstance(tok, int):
                    raise ValueError(
                        f"Invalid token ID at index {idx} in {split_name}: {tok!r} "
                        f"(expected int)."
                    )
            tensor = torch.tensor(list(token_ids), dtype=torch.long)

        if tensor.numel() == 0:
            raise ValueError(f"{split_name} is empty (0 tokens).")

        if vocab_size is not None:
            min_id = int(tensor.min().item())
            max_id = int(tensor.max().item())
            if min_id < 0 or max_id >= vocab_size:
                raise ValueError(
                    f"{split_name} contains out-of-range token IDs "
                    f"(min={min_id}, max={max_id}, expected [0, {vocab_size - 1}])."
                )

        min_required = seq_len + 1
        if tensor.numel() < min_required:
            raise ValueError(
                f"{split_name} has insufficient tokens ({tensor.numel()}) for "
                f"seq_len={seq_len} (requires at least {min_required} tokens)."
            )

        self.tokens: torch.Tensor = tensor
        self.seq_len: int = seq_len
        self.stride: int = effective_stride
        self.split_name: str = split_name
        self._num_windows: int = ((self.tokens.numel() - 1 - self.seq_len) // self.stride) + 1

    def __len__(self) -> int:
        return self._num_windows

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        if index < 0 or index >= self._num_windows:
            raise IndexError(f"Window index {index} out of range for length {self._num_windows}.")
        start = index * self.stride
        x = self.tokens[start : start + self.seq_len]
        y = self.tokens[start + 1 : start + self.seq_len + 1]
        return x, y


def build_dataloaders(
    train_tokens: Sequence[int] | torch.Tensor,
    val_tokens: Sequence[int] | torch.Tensor,
    seq_len: int,
    batch_size: int,
    max_context_length: int,
    vocab_size: int | None = None,
    num_workers: int = 0,
    seed: int = 42,
    stride: int | None = None,
) -> tuple[
    DataLoader[tuple[torch.Tensor, torch.Tensor]],
    DataLoader[tuple[torch.Tensor, torch.Tensor]],
]:
    """Build separate, non-leaking train and validation ``DataLoader`` instances."""
    if batch_size < 1:
        raise ValueError(f"batch_size must be >= 1, got {batch_size}.")

    train_dataset = TokenSequenceDataset(
        token_ids=train_tokens,
        seq_len=seq_len,
        max_context_length=max_context_length,
        vocab_size=vocab_size,
        stride=stride,
        split_name="train split",
    )
    val_dataset = TokenSequenceDataset(
        token_ids=val_tokens,
        seq_len=seq_len,
        max_context_length=max_context_length,
        vocab_size=vocab_size,
        stride=stride,
        split_name="validation split",
    )

    generator = torch.Generator()
    generator.manual_seed(seed)

    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        generator=generator,
        drop_last=False,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        drop_last=False,
    )
    return train_loader, val_loader


def load_token_ids_from_jsonl(
    jsonl_path: str | Path,
    tokenizer: TextEncoder,
    add_bos: bool = False,
    add_eos: bool = True,
) -> list[int]:
    """Tokenize a processed JSONL split produced by ``bhondu_ai.data.pipeline``.

    Expects each non-empty line to be a JSON object with a ``"text"`` string field.
    Raises clear errors for missing files, malformed JSON, or empty output.
    """
    path = Path(jsonl_path)
    if not path.is_file():
        raise FileNotFoundError(f"Processed JSONL split not found: {path}")

    token_ids: list[int] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_num, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Malformed JSON in {path} at line {line_num}: {exc}") from exc
            if not isinstance(record, dict) or not isinstance(record.get("text"), str):
                raise ValueError(
                    f"Invalid record in {path} at line {line_num}: expected object with 'text' str."
                )
            text = record["text"]
            if not text:
                raise ValueError(f"Empty text record encountered in {path} at line {line_num}.")
            token_ids.extend(tokenizer.encode(text, add_bos=add_bos, add_eos=add_eos))

    if not token_ids:
        raise ValueError(f"No tokens produced from {path}.")
    return token_ids
