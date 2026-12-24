"""Unit tests for the Bhondu AI configuration system."""

from __future__ import annotations

import unittest

from bhondu_ai.config import ProjectConfig


class TestProjectConfig(unittest.TestCase):
    def test_defaults_are_valid(self) -> None:
        cfg = ProjectConfig()
        cfg.validate()
        self.assertEqual(cfg.project_name, "bhondu-ai")
        self.assertEqual(cfg.model.d_model % cfg.model.n_heads, 0)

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
