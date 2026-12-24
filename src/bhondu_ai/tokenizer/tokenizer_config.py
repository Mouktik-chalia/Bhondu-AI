"""Configuration for Bhondu AI's custom byte-level BPE tokenizer."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

# Canonical special tokens shared across tokenizer, model config, and generation.
DEFAULT_SPECIAL_TOKENS: tuple[str, ...] = (
    "<|pad|>",
    "<|unk|>",
    "<|bos|>",
    "<|eos|>",
)

# Optional conversational tokens reserved for future SFT tokenizer retraining.
CONVERSATIONAL_SPECIAL_TOKENS: tuple[str, ...] = (
    "<|user|>",
    "<|assistant|>",
)


@dataclass
class BPETokenizerConfig:
    """Configuration dataclass for training and running the BPE tokenizer.

    Attributes:
        vocab_size: Target total vocabulary size (256 byte tokens + special tokens
            + learned merge tokens). Initial default for Bhondu AI is 8,000.
        min_frequency: Minimum pair occurrence count required to perform a merge.
        special_tokens: Ordered list of reserved special token strings. Must include
            PAD, UNK, BOS, and EOS tokens.
        seed: Random seed recorded for reproducibility (used if corpus sampling or
            shuffling is enabled in future dataset pipelines).
        pad_token: String representation of the padding token.
        unk_token: String representation of the unknown token.
        bos_token: String representation of the beginning-of-sequence token.
        eos_token: String representation of the end-of-sequence token.
    """

    vocab_size: int = 8000
    min_frequency: int = 2
    special_tokens: list[str] = field(default_factory=lambda: list(DEFAULT_SPECIAL_TOKENS))
    seed: int = 42
    pad_token: str = "<|pad|>"
    unk_token: str = "<|unk|>"
    bos_token: str = "<|bos|>"
    eos_token: str = "<|eos|>"

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate configuration invariants."""
        if not isinstance(self.special_tokens, list) or len(self.special_tokens) == 0:
            raise ValueError("special_tokens must be a non-empty list of strings.")
        if len(set(self.special_tokens)) != len(self.special_tokens):
            raise ValueError("special_tokens must not contain duplicates.")

        for name, tok in (
            ("pad_token", self.pad_token),
            ("unk_token", self.unk_token),
            ("bos_token", self.bos_token),
            ("eos_token", self.eos_token),
        ):
            if tok not in self.special_tokens:
                raise ValueError(f"{name} ({tok!r}) must be present in special_tokens.")

        base_size = 256 + len(self.special_tokens)
        if self.vocab_size < base_size:
            raise ValueError(
                f"vocab_size ({self.vocab_size}) must be at least {base_size} "
                f"(256 raw byte tokens + {len(self.special_tokens)} special tokens)."
            )
        if self.min_frequency < 1:
            raise ValueError(f"min_frequency ({self.min_frequency}) must be >= 1.")

    @property
    def num_merges_target(self) -> int:
        """Maximum number of BPE merges to learn."""
        return self.vocab_size - (256 + len(self.special_tokens))

    def to_dict(self) -> dict[str, Any]:
        """Serialize configuration to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BPETokenizerConfig:
        """Reconstruct a configuration from a dictionary."""
        return cls(**data)
