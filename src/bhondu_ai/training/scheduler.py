"""Learning rate schedulers for Bhondu AI training."""

from __future__ import annotations

import math

from torch.optim import Optimizer
from torch.optim.lr_scheduler import LambdaLR

from bhondu_ai.config import TrainingConfig


def build_lr_scheduler(
    optimizer: Optimizer,
    config: TrainingConfig,
) -> LambdaLR:
    """Create a warmup + decay ``LambdaLR`` scheduler from ``TrainingConfig``.

    Supported schedules (``config.lr_schedule``):
    - ``"cosine"``: linear warmup from 0 to ``learning_rate``, then cosine decay
      down to ``min_learning_rate``.
    - ``"linear"``: linear warmup, then linear decay to ``min_learning_rate``.
    - ``"constant"``: linear warmup, then constant ``learning_rate``.
    """
    if config.max_steps < 1:
        raise ValueError(f"max_steps must be >= 1, got {config.max_steps}.")
    if config.warmup_steps < 0:
        raise ValueError(f"warmup_steps must be >= 0, got {config.warmup_steps}.")
    if config.learning_rate <= 0.0:
        raise ValueError(f"learning_rate must be > 0, got {config.learning_rate}.")
    if config.min_learning_rate < 0.0 or config.min_learning_rate > config.learning_rate:
        raise ValueError(
            f"min_learning_rate ({config.min_learning_rate}) must be in "
            f"[0.0, {config.learning_rate}]."
        )

    max_steps = config.max_steps
    warmup_steps = config.warmup_steps
    min_ratio = config.min_learning_rate / config.learning_rate
    schedule = config.lr_schedule

    def lr_lambda(current_step: int) -> float:
        # Linear warmup from 1/warmup_steps up to 1.0.
        if warmup_steps > 0 and current_step < warmup_steps:
            return float(current_step + 1) / float(max(1, warmup_steps))

        if schedule == "constant":
            return 1.0

        if current_step >= max_steps:
            return min_ratio

        decay_steps = max(1, max_steps - warmup_steps)
        progress = float(current_step - warmup_steps) / float(decay_steps)
        progress = min(max(progress, 0.0), 1.0)

        if schedule == "linear":
            return 1.0 - progress * (1.0 - min_ratio)

        if schedule == "cosine":
            cosine_decay = 0.5 * (1.0 + math.cos(math.pi * progress))
            return min_ratio + (1.0 - min_ratio) * cosine_decay

        raise ValueError(f"Unsupported lr_schedule: {schedule!r}")

    return LambdaLR(optimizer, lr_lambda=lr_lambda)
