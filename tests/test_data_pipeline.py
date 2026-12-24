"""Unit tests for Bhondu AI's dataset preparation pipeline."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from bhondu_ai.config import DataConfig, ProjectConfig
from bhondu_ai.data.pipeline import (
    DatasetPreparationPipeline,
    deduplicate_exact,
    filter_texts,
    load_processed_dataset,
    load_raw_texts,
    load_three_way_dataset,
    normalize_text,
    split_train_val,
    split_train_val_test,
)

SAMPLE_CORPUS_PATH = Path(__file__).resolve().parent / "data" / "sample_corpus.txt"


class TestDatasetPipeline(unittest.TestCase):
    def test_load_raw_texts_from_file_and_dir(self) -> None:
        lines = load_raw_texts(SAMPLE_CORPUS_PATH)
        self.assertGreater(len(lines), 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            (tmp / "a.txt").write_text("alpha\nbeta\n", encoding="utf-8")
            (tmp / "b.txt").write_text("gamma\n", encoding="utf-8")
            loaded = load_raw_texts(tmp)
            self.assertEqual(loaded, ["alpha\n", "beta\n", "gamma\n"])

        with self.assertRaises(FileNotFoundError):
            load_raw_texts(Path("does_not_exist_12345.txt"))

    def test_normalize_and_filter_empty_and_invalid_texts(self) -> None:
        self.assertEqual(normalize_text("  hello\r\nworld\x00  "), "hello\nworld")

        raw = [
            "Valid English sentence.",
            "",
            "   \t\n  ",
            "!!! ??? ...",
            "\x00\x01\x02",
            "नमस्ते दुनिया!",
            "ab",
        ]
        valid, empty_count, invalid_count = filter_texts(raw, min_length=3)
        self.assertEqual(valid, ["Valid English sentence.", "नमस्ते दुनिया!"])
        self.assertEqual(empty_count, 3)  # "", "   \t\n  ", "\x00\x01\x02" -> empty after strip
        self.assertEqual(invalid_count, 2)  # "!!! ??? ..." and "ab"

    def test_deduplicate_exact_preserves_order(self) -> None:
        items = ["first", "second", "first", "third", "second", "second"]
        unique, dup_count = deduplicate_exact(items)
        self.assertEqual(unique, ["first", "second", "third"])
        self.assertEqual(dup_count, 3)

    def test_train_val_split_ratio_and_reproducibility(self) -> None:
        items = [f"sentence {i}" for i in range(100)]
        train_a, val_a = split_train_val(items, train_split=0.9, seed=42)
        train_b, val_b = split_train_val(items, train_split=0.9, seed=42)
        train_c, val_c = split_train_val(items, train_split=0.9, seed=99)

        self.assertEqual(len(train_a), 90)
        self.assertEqual(len(val_a), 10)
        self.assertEqual(set(train_a) | set(val_a), set(items))
        self.assertEqual(set(train_a) & set(val_a), set())
        self.assertEqual(train_a, train_b)
        self.assertEqual(val_a, val_b)
        self.assertNotEqual(train_a, train_c)

    def test_pipeline_save_and_load_processed_data(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir) / "processed"
            cfg = ProjectConfig(
                seed=42,
                data=DataConfig(train_split=0.9, val_split=0.1, test_split=0.0),
            )
            pipeline = DatasetPreparationPipeline.from_project_config(cfg)
            train, val, stats, saved = pipeline.run(SAMPLE_CORPUS_PATH, output_dir=out_dir)

            self.assertIsNotNone(saved)
            assert saved is not None
            for path in saved.values():
                self.assertTrue(path.is_file())

            loaded_train, loaded_val, metadata = load_processed_dataset(out_dir)
            self.assertEqual(loaded_train, train)
            self.assertEqual(loaded_val, val)
            self.assertEqual(metadata["seed"], 42)
            self.assertEqual(metadata["kept_count"], stats.kept_count)
            self.assertEqual(stats.train_count + stats.val_count, stats.kept_count)

    def test_three_way_split_ratios_no_overlap_and_hindi_preservation(self) -> None:
        items = [f"वाक्य संख्या {i} sample text" for i in range(100)]
        train_a, val_a, test_a = split_train_val_test(
            items,
            train_split=0.8,
            val_split=0.1,
            test_split=0.1,
            seed=42,
        )
        train_b, val_b, test_b = split_train_val_test(
            items,
            train_split=0.8,
            val_split=0.1,
            test_split=0.1,
            seed=42,
        )
        self.assertEqual(len(train_a), 80)
        self.assertEqual(len(val_a), 10)
        self.assertEqual(len(test_a), 10)
        self.assertEqual(train_a, train_b)
        self.assertEqual(val_a, val_b)
        self.assertEqual(test_a, test_b)
        self.assertEqual(set(train_a) & set(val_a), set())
        self.assertEqual(set(train_a) & set(test_a), set())
        self.assertEqual(set(val_a) & set(test_a), set())
        self.assertEqual(set(train_a) | set(val_a) | set(test_a), set(items))

        with self.assertRaises(ValueError):
            split_train_val_test([], 0.8, 0.1, 0.1)
        with self.assertRaises(ValueError):
            split_train_val_test(["only one", "only two"], 0.8, 0.1, 0.1)
        with self.assertRaises(ValueError):
            split_train_val_test(items, 0.8, 0.2, 0.1)

    def test_pipeline_exports_three_way_splits_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            raw_file = Path(tmpdir) / "corpus.txt"
            out_dir = Path(tmpdir) / "out"
            raw_lines = [f"यह परीक्षण पंक्ति {i} hai" for i in range(20)]
            raw_lines.append(raw_lines[0])  # exact duplicate must be removed before split
            raw_file.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")

            pipeline = DatasetPreparationPipeline(seed=7)
            train, val, test, stats, saved = pipeline.run_splits(raw_file, output_dir=out_dir)
            self.assertIsNotNone(saved)
            assert saved is not None
            self.assertTrue(saved["train"].is_file())
            self.assertTrue(saved["val"].is_file())
            self.assertTrue(saved["test"].is_file())
            self.assertEqual(stats.duplicate_count, 1)
            self.assertEqual(stats.train_count + stats.val_count + stats.test_count, 20)

            lt, lv, ltest, meta = load_three_way_dataset(out_dir)
            self.assertEqual(lt, train)
            self.assertEqual(lv, val)
            self.assertEqual(ltest, test)
            self.assertEqual(meta["test_count"], len(test))
            self.assertAlmostEqual(meta["test_split"], 0.1)

    def test_pipeline_end_to_end_reproducible_with_duplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            raw_file = Path(tmpdir) / "raw.txt"
            raw_file.write_text(
                "\n".join(
                    [
                        "line one",
                        "   ",
                        "line one",
                        "line two",
                        "line three",
                        "line four",
                        "!!!",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            pipeline = DatasetPreparationPipeline(seed=42)
            t1, v1, s1, _ = pipeline.run(raw_file)
            t2, v2, s2, _ = pipeline.run(raw_file)

            self.assertEqual(s1.raw_count, 7)
            self.assertEqual(s1.filtered_empty_count, 1)
            self.assertEqual(s1.filtered_invalid_count, 1)
            self.assertEqual(s1.duplicate_count, 1)
            self.assertEqual(s1.kept_count, 4)
            self.assertEqual(t1, t2)
            self.assertEqual(v1, v2)
            self.assertEqual(s1.to_dict(), s2.to_dict())


if __name__ == "__main__":
    unittest.main()
