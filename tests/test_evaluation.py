"""Unit tests for Bhondu AI's Phase 7 evaluation module."""

from __future__ import annotations

import math
import unittest

import torch
from torch.utils.data import DataLoader, TensorDataset

from bhondu_ai.config import ModelConfig
from bhondu_ai.evaluation import compute_perplexity, evaluate_model
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.training import TokenSequenceDataset


class TestEvaluation(unittest.TestCase):
    def test_compute_perplexity_values_and_errors(self) -> None:
        self.assertAlmostEqual(compute_perplexity(0.0), 1.0, places=7)
        self.assertAlmostEqual(compute_perplexity(math.log(5.0)), 5.0, places=6)
        self.assertTrue(math.isinf(compute_perplexity(1000.0)))
        self.assertTrue(math.isinf(compute_perplexity(float("inf"))))

        with self.assertRaises(ValueError):
            compute_perplexity(-0.1)
        with self.assertRaises(ValueError):
            compute_perplexity(float("nan"))
        with self.assertRaises(TypeError):
            compute_perplexity(True)  # type: ignore[arg-type]

    def test_evaluate_model_without_gradients_and_restores_mode(self) -> None:
        cfg = ModelConfig(
            vocab_size=64,
            context_length=16,
            n_layers=2,
            n_heads=2,
            d_model=32,
            dropout=0.1,
        )
        model = BhonduTransformerLM(cfg)
        model.train()

        tokens = torch.randint(0, 64, (120,))
        ds = TokenSequenceDataset(tokens, seq_len=16, max_context_length=16, vocab_size=64)
        loader = DataLoader(ds, batch_size=3, shuffle=False)

        result = evaluate_model(model, loader, device="cpu")
        self.assertGreater(result.loss, 0.0)
        self.assertTrue(math.isfinite(result.loss))
        self.assertAlmostEqual(result.perplexity, math.exp(result.loss), places=5)
        self.assertEqual(result.num_batches, len(loader))
        self.assertEqual(result.num_tokens, len(ds) * 16)
        self.assertEqual(result.device, "cpu")
        self.assertTrue(model.training)
        for p in model.parameters():
            self.assertIsNone(p.grad)

    def test_evaluate_model_respects_max_batches(self) -> None:
        cfg = ModelConfig(
            vocab_size=32,
            context_length=8,
            n_layers=1,
            n_heads=2,
            d_model=16,
            dropout=0.0,
        )
        model = BhonduTransformerLM(cfg)
        tokens = torch.randint(0, 32, (80,))
        ds = TokenSequenceDataset(tokens, seq_len=8, max_context_length=8, vocab_size=32)
        loader = DataLoader(ds, batch_size=2, shuffle=False)

        result = evaluate_model(model, loader, device="cpu", max_batches=2)
        self.assertEqual(result.num_batches, 2)
        self.assertEqual(result.num_tokens, 2 * 2 * 8)

    def test_evaluate_model_empty_and_invalid_inputs_raise(self) -> None:
        cfg = ModelConfig(
            vocab_size=32,
            context_length=8,
            n_layers=1,
            n_heads=2,
            d_model=16,
        )
        model = BhonduTransformerLM(cfg)
        empty_ds = TensorDataset(
            torch.empty((0, 8), dtype=torch.long),
            torch.empty((0, 8), dtype=torch.long),
        )
        empty_loader = DataLoader(empty_ds, batch_size=2)

        with self.assertRaises(ValueError):
            evaluate_model(model, empty_loader, device="cpu")
        with self.assertRaises(ValueError):
            evaluate_model(model, empty_loader, device="cpu", max_batches=0)

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA GPU not available on this machine")
    def test_evaluate_model_cuda(self) -> None:
        cfg = ModelConfig(
            vocab_size=32,
            context_length=8,
            n_layers=1,
            n_heads=2,
            d_model=16,
            dropout=0.0,
        )
        model = BhonduTransformerLM(cfg)
        tokens = torch.randint(0, 32, (40,))
        ds = TokenSequenceDataset(tokens, seq_len=8, max_context_length=8, vocab_size=32)
        loader = DataLoader(ds, batch_size=2, shuffle=False)
        result = evaluate_model(model, loader, device="cuda")
        self.assertTrue(result.device.startswith("cuda"))
        self.assertTrue(math.isfinite(result.perplexity))


if __name__ == "__main__":
    unittest.main()
