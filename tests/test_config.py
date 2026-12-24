"""Unit tests for the Bhondu AI configuration system."""

from __future__ import annotations

import unittest
from pathlib import Path

from bhondu_ai.config import ProjectConfig
from bhondu_ai.tokenizer.tokenizer_config import DEFAULT_SPECIAL_TOKENS


class TestProjectConfig(unittest.TestCase):
    def test_defaults_are_valid(self) -> None:
        cfg = ProjectConfig()
        cfg.validate()
        self.assertEqual(cfg.project_name, "bhondu-ai")
        self.assertEqual(cfg.model.d_model % cfg.model.n_heads, 0)
        self.assertEqual(cfg.model.vocab_size, 8000)
        self.assertEqual(cfg.tokenizer.vocab_size, 8000)
        self.assertEqual(tuple(cfg.tokenizer.special_tokens), DEFAULT_SPECIAL_TOKENS)
        self.assertAlmostEqual(
            cfg.data.train_split + cfg.data.val_split + cfg.data.test_split,
            1.0,
        )

    def test_all_yaml_presets_align_vocab_and_special_tokens(self) -> None:
        base = Path("configs/base.yaml")
        base_cfg = ProjectConfig.from_yaml(base)
        self.assertEqual(base_cfg.model.vocab_size, 8000)
        self.assertEqual(tuple(base_cfg.tokenizer.special_tokens), DEFAULT_SPECIAL_TOKENS)
        for preset in (
            "configs/model_small.yaml",
            "configs/model_benchmark.yaml",
            "configs/train_colab.yaml",
        ):
            cfg = ProjectConfig.from_yaml(preset, base_config_path=base)
            self.assertEqual(cfg.model.vocab_size, 8000)
            self.assertEqual(cfg.tokenizer.vocab_size, 8000)
            self.assertEqual(tuple(cfg.tokenizer.special_tokens), DEFAULT_SPECIAL_TOKENS)

    def test_special_token_and_split_validation(self) -> None:
        dup_cfg = ProjectConfig()
        dup_cfg.tokenizer.special_tokens = ["<|pad|>", "<|pad|>", "<|unk|>", "<|bos|>", "<|eos|>"]
        with self.assertRaises(ValueError):
            dup_cfg.validate()

        missing_cfg = ProjectConfig()
        missing_cfg.tokenizer.special_tokens = ["<|pad|>", "<|unk|>", "<|bos|>"]
        with self.assertRaises(ValueError):
            missing_cfg.validate()

        bad_split_cfg = ProjectConfig()
        bad_split_cfg.data.test_split = 0.5
        with self.assertRaises(ValueError):
            bad_split_cfg.validate()

    def test_from_dict_merges_sections(self) -> None:
        cfg = ProjectConfig.from_dict(
            {
                "seed": 123,
                "tokenizer": {"vocab_size": 4096},
                "model": {"vocab_size": 4096, "d_model": 128, "n_heads": 4, "context_length": 128},
                "data": {"block_size": 128},
            }
        )
        self.assertEqual(cfg.seed, 123)
        self.assertEqual(cfg.model.vocab_size, 4096)
        self.assertEqual(cfg.data.block_size, 128)

    def test_invalid_head_division_raises(self) -> None:
        cfg = ProjectConfig()
        cfg.model.d_model = 100
        cfg.model.n_heads = 3
        with self.assertRaises(ValueError):
            cfg.validate()

    def test_vocab_mismatch_raises(self) -> None:
        cfg = ProjectConfig()
        cfg.model.vocab_size = 4096
        cfg.tokenizer.vocab_size = 8192
        with self.assertRaises(ValueError):
            cfg.validate()


if __name__ == "__main__":
    unittest.main()
