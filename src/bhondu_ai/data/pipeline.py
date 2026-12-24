"""Reusable dataset preparation pipeline for Bhondu AI.

Handles raw text loading, normalization, empty/invalid filtering, exact
deduplication, deterministic train/validation splitting, statistics reporting,
and saving/loading processed splits without modifying raw source files.
"""

from __future__ import annotations

import json
import random
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from bhondu_ai.config import DataConfig, ProjectConfig

# Delimiter used to store multi-line records losslessly inside plain text splits
# while keeping human-readable line-oriented output.
RECORD_SEPARATOR = "\n\n"


@dataclass
class DatasetStats:
    """Summary statistics produced by a dataset preparation run."""

    source_path: str
    raw_count: int
    filtered_empty_count: int
    filtered_invalid_count: int
    duplicate_count: int
    kept_count: int
    train_count: int
    val_count: int
    total_chars: int
    train_chars: int
    val_chars: int
    train_split: float
    val_split: float
    seed: int
    min_length: int

    def to_dict(self) -> dict[str, Any]:
        """Convert statistics to a JSON-serializable dictionary."""
        return asdict(self)

    def format_report(self) -> str:
        """Render a concise human-readable statistics report."""
        lines = [
            "=== Bhondu AI Dataset Preparation Report ===",
            f"Source:           {self.source_path}",
            f"Raw records:      {self.raw_count}",
            f"Filtered (empty): {self.filtered_empty_count}",
            f"Filtered (inv.):  {self.filtered_invalid_count}",
            f"Duplicates:       {self.duplicate_count}",
            f"Kept records:     {self.kept_count}",
            f"Train records:    {self.train_count} ({self.train_chars:,} chars)",
            f"Val records:      {self.val_count} ({self.val_chars:,} chars)",
            f"Split ratio:      {self.train_split:.2f} / {self.val_split:.2f}",
            f"Random seed:      {self.seed}",
            f"Min length:       {self.min_length}",
        ]
        return "\n".join(lines)


def load_raw_texts(source_path: str | Path, encoding: str = "utf-8") -> list[str]:
    """Load raw text records line-by-line from a file or directory of ``.txt`` files.

    Original files are opened read-only and never modified.
    """
    path = Path(source_path)
    if not path.exists():
        raise FileNotFoundError(f"Raw dataset path does not exist: {path}")

    if path.is_file():
        files = [path]
    else:
        files = sorted(p for p in path.rglob("*.txt") if p.is_file())
        if not files:
            raise FileNotFoundError(f"No .txt files found under directory: {path}")

    records: list[str] = []
    for file_path in files:
        with file_path.open("r", encoding=encoding, errors="replace") as handle:
            for line in handle:
                records.append(line)
    return records


def normalize_text(text: str) -> str:
    """Normalize a single text record consistently.

    Operations:
    - Convert ``\\r\\n`` and ``\\r`` line endings to ``\\n``.
    - Apply Unicode NFC normalization (safe for English and Devanagari/Hindi).
    - Strip NUL bytes and non-printable control characters (preserving ``\\n`` and ``\\t``).
    - Strip leading/trailing whitespace.
    """
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = unicodedata.normalize("NFC", normalized)

    cleaned_chars: list[str] = []
    for ch in normalized:
        if ch in ("\n", "\t"):
            cleaned_chars.append(ch)
        elif ch == "\x00" or unicodedata.category(ch) == "Cc":
            continue
        else:
            cleaned_chars.append(ch)

    return "".join(cleaned_chars).strip()


def filter_texts(
    raw_texts: Iterable[str],
    min_length: int = 1,
) -> tuple[list[str], int, int]:
    """Normalize and filter out empty and invalid records.

    Returns ``(valid_texts, filtered_empty_count, filtered_invalid_count)``.
    A record is considered invalid if, after normalization, it is shorter than
    ``min_length`` or contains no alphanumeric/letter/number characters.
    """
    if min_length < 1:
        raise ValueError(f"min_length must be >= 1, got {min_length}.")

    valid: list[str] = []
    empty_count = 0
    invalid_count = 0

    for text in raw_texts:
        if not isinstance(text, str):
            invalid_count += 1
            continue
        cleaned = normalize_text(text)
        if not cleaned:
            empty_count += 1
            continue
        if len(cleaned) < min_length or not any(
            unicodedata.category(ch)[0] in ("L", "N") for ch in cleaned
        ):
            invalid_count += 1
            continue
        valid.append(cleaned)

    return valid, empty_count, invalid_count


def deduplicate_exact(texts: Iterable[str]) -> tuple[list[str], int]:
    """Remove exact duplicate strings while preserving deterministic order.

    Returns ``(unique_texts, duplicate_count)``.
    """
    seen: set[str] = set()
    unique: list[str] = []
    duplicates = 0

    for text in texts:
        if text in seen:
            duplicates += 1
        else:
            seen.add(text)
            unique.append(text)

    return unique, duplicates


def split_train_val(
    texts: Sequence[str],
    train_split: float = 0.9,
    seed: int = 42,
) -> tuple[list[str], list[str]]:
    """Deterministically shuffle and split records into train and validation sets."""
    if not (0.0 < train_split < 1.0):
        raise ValueError(f"train_split must be strictly between 0 and 1, got {train_split}.")

    items = list(texts)
    if len(items) == 0:
        return [], []

    rng = random.Random(seed)
    rng.shuffle(items)

    if len(items) == 1:
        return items, []

    split_idx = int(len(items) * train_split)
    split_idx = max(1, min(split_idx, len(items) - 1))
    return items[:split_idx], items[split_idx:]


def save_processed_dataset(
    train_texts: Sequence[str],
    val_texts: Sequence[str],
    stats: DatasetStats,
    output_dir: str | Path,
) -> dict[str, Path]:
    """Save train split, validation split, and metadata JSON under ``output_dir``."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    train_path = out / "train.jsonl"
    val_path = out / "val.jsonl"
    metadata_path = out / "metadata.json"

    for split_path, records in ((train_path, train_texts), (val_path, val_texts)):
        with split_path.open("w", encoding="utf-8", newline="\n") as handle:
            for record in records:
                handle.write(json.dumps({"text": record}, ensure_ascii=False) + "\n")

    with metadata_path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(stats.to_dict(), handle, ensure_ascii=False, indent=2)

    return {
        "train": train_path,
        "val": val_path,
        "metadata": metadata_path,
    }


def load_processed_dataset(
    processed_dir: str | Path,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Load saved ``train.jsonl``, ``val.jsonl``, and ``metadata.json``."""
    base = Path(processed_dir)
    train_path = base / "train.jsonl"
    val_path = base / "val.jsonl"
    metadata_path = base / "metadata.json"

    for path in (train_path, val_path, metadata_path):
        if not path.is_file():
            raise FileNotFoundError(f"Missing processed dataset file: {path}")

    def _read_jsonl(path: Path) -> list[str]:
        rows: list[str] = []
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line)["text"])
        return rows

    train_texts = _read_jsonl(train_path)
    val_texts = _read_jsonl(val_path)
    with metadata_path.open("r", encoding="utf-8") as handle:
        metadata = json.load(handle)

    return train_texts, val_texts, metadata


class DatasetPreparationPipeline:
    """Orchestrates loading, cleaning, deduplication, splitting, and saving."""

    def __init__(
        self,
        data_config: DataConfig | None = None,
        seed: int = 42,
        min_length: int = 1,
    ) -> None:
        cfg = data_config or DataConfig()
        if abs((cfg.train_split + cfg.val_split) - 1.0) > 1e-6:
            raise ValueError("data_config.train_split + data_config.val_split must equal 1.0.")
        self.train_split: float = cfg.train_split
        self.val_split: float = cfg.val_split
        self.seed: int = seed
        self.min_length: int = min_length

    @classmethod
    def from_project_config(
        cls,
        project_config: ProjectConfig,
        min_length: int = 1,
    ) -> DatasetPreparationPipeline:
        """Construct a pipeline using an existing ``ProjectConfig``."""
        return cls(
            data_config=project_config.data,
            seed=project_config.seed,
            min_length=min_length,
        )

    def run(
        self,
        source_path: str | Path,
        output_dir: str | Path | None = None,
    ) -> tuple[list[str], list[str], DatasetStats, dict[str, Path] | None]:
        """Run the full pipeline on ``source_path``.

        If ``output_dir`` is provided, writes processed files there and returns
        their paths; otherwise returns ``None`` for the saved paths.
        """
        raw_texts = load_raw_texts(source_path)
        filtered, empty_count, invalid_count = filter_texts(raw_texts, min_length=self.min_length)
        unique_texts, duplicate_count = deduplicate_exact(filtered)
        train_texts, val_texts = split_train_val(
            unique_texts,
            train_split=self.train_split,
            seed=self.seed,
        )

        train_chars = sum(len(t) for t in train_texts)
        val_chars = sum(len(t) for t in val_texts)
        stats = DatasetStats(
            source_path=str(source_path),
            raw_count=len(raw_texts),
            filtered_empty_count=empty_count,
            filtered_invalid_count=invalid_count,
            duplicate_count=duplicate_count,
            kept_count=len(unique_texts),
            train_count=len(train_texts),
            val_count=len(val_texts),
            total_chars=train_chars + val_chars,
            train_chars=train_chars,
            val_chars=val_chars,
            train_split=self.train_split,
            val_split=self.val_split,
            seed=self.seed,
            min_length=self.min_length,
        )

        saved_paths: dict[str, Path] | None = None
        if output_dir is not None:
            saved_paths = save_processed_dataset(train_texts, val_texts, stats, output_dir)

        return train_texts, val_texts, stats, saved_paths
