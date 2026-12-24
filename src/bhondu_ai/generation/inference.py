"""Checkpoint loading utilities for inference and evaluation."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

import torch

from bhondu_ai.config import ProjectConfig
from bhondu_ai.model.transformer import BhonduTransformerLM
from bhondu_ai.training.checkpoint import CHECKPOINT_FORMAT_VERSION
from bhondu_ai.training.trainer import resolve_device


class VocabSizeProvider(Protocol):
    """Minimal protocol for validating tokenizer/checkpoint compatibility."""

    def get_vocab_size(self) -> int: ...


def load_model_for_inference(
    checkpoint_path: str | Path,
    device: str | torch.device = "auto",
    tokenizer: VocabSizeProvider | None = None,
) -> tuple[BhonduTransformerLM, ProjectConfig, dict[str, Any]]:
    """Load a saved checkpoint into a ``BhonduTransformerLM`` ready for inference.

    Validates:
    - Checkpoint file exists.
    - Checkpoint format version matches ``CHECKPOINT_FORMAT_VERSION``.
    - Model configuration and ``model_state_dict`` are present and compatible.
    - If ``tokenizer`` is provided, its vocabulary size fits within
      ``model.vocab_size``.

    Returns ``(model, project_config, metadata)`` with ``model`` in eval mode
    on ``device``.
    """
    target = Path(checkpoint_path)
    if not target.is_file():
        raise FileNotFoundError(f"Checkpoint file not found: {target}")

    target_device = resolve_device(device) if isinstance(device, str) else device

    try:
        payload: Any = torch.load(target, map_location=target_device, weights_only=False)
    except Exception as exc:
        raise ValueError(f"Failed to read checkpoint {target}: {exc}") from exc

    if not isinstance(payload, dict):
        raise ValueError(
            f"Invalid checkpoint format in {target}: expected dict, got {type(payload).__name__}."
        )

    version = payload.get("format_version")
    if version != CHECKPOINT_FORMAT_VERSION:
        raise ValueError(
            f"Unsupported checkpoint format version: {version!r} "
            f"(expected {CHECKPOINT_FORMAT_VERSION})."
        )

    raw_config = payload.get("config")
    if not isinstance(raw_config, dict) or not isinstance(raw_config.get("model"), dict):
        raise ValueError(
            f"Checkpoint {target} is missing a valid 'config.model' dictionary."
        )

    state_dict = payload.get("model_state_dict")
    if not isinstance(state_dict, dict) or not state_dict:
        raise ValueError(f"Checkpoint {target} is missing a valid 'model_state_dict'.")

    try:
        project_config = ProjectConfig.from_dict(raw_config, validate=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid configuration stored in checkpoint {target}: {exc}") from exc

    if tokenizer is not None:
        tok_vocab_size = tokenizer.get_vocab_size()
        model_vocab_size = project_config.model.vocab_size
        if tok_vocab_size != model_vocab_size:
            raise ValueError(
                f"Tokenizer vocabulary size ({tok_vocab_size}) must exactly match checkpoint "
                f"model.vocab_size ({model_vocab_size})."
            )

    model = BhonduTransformerLM(project_config.model)
    try:
        model.load_state_dict(state_dict, strict=True)
    except RuntimeError as exc:
        raise ValueError(
            f"Checkpoint weights in {target} are incompatible with the restored "
            f"ModelConfig: {exc}"
        ) from exc

    model.to(target_device)
    model.eval()

    metadata: dict[str, Any] = {
        "format_version": version,
        "step": int(payload.get("step", 0)),
        "epoch": int(payload.get("epoch", 0)),
        "extra_metadata": payload.get("extra_metadata", {}),
    }
    return model, project_config, metadata
