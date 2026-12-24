"""Atomic checkpoint saving and resuming utilities for Bhondu AI.

Saves:
- model weights (``model_state_dict``)
- optimizer state (``optimizer_state_dict``)
- scheduler state (``scheduler_state_dict``, optional)
- GradScaler state (``scaler_state_dict``, optional)
- training step (``step``) and epoch (``epoch``)
- configuration dictionary (``config``)
- optional extra metadata
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
from torch.optim import Optimizer
from torch.optim.lr_scheduler import LRScheduler

from bhondu_ai.config import ProjectConfig

CHECKPOINT_FORMAT_VERSION = 1


def _capture_rng_state() -> dict[str, Any]:
    """Capture Python, optional NumPy, PyTorch CPU, and optional CUDA RNG states."""
    numpy_state: Any = None
    try:
        import numpy as np

        numpy_state = np.random.get_state()
    except ImportError:
        numpy_state = None

    cuda_state: list[torch.Tensor] | None = None
    if torch.cuda.is_available():
        cuda_state = [t.cpu() for t in torch.cuda.get_rng_state_all()]

    return {
        "python": random.getstate(),
        "numpy": numpy_state,
        "torch_cpu": torch.get_rng_state(),
        "torch_cuda": cuda_state,
    }


def _restore_rng_state(rng_state: dict[str, Any] | None) -> bool:
    """Restore saved RNG states safely; returns ``False`` for legacy checkpoints."""
    if not isinstance(rng_state, dict):
        return False

    restored = False
    if rng_state.get("python") is not None:
        random.setstate(rng_state["python"])
        restored = True

    numpy_state = rng_state.get("numpy")
    if numpy_state is not None:
        try:
            import numpy as np

            np.random.set_state(numpy_state)
            restored = True
        except ImportError:
            pass

    cpu_state = rng_state.get("torch_cpu")
    if cpu_state is not None:
        if isinstance(cpu_state, torch.Tensor):
            torch.set_rng_state(cpu_state.to(device="cpu", dtype=torch.uint8))
            restored = True

    cuda_state = rng_state.get("torch_cuda")
    if cuda_state is not None and torch.cuda.is_available():
        if len(cuda_state) == torch.cuda.device_count():
            torch.cuda.set_rng_state_all(
                [t.to(device="cpu", dtype=torch.uint8) for t in cuda_state]
            )
            restored = True

    return restored


def save_checkpoint(
    path: str | Path,
    model: nn.Module,
    optimizer: Optimizer,
    step: int,
    config: ProjectConfig | dict[str, Any],
    scheduler: LRScheduler | None = None,
    scaler: torch.amp.GradScaler | None = None,
    epoch: int = 0,
    extra_metadata: dict[str, Any] | None = None,
    save_rng_state: bool = True,
) -> Path:
    """Save a training checkpoint atomically to ``path``.

    Writes to a temporary file in the same directory first and then replaces
    the destination path so interrupted writes (for example on Google Colab
    disconnects) do not leave a corrupted checkpoint behind.
    """
    if step < 0:
        raise ValueError(f"step must be non-negative, got {step}.")
    if epoch < 0:
        raise ValueError(f"epoch must be non-negative, got {epoch}.")

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(target.suffix + ".tmp")

    config_dict = config.to_dict() if isinstance(config, ProjectConfig) else dict(config)
    scaler_state = scaler.state_dict() if (scaler is not None and scaler.is_enabled()) else None

    payload: dict[str, Any] = {
        "format_version": CHECKPOINT_FORMAT_VERSION,
        "step": int(step),
        "epoch": int(epoch),
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "scheduler_state_dict": scheduler.state_dict() if scheduler is not None else None,
        "scaler_state_dict": scaler_state,
        "config": config_dict,
        "extra_metadata": dict(extra_metadata) if extra_metadata is not None else {},
        "rng_state": _capture_rng_state() if save_rng_state else None,
    }

    torch.save(payload, tmp_path)
    tmp_path.replace(target)
    return target


def load_checkpoint(
    path: str | Path,
    model: nn.Module,
    optimizer: Optimizer | None = None,
    scheduler: LRScheduler | None = None,
    scaler: torch.amp.GradScaler | None = None,
    map_location: str | torch.device = "cpu",
    restore_rng_state: bool = True,
) -> dict[str, Any]:
    """Load a checkpoint and restore model, optimizer, scheduler, and scaler state.

    Returns a dictionary containing ``step``, ``epoch``, ``config``,
    ``extra_metadata``, and ``format_version``.
    """
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Checkpoint file not found: {target}")

    payload: dict[str, Any] = torch.load(target, map_location=map_location, weights_only=False)

    version = payload.get("format_version")
    if version != CHECKPOINT_FORMAT_VERSION:
        raise ValueError(f"Unsupported checkpoint format version: {version}")

    model.load_state_dict(payload["model_state_dict"])

    saved_config = payload.get("config", {})
    current_config = getattr(getattr(model, "config", None), "vocab_size", None)
    saved_vocab = (
        saved_config.get("model", {}).get("vocab_size")
        if isinstance(saved_config, dict)
        else None
    )
    if current_config is not None and saved_vocab is not None and current_config != saved_vocab:
        raise ValueError(
            f"Checkpoint vocabulary ({saved_vocab}) is incompatible with "
            f"model vocabulary ({current_config})."
        )

    if optimizer is not None and payload.get("optimizer_state_dict") is not None:
        optimizer.load_state_dict(payload["optimizer_state_dict"])

    if scheduler is not None and payload.get("scheduler_state_dict") is not None:
        scheduler.load_state_dict(payload["scheduler_state_dict"])

    if (
        scaler is not None
        and scaler.is_enabled()
        and payload.get("scaler_state_dict") is not None
    ):
        scaler.load_state_dict(payload["scaler_state_dict"])

    rng_state_restored = False
    if restore_rng_state:
        rng_state_restored = _restore_rng_state(payload.get("rng_state"))

    return {
        "format_version": version,
        "step": int(payload["step"]),
        "epoch": int(payload.get("epoch", 0)),
        "config": payload["config"],
        "extra_metadata": payload.get("extra_metadata", {}),
        "rng_state_restored": rng_state_restored,
    }
