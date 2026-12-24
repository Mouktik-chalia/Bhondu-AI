"""Typed configuration system for Bhondu AI.

This module defines validated dataclasses for project paths, tokenizer,
dataset, model architecture, training, and generation settings.

Note: No model, tokenizer, or training logic lives here. Configurations
are kept pure and serializable so local development (Windows) and GPU
training (Google Colab Pro) can share the same definitions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from bhondu_ai.tokenizer.tokenizer_config import DEFAULT_SPECIAL_TOKENS

try:
    import yaml
except ImportError:  # pragma: no cover - handled gracefully when PyYAML is not yet installed
    yaml = None  # type: ignore[assignment]


VALID_DEVICES = {"auto", "cpu", "cuda", "mps"}
VALID_PRECISIONS = {"fp32", "fp16", "bf16"}
VALID_LR_SCHEDULES = {"cosine", "linear", "constant"}


@dataclass
class PathsConfig:
    """Filesystem locations for datasets, tokenizer artifacts, checkpoints, and logs."""

    raw_data_dir: str = "data/raw"
    processed_data_dir: str = "data/processed"
    tokenizer_dir: str = "data/tokenizer"
    checkpoint_dir: str = "checkpoints"
    log_dir: str = "logs"


@dataclass
class TokenizerConfig:
    """Settings for the custom BPE tokenizer (trained from scratch)."""

    type: str = "bpe"
    vocab_size: int = 8000
    min_frequency: int = 2
    special_tokens: list[str] = field(default_factory=lambda: list(DEFAULT_SPECIAL_TOKENS))


@dataclass
class DataConfig:
    """Dataset splitting and batching configuration."""

    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1
    block_size: int = 256
    num_workers: int = 0


@dataclass
class ModelConfig:
    """Decoder-only Transformer architecture hyperparameters."""

    vocab_size: int = 8000
    context_length: int = 256
    n_layers: int = 6
    n_heads: int = 6
    d_model: int = 384
    dropout: float = 0.1
    bias: bool = False
    use_weight_tying: bool = True

    def validate(self) -> None:
        dimensions = (
            self.vocab_size, self.context_length, self.n_layers, self.n_heads, self.d_model
        )
        if any(value <= 0 for value in dimensions):
            raise ValueError("model dimensions and vocabulary size must be positive")
        if self.d_model % self.n_heads != 0:
            raise ValueError("d_model must be divisible by n_heads")
        if not 0 <= self.dropout < 1:
            raise ValueError("dropout must be in [0, 1)")


@dataclass
class TrainingConfig:
    """Optimizer, schedule, precision, and checkpointing settings."""

    batch_size: int = 16
    grad_accum_steps: int = 4
    max_steps: int = 10000
    learning_rate: float = 3e-4
    min_learning_rate: float = 3e-5
    weight_decay: float = 0.1
    beta1: float = 0.9
    beta2: float = 0.95
    grad_clip: float = 1.0
    warmup_steps: int = 500
    lr_schedule: str = "cosine"
    precision: str = "fp32"
    eval_interval: int = 250
    eval_steps: int = 50
    checkpoint_interval: int = 1000
    log_interval: int = 10


@dataclass
class GenerationConfig:
    """Default decoding parameters for text generation."""

    max_new_tokens: int = 128
    temperature: float = 0.8
    top_k: int = 40
    top_p: float = 0.95


@dataclass
class ProjectConfig:
    """Top-level configuration aggregating all Bhondu AI subsystems."""

    project_name: str = "bhondu-ai"
    seed: int = 42
    device: str = "auto"
    paths: PathsConfig = field(default_factory=PathsConfig)
    tokenizer: TokenizerConfig = field(default_factory=TokenizerConfig)
    data: DataConfig = field(default_factory=DataConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    training: TrainingConfig = field(default_factory=TrainingConfig)
    generation: GenerationConfig = field(default_factory=GenerationConfig)

    def validate(self) -> None:
        """Validate cross-field consistency and numeric bounds."""
        if self.device not in VALID_DEVICES:
            raise ValueError(f"Invalid device '{self.device}'. Must be one of {VALID_DEVICES}.")
        if self.model.d_model % self.model.n_heads != 0:
            raise ValueError(
                f"model.d_model ({self.model.d_model}) must be divisible by "
                f"model.n_heads ({self.model.n_heads})."
            )
        self.model.validate()
        if self.model.vocab_size != self.tokenizer.vocab_size:
            raise ValueError(
                f"model.vocab_size ({self.model.vocab_size}) must match "
                f"tokenizer.vocab_size ({self.tokenizer.vocab_size})."
            )
        if self.data.block_size > self.model.context_length:
            raise ValueError(
                f"data.block_size ({self.data.block_size}) cannot exceed "
                f"model.context_length ({self.model.context_length})."
            )
        if not (0.0 <= self.model.dropout < 1.0):
            raise ValueError(f"model.dropout ({self.model.dropout}) must be in [0.0, 1.0).")
        if not self.tokenizer.special_tokens:
            raise ValueError("tokenizer.special_tokens must be a non-empty list.")
        if len(set(self.tokenizer.special_tokens)) != len(self.tokenizer.special_tokens):
            raise ValueError("tokenizer.special_tokens must not contain duplicates.")
        for required_tok in DEFAULT_SPECIAL_TOKENS:
            if required_tok not in self.tokenizer.special_tokens:
                raise ValueError(
                    f"tokenizer.special_tokens is missing required token {required_tok!r}."
                )
        if (
            self.data.train_split <= 0.0
            or self.data.val_split < 0.0
            or self.data.test_split < 0.0
        ):
            raise ValueError(
                "data.train_split must be > 0 and val_split/test_split must be >= 0."
            )
        split_sum = self.data.train_split + self.data.val_split + self.data.test_split
        if abs(split_sum - 1.0) > 1e-6:
            raise ValueError(
                f"data.train_split + data.val_split + data.test_split must equal 1.0 "
                f"(got {split_sum:.6f})."
            )
        if self.training.precision not in VALID_PRECISIONS:
            raise ValueError(
                f"Invalid training.precision '{self.training.precision}'. "
                f"Must be one of {VALID_PRECISIONS}."
            )
        if self.training.lr_schedule not in VALID_LR_SCHEDULES:
            raise ValueError(
                f"Invalid training.lr_schedule '{self.training.lr_schedule}'. "
                f"Must be one of {VALID_LR_SCHEDULES}."
            )
        if self.training.batch_size <= 0 or self.training.grad_accum_steps <= 0:
            raise ValueError("batch_size and grad_accum_steps must be positive integers.")
        if self.generation.temperature < 0.0:
            raise ValueError("generation.temperature must be non-negative.")

    def to_dict(self) -> dict[str, Any]:
        """Convert the configuration to a plain Python dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any], validate: bool = True) -> ProjectConfig:
        """Build a ProjectConfig from a nested dictionary."""
        cfg = cls(
            project_name=data.get("project_name", "bhondu-ai"),
            seed=data.get("seed", 42),
            device=data.get("device", "auto"),
            paths=PathsConfig(**data.get("paths", {})),
            tokenizer=TokenizerConfig(**data.get("tokenizer", {})),
            data=DataConfig(**data.get("data", {})),
            model=ModelConfig(**data.get("model", {})),
            training=TrainingConfig(**data.get("training", {})),
            generation=GenerationConfig(**data.get("generation", {})),
        )
        if validate:
            cfg.validate()
        return cfg

    @classmethod
    def from_yaml(
        cls,
        config_path: str | Path,
        base_config_path: str | Path | None = None,
        validate: bool = True,
    ) -> ProjectConfig:
        """Load configuration from a YAML file, optionally layered over a base YAML."""
        if yaml is None:
            raise ImportError(
                "PyYAML is required to load YAML config files. "
                "Install it with: pip install PyYAML"
            )
        merged: dict[str, Any] = {}
        if base_config_path is not None:
            merged = _deep_merge(merged, _read_yaml(Path(base_config_path)))
        merged = _deep_merge(merged, _read_yaml(Path(config_path)))
        return cls.from_dict(merged, validate=validate)


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as handle:
        content = yaml.safe_load(handle) or {}
    if not isinstance(content, dict):
        raise ValueError(f"Expected a YAML mapping in {path}, got {type(content).__name__}.")
    return content


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result
