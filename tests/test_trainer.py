"""Unit tests for Bhondu AI's Phase 6 training engine."""

from __future__ import annotations

import json
import math
import tempfile
import unittest
from pathlib import Path

import torch

from bhondu_ai.config import (
    DataConfig,
    ModelConfig,
    ProjectConfig,
    TokenizerConfig,
    TrainingConfig,
)
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.training import (
    TokenSequenceDataset,
    Trainer,
    build_dataloaders,
    build_lr_scheduler,
    load_token_ids_from_jsonl,
)


def _tiny_config(
    vocab_size: int = 128,
    context_length: int = 16,
    batch_size: int = 4,
    grad_accum_steps: int = 1,
    max_steps: int = 10,
    warmup_steps: int = 2,
    lr_schedule: str = "cosine",
    precision: str = "fp32",
    eval_interval: int = 5,
    checkpoint_interval: int = 5,
) -> ProjectConfig:
    return ProjectConfig(
        seed=42,
        device="cpu",
        tokenizer=TokenizerConfig(vocab_size=vocab_size),
        data=DataConfig(block_size=context_length, train_split=0.8, val_split=0.1, test_split=0.1),
        model=ModelConfig(
            vocab_size=vocab_size,
            context_length=context_length,
            n_layers=2,
            n_heads=2,
            d_model=32,
            dropout=0.0,
            bias=False,
            use_weight_tying=True,
        ),
        training=TrainingConfig(
            batch_size=batch_size,
            grad_accum_steps=grad_accum_steps,
            max_steps=max_steps,
            learning_rate=1e-3,
            min_learning_rate=1e-4,
            weight_decay=0.01,
            grad_clip=1.0,
            warmup_steps=warmup_steps,
            lr_schedule=lr_schedule,
            precision=precision,
            eval_interval=eval_interval,
            eval_steps=4,
            checkpoint_interval=checkpoint_interval,
            log_interval=1,
        ),
    )


class _DummyTokenizer:
    def encode(
        self,
        text: str,
        add_bos: bool = False,
        add_eos: bool = False,
    ) -> list[int]:
        ids = [b % 128 for b in text.encode("utf-8")]
        if add_bos:
            ids.insert(0, 2)
        if add_eos:
            ids.append(3)
        return ids


class TestTokenSequenceDataset(unittest.TestCase):
    def test_empty_and_insufficient_dataset_raise(self) -> None:
        with self.assertRaises(ValueError):
            TokenSequenceDataset([], seq_len=8)
        with self.assertRaises(ValueError):
            TokenSequenceDataset(list(range(8)), seq_len=8)  # needs >= 9
        with self.assertRaises(ValueError):
            TokenSequenceDataset(list(range(20)), seq_len=24, max_context_length=16)

    def test_invalid_and_out_of_range_tokens_raise(self) -> None:
        with self.assertRaises(ValueError):
            TokenSequenceDataset([0, 1, 200, 3, 4], seq_len=2, vocab_size=128)
        with self.assertRaises(ValueError):
            TokenSequenceDataset([0, -1, 2, 3, 4], seq_len=2, vocab_size=128)
        with self.assertRaises(ValueError):
            TokenSequenceDataset([0, "bad", 2, 3, 4], seq_len=2)  # type: ignore[list-item]

    def test_next_token_shift_and_jsonl_loading(self) -> None:
        tokens = list(range(10))
        ds = TokenSequenceDataset(tokens, seq_len=4, max_context_length=8, vocab_size=128)
        x, y = ds[0]
        self.assertEqual(x.tolist(), [0, 1, 2, 3])
        self.assertEqual(y.tolist(), [1, 2, 3, 4])

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "train.jsonl"
            path.write_text(
                "\n".join(json.dumps({"text": t}) for t in ("hello", "world")) + "\n",
                encoding="utf-8",
            )
            encoded = load_token_ids_from_jsonl(path, _DummyTokenizer(), add_eos=True)
            self.assertGreater(len(encoded), 10)
            self.assertEqual(encoded[-1], 3)


class TestScheduler(unittest.TestCase):
    def test_cosine_warmup_and_floor(self) -> None:
        param = torch.nn.Parameter(torch.zeros(1))
        opt = torch.optim.AdamW([param], lr=1e-3)
        cfg = TrainingConfig(
            max_steps=10,
            warmup_steps=2,
            learning_rate=1e-3,
            min_learning_rate=1e-4,
            lr_schedule="cosine",
        )
        sched = build_lr_scheduler(opt, cfg)

        lrs: list[float] = []
        for _ in range(11):
            lrs.append(opt.param_groups[0]["lr"])
            opt.step()
            sched.step()

        # Warmup ramps from 0.5 * lr -> 1.0 * lr.
        self.assertAlmostEqual(lrs[0], 5e-4, places=7)
        self.assertAlmostEqual(lrs[1], 1e-3, places=7)
        # Cosine decays monotonically down to min_lr floor.
        self.assertGreater(lrs[2], lrs[6])
        self.assertAlmostEqual(lrs[10], 1e-4, places=7)

    def test_linear_and_constant_schedules(self) -> None:
        for mode in ("linear", "constant"):
            param = torch.nn.Parameter(torch.zeros(1))
            opt = torch.optim.AdamW([param], lr=1e-3)
            cfg = TrainingConfig(
                max_steps=6,
                warmup_steps=2,
                learning_rate=1e-3,
                min_learning_rate=2e-4,
                lr_schedule=mode,
            )
            sched = build_lr_scheduler(opt, cfg)
            for _ in range(6):
                opt.step()
                sched.step()
            expected = 1e-3 if mode == "constant" else 2e-4
            self.assertAlmostEqual(opt.param_groups[0]["lr"], expected, places=7)


class TestTrainer(unittest.TestCase):
    def test_all_yaml_configs_load_cleanly(self) -> None:
        base = Path("configs/base.yaml")
        base_cfg = ProjectConfig.from_yaml(base)
        self.assertEqual(base_cfg.seed, 42)
        for override in (
            "configs/model_small.yaml",
            "configs/model_benchmark.yaml",
            "configs/train_colab.yaml",
        ):
            cfg = ProjectConfig.from_yaml(override, base_config_path=base)
            cfg.validate()

    def test_train_step_updates_weights_and_accumulates(self) -> None:
        cfg = _tiny_config(grad_accum_steps=2)
        model = BhonduTransformerLM(cfg.model)
        trainer = Trainer(model, cfg, device="cpu")

        before = model.token_embedding.weight.detach().clone()
        batch_a = (
            torch.randint(0, 128, (4, 16)),
            torch.randint(0, 128, (4, 16)),
        )
        batch_b = (
            torch.randint(0, 128, (4, 16)),
            torch.randint(0, 128, (4, 16)),
        )

        loss, tokens, lr = trainer.train_step([batch_a, batch_b])
        self.assertTrue(math.isfinite(loss))
        self.assertEqual(tokens, 2 * 4 * 16)
        self.assertGreater(lr, 0.0)
        self.assertEqual(trainer.global_step, 1)
        self.assertEqual(trainer.total_tokens_seen, 2 * 4 * 16)
        self.assertFalse(torch.equal(before, model.token_embedding.weight.detach()))

    def test_validation_step_does_not_track_gradients(self) -> None:
        cfg = _tiny_config()
        model = BhonduTransformerLM(cfg.model)
        trainer = Trainer(model, cfg, device="cpu")

        train_tokens = torch.randint(0, 128, (200,))
        val_tokens = torch.randint(0, 128, (100,))
        _, val_loader = build_dataloaders(
            train_tokens,
            val_tokens,
            seq_len=16,
            batch_size=4,
            max_context_length=16,
            vocab_size=128,
        )

        val_loss = trainer.evaluate(val_loader)
        self.assertTrue(math.isfinite(val_loss))
        for p in model.parameters():
            self.assertIsNone(p.grad)

    def test_cpu_smoke_training_and_checkpoint_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt_dir = Path(tmpdir) / "checkpoints"
            cfg = _tiny_config(
                batch_size=2,
                grad_accum_steps=2,
                max_steps=4,
                eval_interval=2,
                checkpoint_interval=2,
            )

            train_tokens = torch.randint(0, 128, (300,))
            val_tokens = torch.randint(0, 128, (100,))
            train_loader, val_loader = build_dataloaders(
                train_tokens,
                val_tokens,
                seq_len=16,
                batch_size=2,
                max_context_length=16,
                vocab_size=128,
                seed=42,
            )

            model = BhonduTransformerLM(cfg.model)
            trainer = Trainer(model, cfg, device="cpu", checkpoint_dir=ckpt_dir)
            result = trainer.train(train_loader, val_loader=val_loader, max_steps=2)

            self.assertEqual(result.final_step, 2)
            self.assertIsNotNone(result.last_train_loss)
            self.assertIsNotNone(result.last_val_loss)
            self.assertGreater(result.tokens_per_sec, 0.0)
            self.assertEqual(len(result.checkpoints_saved), 1)
            saved_ckpt = Path(result.checkpoints_saved[0])
            self.assertTrue(saved_ckpt.is_file())

            # Resume into a brand-new Trainer instance and run steps 3..4.
            resumed_model = BhonduTransformerLM(cfg.model)
            resumed_trainer = Trainer(resumed_model, cfg, device="cpu", checkpoint_dir=ckpt_dir)
            resumed_result = resumed_trainer.train(
                train_loader,
                val_loader=val_loader,
                max_steps=4,
                resume_from=saved_ckpt,
            )

            self.assertEqual(resumed_result.final_step, 4)
            self.assertGreater(resumed_result.total_tokens_seen, result.total_tokens_seen)
            self.assertEqual(resumed_trainer.global_step, 4)
            self.assertFalse(resumed_result.interrupted)

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA GPU not available on this machine")
    def test_cuda_training_smoke(self) -> None:
        cfg = _tiny_config(batch_size=2, grad_accum_steps=1, max_steps=2, precision="fp16")
        cfg.device = "cuda"
        train_tokens = torch.randint(0, 128, (200,))
        val_tokens = torch.randint(0, 128, (80,))
        train_loader, val_loader = build_dataloaders(
            train_tokens,
            val_tokens,
            seq_len=16,
            batch_size=2,
            max_context_length=16,
            vocab_size=128,
        )
        model = BhonduTransformerLM(cfg.model)
        trainer = Trainer(model, cfg, device="cuda")
        result = trainer.train(train_loader, val_loader=val_loader, max_steps=2)
        self.assertEqual(result.final_step, 2)
        self.assertEqual(result.device, "cuda")


if __name__ == "__main__":
    unittest.main()
