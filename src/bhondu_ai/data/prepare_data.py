"""CLI entrypoint for preparing raw text data into train/val splits.

Example usage:
    python -m bhondu_ai.data.prepare_data ^
        --input tests/data/sample_corpus.txt ^
        --output data/processed/sample_test ^
        --config configs/base.yaml
"""

from __future__ import annotations

import argparse
from pathlib import Path

from bhondu_ai.config import ProjectConfig
from bhondu_ai.data.pipeline import DatasetPreparationPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Bhondu AI's dataset preparation pipeline on local text files."
    )
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to a raw UTF-8 .txt file or directory of .txt files.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output directory for processed splits (defaults to config paths.processed_data_dir).",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/base.yaml"),
        help="Path to project YAML config file (default: configs/base.yaml).",
    )
    parser.add_argument(
        "--min-length",
        type=int,
        default=1,
        help="Minimum normalized character length to keep a record (default: 1).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    project_config = ProjectConfig.from_yaml(args.config)
    output_dir = args.output or Path(project_config.paths.processed_data_dir)

    pipeline = DatasetPreparationPipeline.from_project_config(
        project_config,
        min_length=args.min_length,
    )
    _, _, stats, saved_paths = pipeline.run(source_path=args.input, output_dir=output_dir)

    print(stats.format_report())
    if saved_paths:
        print("\nSaved files:")
        for label, path in saved_paths.items():
            print(f"  {label}: {path}")


if __name__ == "__main__":
    main()
