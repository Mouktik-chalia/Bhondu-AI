"""Unit tests for Bhondu AI's Phase 7 text generation and checkpoint inference."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import torch

from bhondu_ai.config import DataConfig, ModelConfig, ProjectConfig, TokenizerConfig
from bhondu_ai.generation import (
    apply_top_k_filtering,
    apply_top_p_filtering,
    generate_text,
    generate_tokens,
    load_model_for_inference,
    sample_next_token,
    validate_generation_params,
)
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.tokenizer import BPETokenizer
from bhondu_ai.tokenizer.tokenizer_config import BPETokenizerConfig
from bhondu_ai.training import save_checkpoint


class _FixedTokenModel(torch.nn.Module):
    """Tiny helper model returning deterministic logits for a target token ID."""

    def __init__(self, vocab_size: int, context_length: int, target_token: int) -> None:
        super().__init__()
        self.config = ModelConfig(
            vocab_size=vocab_size,
            context_length=context_length,
            n_layers=1,
            n_heads=1,
            d_model=8,
        )
        self.target_token = target_token
        self.seen_lengths: list[int] = []
        # Dummy parameter so device inference works normally.
        self.dummy = torch.nn.Parameter(torch.zeros(1))

    def forward(self, input_ids: torch.Tensor) -> tuple[torch.Tensor, None]:
        batch_size, seq_len = input_ids.shape
        self.seen_lengths.append(seq_len)
        logits = torch.full(
            (batch_size, seq_len, self.config.vocab_size),
            -10.0,
            device=input_ids.device,
        )
        logits[:, :, self.target_token] = 10.0
        return logits, None


def _tiny_project_config(vocab_size: int = 320, context_length: int = 16) -> ProjectConfig:
    return ProjectConfig(
        seed=7,
        device="cpu",
        tokenizer=TokenizerConfig(vocab_size=vocab_size),
        data=DataConfig(block_size=context_length),
        model=ModelConfig(
            vocab_size=vocab_size,
            context_length=context_length,
            n_layers=2,
            n_heads=2,
            d_model=32,
            dropout=0.1,
            bias=False,
            use_weight_tying=True,
        ),
    )


def _tiny_tokenizer() -> BPETokenizer:
    cfg = BPETokenizerConfig(vocab_size=270, min_frequency=1)
    tok = BPETokenizer(config=cfg)
    tok.train(["hello world", "bhondu ai builds transformers"])
    return tok


class TestSamplingHelpers(unittest.TestCase):
    def test_greedy_generation_selects_argmax(self) -> None:
        logits = torch.tensor([[0.1, 2.5, 1.2, -3.0]])
        next_tok = sample_next_token(logits, temperature=0.0)
        self.assertEqual(int(next_tok.item()), 1)

    def test_temperature_behavior(self) -> None:
        logits = torch.tensor([[0.0, 1.0, 2.0, 3.0]])
        low_gen = torch.Generator().manual_seed(0)
        high_gen = torch.Generator().manual_seed(0)

        low_samples = [
            int(sample_next_token(logits, temperature=0.1, generator=low_gen).item())
            for _ in range(50)
        ]
        high_samples = [
            int(sample_next_token(logits, temperature=3.0, generator=high_gen).item())
            for _ in range(50)
        ]

        # Very low temperature collapses strongly onto argmax (token 3).
        self.assertGreater(low_samples.count(3), high_samples.count(3))
        # High temperature produces greater token diversity.
        self.assertGreater(len(set(high_samples)), len(set(low_samples)))

    def test_top_k_filtering(self) -> None:
        logits = torch.tensor([[1.0, 5.0, 3.0, 2.0, 4.0]])
        filtered = apply_top_k_filtering(logits, top_k=2)
        finite_indices = torch.where(torch.isfinite(filtered[0]))[0].tolist()
        self.assertEqual(sorted(finite_indices), [1, 4])

        # top_k=0 leaves logits unchanged.
        self.assertTrue(torch.equal(apply_top_k_filtering(logits, top_k=0), logits))

    def test_top_p_filtering(self) -> None:
        # Softmax heavily concentrates mass on indices 0 and 1.
        logits = torch.tensor([[5.0, 4.0, 0.0, -5.0]])
        filtered = apply_top_p_filtering(logits, top_p=0.8)
        finite_indices = torch.where(torch.isfinite(filtered[0]))[0].tolist()
        self.assertEqual(finite_indices, [0, 1])

        # Even with tiny top_p, at least the top-1 token is always kept.
        filtered_min = apply_top_p_filtering(logits, top_p=0.01)
        finite_min = torch.where(torch.isfinite(filtered_min[0]))[0].tolist()
        self.assertEqual(finite_min, [0])

    def test_invalid_generation_params_raise(self) -> None:
        with self.assertRaises(ValueError):
            validate_generation_params(-1, 1.0, 0, 1.0)
        with self.assertRaises(ValueError):
            validate_generation_params(10, -0.5, 0, 1.0)
        with self.assertRaises(ValueError):
            validate_generation_params(10, float("nan"), 0, 1.0)
        with self.assertRaises(ValueError):
            validate_generation_params(10, 1.0, -3, 1.0)
        with self.assertRaises(ValueError):
            validate_generation_params(10, 1.0, 0, 0.0)
        with self.assertRaises(ValueError):
            validate_generation_params(10, 1.0, 0, 1.5)
        with self.assertRaises(TypeError):
            validate_generation_params(True, 1.0, 0, 1.0)  # type: ignore[arg-type]


class TestGenerateTokensAndText(unittest.TestCase):
    def test_eos_stopping(self) -> None:
        model = _FixedTokenModel(vocab_size=32, context_length=8, target_token=5)
        out, stopped = generate_tokens(
            model,
            prompt_ids=[1, 2, 3],
            max_new_tokens=10,
            temperature=0.0,
            eos_token_id=5,
        )
        self.assertTrue(stopped)
        self.assertEqual(out[0].tolist(), [1, 2, 3, 5])

    def test_valid_vocab_size_masks_out_of_tokenizer_ids(self) -> None:
        # Target token 25 is inside model vocab (32) but outside active tokenizer vocab (10).
        model = _FixedTokenModel(vocab_size=32, context_length=8, target_token=25)
        out, _ = generate_tokens(
            model,
            prompt_ids=[1, 2],
            max_new_tokens=4,
            temperature=0.0,
            valid_vocab_size=10,
        )
        self.assertTrue(all(tok < 10 for tok in out[0].tolist()))

    def test_context_length_protection(self) -> None:
        model = _FixedTokenModel(vocab_size=32, context_length=4, target_token=7)
        out, stopped = generate_tokens(
            model,
            prompt_ids=[1, 2, 3, 4, 5, 6],
            max_new_tokens=5,
            temperature=0.0,
        )
        self.assertFalse(stopped)
        self.assertEqual(out.shape, (1, 11))
        self.assertTrue(all(length <= 4 for length in model.seen_lengths))

    def test_reproducibility_with_seed_and_inference_mode(self) -> None:
        cfg = _tiny_project_config(vocab_size=64, context_length=16)
        model = BhonduTransformerLM(cfg.model)
        model.train()  # Confirm generate_tokens temporarily switches to eval and restores.

        out1, _ = generate_tokens(
            model,
            prompt_ids=[1, 2, 3],
            max_new_tokens=8,
            temperature=1.0,
            top_k=20,
            top_p=0.9,
            seed=123,
        )
        out2, _ = generate_tokens(
            model,
            prompt_ids=[1, 2, 3],
            max_new_tokens=8,
            temperature=1.0,
            top_k=20,
            top_p=0.9,
            seed=123,
        )

        self.assertTrue(torch.equal(out1, out2))
        self.assertTrue(model.training)
        for p in model.parameters():
            self.assertIsNone(p.grad)

    def test_invalid_prompt_inputs_raise(self) -> None:
        cfg = _tiny_project_config(vocab_size=64, context_length=16)
        model = BhonduTransformerLM(cfg.model)
        with self.assertRaises(ValueError):
            generate_tokens(model, prompt_ids=[], max_new_tokens=4)
        with self.assertRaises(ValueError):
            generate_tokens(model, prompt_ids=[1, 999], max_new_tokens=4)
        with self.assertRaises(ValueError):
            generate_tokens(model, prompt_ids=[1, -2], max_new_tokens=4)
        with self.assertRaises(ValueError):
            generate_tokens(
                model,
                prompt_ids=torch.tensor([1.0, 2.0]),
                max_new_tokens=4,
            )

    def test_cpu_generate_text_smoke(self) -> None:
        tokenizer = _tiny_tokenizer()
        cfg = _tiny_project_config(vocab_size=tokenizer.get_vocab_size(), context_length=32)
        model = BhonduTransformerLM(cfg.model)

        result = generate_text(
            model=model,
            tokenizer=tokenizer,
            prompt="hello",
            max_new_tokens=6,
            temperature=0.8,
            top_k=20,
            top_p=0.95,
            seed=42,
            device="cpu",
        )
        self.assertEqual(result.prompt, "hello")
        self.assertEqual(result.device, "cpu")
        self.assertGreaterEqual(result.num_generated_tokens, 1)
        self.assertLessEqual(result.num_generated_tokens, 6)
        self.assertTrue(result.full_text.startswith("hello"))

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA GPU not available on this machine")
    def test_cuda_inference_smoke(self) -> None:
        tokenizer = _tiny_tokenizer()
        cfg = _tiny_project_config(vocab_size=tokenizer.get_vocab_size(), context_length=32)
        model = BhonduTransformerLM(cfg.model)

        result = generate_text(
            model=model,
            tokenizer=tokenizer,
            prompt="hello",
            max_new_tokens=4,
            temperature=0.0,
            device="cuda",
        )
        self.assertTrue(result.device.startswith("cuda"))
        self.assertGreaterEqual(result.num_generated_tokens, 1)


class TestCheckpointInference(unittest.TestCase):
    def test_load_checkpoint_for_inference_and_generate(self) -> None:
        tokenizer = _tiny_tokenizer()
        cfg = _tiny_project_config(vocab_size=tokenizer.get_vocab_size(), context_length=32)
        model = BhonduTransformerLM(cfg.model)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)

        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt_path = Path(tmpdir) / "inference.pt"
            save_checkpoint(
                path=ckpt_path,
                model=model,
                optimizer=optimizer,
                step=5,
                config=cfg,
                extra_metadata={"tag": "phase7"},
            )

            restored, restored_cfg, meta = load_model_for_inference(
                checkpoint_path=ckpt_path,
                device="cpu",
                tokenizer=tokenizer,
            )
            self.assertFalse(restored.training)
            self.assertEqual(meta["step"], 5)
            self.assertEqual(restored_cfg.model.vocab_size, cfg.model.vocab_size)

            # Greedy output from original and restored models matches identically.
            model.eval()
            orig_out, _ = generate_tokens(model, [1, 2, 3], max_new_tokens=5, temperature=0.0)
            rest_out, _ = generate_tokens(restored, [1, 2, 3], max_new_tokens=5, temperature=0.0)
            self.assertTrue(torch.equal(orig_out, rest_out))

    def test_missing_and_incompatible_checkpoints_raise(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_model_for_inference("does_not_exist.pt", device="cpu")

        tokenizer = _tiny_tokenizer()
        cfg = _tiny_project_config(vocab_size=tokenizer.get_vocab_size(), context_length=32)
        model = BhonduTransformerLM(cfg.model)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_ver = Path(tmpdir) / "bad_version.pt"
            torch.save({"format_version": 999}, bad_ver)
            with self.assertRaises(ValueError):
                load_model_for_inference(bad_ver, device="cpu")

            small_cfg = _tiny_project_config(vocab_size=64, context_length=16)
            small_model = BhonduTransformerLM(small_cfg.model)
            small_opt = torch.optim.AdamW(small_model.parameters(), lr=1e-3)
            small_ckpt = Path(tmpdir) / "small_vocab.pt"
            save_checkpoint(small_ckpt, small_model, small_opt, step=1, config=small_cfg)
            with self.assertRaises(ValueError):
                load_model_for_inference(small_ckpt, device="cpu", tokenizer=tokenizer)

            broken_ckpt = Path(tmpdir) / "broken_weights.pt"
            save_checkpoint(broken_ckpt, model, optimizer, step=1, config=cfg)
            payload = torch.load(broken_ckpt, weights_only=False)
            payload["model_state_dict"].pop("lm_head.weight", None)
            payload["model_state_dict"].pop("final_norm.weight", None)
            torch.save(payload, broken_ckpt)
            with self.assertRaises(ValueError):
                load_model_for_inference(broken_ckpt, device="cpu")


if __name__ == "__main__":
    unittest.main()
