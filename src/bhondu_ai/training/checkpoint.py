"""Atomic checkpoint saving and resuming utilities for Bhondu AI.

Saves:
- model weights (``model_state_dict``)
- optimizer state (``optimizer_state_dict``)
- scheduler state (``scheduler_state_dict``, optional)
- training step (``step``)
- configuration dictionary (``config``)
- optional extra metadata
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
from torch.optim import Optimizer
from torch.optim.lr_scheduler import LRScheduler

from bhondu_ai.config import ProjectConfig

CHECKPOINT_FORMAT_VERSION = 1


def save_checkpoint(
    path: str | Path,
    model: nn.Module,
    optimizer: Optimizer,
    step: int,
    config: ProjectConfig | dict[str, Any],
    scheduler: LRScheduler | None = None,
    extra_metadata: dict[str, Any] | None = None,
) -> Path:
    """Save a training checkpoint atomically to ``path``.

    Writes to a temporary file in the same directory first and then replaces
    the destination path so interrupted writes (for example on Google Colab
    disconnects) do not leave a corrupted checkpoint behind.
    """
    if step < 0:
        raise ValueError(f"step must be non-negative, got {step}.")

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(target.suffix + ".tmp")

    config_dict = config.to_dict() if isinstance(config, ProjectConfig) else dict(config)

    payload: dict[str, Any] = {
        "format_version": CHECKPOINT_FORMAT_VERSION,
        "step": int(step),
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "scheduler_state_dict": scheduler.state_dict() if scheduler is not None else None,
        "config": config_dict,
        "extra_metadata": dict(extra_metadata) if extra_metadata is not None else {},
    }

    torch.save(payload, tmp_path)
    tmp_path.replace(target)
    return target


def load_checkpoint(
    path: str | Path,
    model: nn.Module,
    optimizer: Optimizer | None = None,
    scheduler: LRScheduler | None = None,
    map_location: str | torch.device = "cpu",
) -> dict[str, Any]:
    """Load a checkpoint and restore model, optimizer, and optional scheduler state.

    Returns a dictionary containing ``step``, ``config``, ``extra_metadata``,
    and ``format_version``.
    """
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Checkpoint file not found: {target}")

    payload: dict[str, Any] = torch.load(target, map_location=map_location, weights_only=False)

    version = payload.get("format_version")
    if version != CHECKPOINT_FORMAT_VERSION:
        raise ValueError(f"Unsupported checkpoint format version: {version}")

    model.load_state_dict(payload["model_state_dict"])

    if optimizer is not None and payload.get("optimizer_state_dict") is not None:
        optimizer.load_state_dict(payload["optimizer_state_dict"])

    if scheduler is not None and payload.get("scheduler_state_dict") is not None:
        scheduler.load_state_dict(payload["scheduler_state_dict"])

    return {
        "format_version": version,
        "step": int(payload["step"]),
        "config": payload["config"],
        "extra_metadata": payload.get("extra_metadata", {}),
    }
