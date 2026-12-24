"""Unit tests for Bhondu AI's decoder-only Transformer architecture."""

from __future__ import annotations

import unittest

import torch

from bhondu_ai.config import ModelConfig, ProjectConfig
from bhondu_ai.model import BhonduTransformerLM


class TestBhonduTransformerLM(unittest.TestCase):
    def setUp(self) -> None:
        torch.manual_seed(42)
        self.config = ModelConfig(
            vocab_size=8000,
            context_length=256,
            n_layers=4,
            n_heads=4,
            d_model=128,
            dropout=0.0,
            bias=False,
            use_weight_tying=True,
        )
        self.model = BhonduTransformerLM(self.config)

    def test_benchmark_yaml_config_loads_exact_specs(self) -> None:
        cfg = ProjectConfig.from_yaml(
            "configs/model_benchmark.yaml",
            base_config_path="configs/base.yaml",
        )
        self.assertEqual(cfg.model.d_model, 128)
        self.assertEqual(cfg.model.n_layers, 4)
        self.assertEqual(cfg.model.n_heads, 4)
        self.assertEqual(cfg.model.context_length, 256)
        self.assertEqual(cfg.model.vocab_size, 8000)

    def test_forward_shapes_and_loss(self) -> None:
        input_ids = torch.randint(0, self.config.vocab_size, (2, 16))
        logits, loss = self.model(input_ids)
        self.assertEqual(tuple(logits.shape), (2, 16, self.config.vocab_size))
        self.assertIsNone(loss)

        logits_with_loss, loss = self.model(input_ids, targets=input_ids)
        self.assertEqual(tuple(logits_with_loss.shape), (2, 16, self.config.vocab_size))
        assert loss is not None
        self.assertEqual(loss.ndim, 0)
        self.assertTrue(torch.isfinite(loss))

    def test_backward_pass_produces_gradients(self) -> None:
        input_ids = torch.randint(0, self.config.vocab_size, (2, 12))
        _, loss = self.model(input_ids, targets=input_ids)
        assert loss is not None
        loss.backward()

        grad_count = sum(1 for p in self.model.parameters() if p.grad is not None)
        self.assertGreater(grad_count, 0)
        for p in self.model.parameters():
            if p.grad is not None:
                self.assertTrue(torch.isfinite(p.grad).all())

    def test_causal_mask_blocks_future_tokens(self) -> None:
        self.model.eval()
        tokens_a = torch.randint(0, self.config.vocab_size, (1, 10))
        tokens_b = tokens_a.clone()
        tokens_b[0, 5:] = (tokens_b[0, 5:] + 1) % self.config.vocab_size

        with torch.no_grad():
            logits_a, _ = self.model(tokens_a)
            logits_b, _ = self.model(tokens_b)

        # Positions 0..4 must be identical even though tokens 5..9 changed.
        self.assertTrue(torch.allclose(logits_a[0, :5], logits_b[0, :5], atol=1e-5))
        self.assertFalse(torch.allclose(logits_a[0, 5:], logits_b[0, 5:], atol=1e-5))

    def test_pad_targets_are_ignored(self) -> None:
        self.model.eval()
        input_ids = torch.randint(1, self.config.vocab_size, (1, 6))
        targets = torch.randint(1, self.config.vocab_size, (1, 6))
        padded_targets = targets.clone()
        padded_targets[0, 3:] = 0

        _, unmasked_loss = self.model(input_ids, targets=targets)
        _, masked_loss = self.model(input_ids, targets=padded_targets, pad_token_id=0)
        _, prefix_loss = self.model(input_ids[:, :3], targets=targets[:, :3])

        assert unmasked_loss is not None
        assert masked_loss is not None
        assert prefix_loss is not None
        self.assertTrue(torch.allclose(masked_loss, prefix_loss, atol=1e-6))

    def test_weight_tying_and_parameter_count(self) -> None:
        self.assertIs(self.model.lm_head.weight, self.model.token_embedding.weight)
        total = self.model.count_parameters(non_embedding=False)
        non_embed = self.model.count_parameters(non_embedding=True)
        self.assertGreater(total, non_embed)
        self.assertEqual(total - non_embed, self.config.context_length * self.config.d_model)

    def test_context_length_guard_raises(self) -> None:
        too_long = torch.randint(0, self.config.vocab_size, (1, self.config.context_length + 1))
        with self.assertRaises(ValueError):
            self.model(too_long)


if __name__ == "__main__":
    unittest.main()
