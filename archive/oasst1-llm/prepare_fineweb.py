"""Extract a clean, high-score English subset from local FineWeb-Edu parquet shards."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pyarrow.parquet as pq

DEFAULT_SHARD_DIR = Path(r"c:\Users\Mouktik\Desktop\LLM\data 1\external\english_corpus\fineweb_edu_10bt\sample\10BT")
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "data"


def extract_fineweb(
    shard_dir: Path,
    out_dir: Path,
    train_mb: float = 50.0,
    val_mb: float = 2.0,
    min_score: int = 3,
    min_chars: int = 200,
    max_chars: int = 8000,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    shards = sorted(shard_dir.glob("*.parquet"))
    if not shards:
        raise FileNotFoundError(f"No .parquet shards found in {shard_dir}")

    target_train = int(train_mb * 1024 * 1024)
    target_val = int(val_mb * 1024 * 1024)

    train_path = out_dir / "pretrain_train.txt"
    val_path = out_dir / "pretrain_val.txt"

    train_bytes = 0
    val_bytes = 0
    train_docs = 0
    val_docs = 0
    scanned = 0

    with val_path.open("w", encoding="utf-8") as fv, train_path.open("w", encoding="utf-8") as ft:
        for shard in shards:
            pf = pq.ParquetFile(shard)
            for rg_idx in range(pf.num_row_groups):
                table = pf.read_row_group(rg_idx, columns=["text", "int_score"])
                texts = table.column("text").to_pylist()
                scores = table.column("int_score").to_pylist()
                for text, score in zip(texts, scores):
                    scanned += 1
                    if score is not None and score < min_score:
                        continue
                    if not isinstance(text, str):
                        continue
                    text = text.strip()
                    if len(text) < min_chars or len(text) > max_chars:
                        continue
                    chunk = text + "\n<|eos|>\n"
                    chunk_bytes = len(chunk.encode("utf-8"))
                    if val_bytes < target_val:
                        fv.write(chunk)
                        val_bytes += chunk_bytes
                        val_docs += 1
                    elif train_bytes < target_train:
                        ft.write(chunk)
                        train_bytes += chunk_bytes
                        train_docs += 1
                    else:
                        break
                if train_bytes >= target_train and val_bytes >= target_val:
                    break
            if train_bytes >= target_train and val_bytes >= target_val:
                break

    stats = {
        "source": str(shard_dir),
        "num_shards_available": len(shards),
        "min_score": min_score,
        "scanned_rows": scanned,
        "train_docs": train_docs,
        "val_docs": val_docs,
        "train_mb": round(train_bytes / (1024 * 1024), 2),
        "val_mb": round(val_bytes / (1024 * 1024), 2),
    }
    (out_dir / "pretrain_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))
    print(f"Saved: {train_path} and {val_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract high-quality FineWeb-Edu text for local pretraining.")
    parser.add_argument("--shard-dir", type=Path, default=DEFAULT_SHARD_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--train-mb", type=float, default=50.0)
    parser.add_argument("--val-mb", type=float, default=2.0)
    parser.add_argument("--min-score", type=int, default=3)
    args = parser.parse_args()
    extract_fineweb(args.shard_dir, args.out_dir, train_mb=args.train_mb, val_mb=args.val_mb, min_score=args.min_score)


if __name__ == "__main__":
    main()
