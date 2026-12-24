"""Regression tests verifying Phase 36 checkpoint, causal mask, and tokenizer integrity."""

from __future__ import annotations

import unittest
from pathlib import Path

import torch

from bhondu_ai.generation import load_model_for_inference
from bhondu_ai.tokenizer import BPETokenizer


class TestPhase36Audit(unittest.TestCase):
    def test_smoke_checkpoint_weights_finite_and_dims_match_tokenizer(self) -> None:
        ckpt_path = Path("experiments/local_smoke_chat/checkpoint.pt")
        tok_path = Path("data/tokenizer")
        if not ckpt_path.is_file() or not tok_path.is_dir():
            self.skipTest("Smoke checkpoint or tokenizer not present.")

        tok = BPETokenizer.load(tok_path)
        model, pcfg, meta = load_model_for_inference(ckpt_path, device="cpu", tokenizer=tok)

        self.assertEqual(meta["step"], 150)
        self.assertEqual(pcfg.model.vocab_size, tok.get_vocab_size())
        self.assertEqual(tok.eos_token_id, 259)
        self.assertEqual(tok.pad_token_id, 256)
        self.assertEqual(tok.unk_token_id, 257)
        self.assertEqual(tok.bos_token_id, 258)

        for name, param in model.named_parameters():
            self.assertTrue(torch.isfinite(param).all(), f"Non-finite parameter: {name}")

        sd = model.state_dict()
        self.assertEqual(tuple(sd["token_embedding.weight"].shape), (501, 128))
        self.assertEqual(tuple(sd["lm_head.weight"].shape), (501, 128))

    def test_causal_mask_prevents_future_token_leakage(self) -> None:
        ckpt_path = Path("experiments/local_smoke_chat/checkpoint.pt")
        tok_path = Path("data/tokenizer")
        if not ckpt_path.is_file() or not tok_path.is_dir():
            self.skipTest("Smoke checkpoint or tokenizer not present.")

        tok = BPETokenizer.load(tok_path)
        model, _, _ = load_model_for_inference(ckpt_path, device="cpu", tokenizer=tok)
        x1 = torch.tensor([[10, 20, 30, 40, 50]])
        x2 = torch.tensor([[10, 20, 30, 40, 99]])
        with torch.inference_mode():
            l1 = model(x1)
            l2 = model(x2)
            l1 = l1[0] if isinstance(l1, tuple) else l1
            l2 = l2[0] if isinstance(l2, tuple) else l2

        self.assertEqual(float((l1[0, :4] - l2[0, :4]).abs().max()), 0.0)
        self.assertGreater(float((l1[0, 4] - l2[0, 4]).abs().max()), 0.0)


if __name__ == "__main__":
    unittest.main()
