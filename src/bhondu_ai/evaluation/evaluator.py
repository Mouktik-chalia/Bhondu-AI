"""Model evaluation utilities for Bhondu AI.

Computes exact token-weighted cross-entropy loss and perplexity across batches
with ``model.eval()`` and ``torch.inference_mode()`` (no gradients tracked).
"""

from __future__ import annotations

import math
from contextlib import nullcontext
from dataclasses import dataclass

import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from bhondu_ai.training.trainer import resolve_device


@dataclass
class EvaluationResult:
    """Aggregated validation metrics returned by ``evaluate_model()``."""

    loss: float
    perplexity: float
    num_batches: int
    num_tokens: int
    device: str


def compute_perplexity(loss: float) -> float:
    """Compute perplexity ``exp(loss)`` with overflow protection."""
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError(f"loss must be a number, got {type(loss).__name__}.")
    if math.isnan(loss) or loss < 0.0:
        raise ValueError(f"Cross-entropy loss must be non-negative and not NaN, got {loss}.")
    if math.isinf(loss) or loss > 709.0:
        return float("inf")
    return math.exp(loss)


def _infer_model_device(model: nn.Module) -> torch.device:
    for param in model.parameters():
        return param.device
    for buffer in model.buffers():
        return buffer.device
    return torch.device("cpu")


def evaluate_model(
    model: nn.Module,
    dataloader: DataLoader[tuple[torch.Tensor, torch.Tensor]],
    device: str | torch.device | None = None,
    max_batches: int | None = None,
    amp_dtype: torch.dtype | None = None,
    pad_token_id: int | None = None,
) -> EvaluationResult:
    """Evaluate ``model`` over ``dataloader`` without computing gradients.

    Computes the token-weighted average cross-entropy loss and perplexity.
    Raises ``ValueError`` for empty dataloaders or invalid ``max_batches``.
    """
    if max_batches is not None and max_batches < 1:
        raise ValueError(f"max_batches must be >= 1 when provided, got {max_batches}.")
    if len(dataloader) == 0:
        raise ValueError("Evaluation DataLoader is empty.")

    if device is None:
        target_device = _infer_model_device(model)
    elif isinstance(device, str):
        target_device = resolve_device(device)
    else:
        target_device = device

    model.to(target_device)
    was_training = model.training
    model.eval()

    total_loss_sum = 0.0
    total_tokens = 0
    batches_evaluated = 0

    try:
        with torch.inference_mode():
            for input_ids, targets in dataloader:
                if max_batches is not None and batches_evaluated >= max_batches:
                    break

                input_ids = input_ids.to(
                    target_device,
                    non_blocking=(target_device.type == "cuda"),
                )
                targets = targets.to(
                    target_device,
                    non_blocking=(target_device.type == "cuda"),
                )
                ignore_index = pad_token_id if pad_token_id is not None else -100
                batch_tokens = int((targets != ignore_index).sum().item())
                if batch_tokens == 0:
                    continue

                autocast_ctx = (
                    torch.amp.autocast(device_type=target_device.type, dtype=amp_dtype)
                    if amp_dtype is not None and target_device.type == "cuda"
                    else nullcontext()
                )
                with autocast_ctx:
                    try:
                        _, loss = model(input_ids, targets=targets, pad_token_id=pad_token_id)
                    except TypeError:
                        _, loss = model(input_ids, targets=targets)

                if loss is None:
                    raise RuntimeError("Model returned loss=None when targets were provided.")

                total_loss_sum += float(loss.detach().cpu().item()) * batch_tokens
                total_tokens += batch_tokens
                batches_evaluated += 1
    finally:
        if was_training:
            model.train()

    if batches_evaluated == 0 or total_tokens == 0:
        raise ValueError("No valid evaluation tokens were found in the DataLoader.")

    avg_loss = total_loss_sum / float(total_tokens)
    return EvaluationResult(
        loss=avg_loss,
        perplexity=compute_perplexity(avg_loss),
        num_batches=batches_evaluated,
        num_tokens=total_tokens,
        device=str(target_device),
    )
