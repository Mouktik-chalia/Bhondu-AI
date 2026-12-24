"""Unit tests for atomic checkpoint saving and resuming."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import torch

from bhondu_ai.config import ModelConfig, ProjectConfig
from bhondu_ai.model import BhonduTransformerLM
from bhondu_ai.training import load_checkpoint, save_checkpoint


class TestCheckpointing(unittest.TestCase):
    def test_save_and_resume_full_state(self) -> None:
        torch.manual_seed(42)
        project_cfg = ProjectConfig(
            model=ModelConfig(
                vocab_size=256,
                context_length=32,
                n_layers=2,
                n_heads=2,
                d_model=32,
                dropout=0.0,
            ),
            tokenizer={"vocab_size": 256},  # type: ignore[arg-type]
            data={"block_size": 32},  # type: ignore[arg-type]
        )

        model = BhonduTransformerLM(project_cfg.model)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
        scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=1, gamma=0.5)

        # Perform one synthetic optimization step so optimizer & scheduler have state.
        batch = torch.randint(0, 256, (2, 8))
        _, loss = model(batch, targets=batch)
        assert loss is not None
        loss.backward()
        optimizer.step()
        scheduler.step()

        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt_path = Path(tmpdir) / "step_1.pt"
            saved_path = save_checkpoint(
                path=ckpt_path,
                model=model,
                optimizer=optimizer,
                scheduler=scheduler,
                step=1,
                config=project_cfg.to_dict(),
                extra_metadata={"note": "unit-test"},
            )
            self.assertTrue(saved_path.is_file())
            self.assertFalse(saved_path.with_suffix(".pt.tmp").exists())

            restored_model = BhonduTransformerLM(project_cfg.model)
            restored_opt = torch.optim.AdamW(restored_model.parameters(), lr=1e-3)
            restored_sched = torch.optim.lr_scheduler.StepLR(
                restored_opt,
                step_size=1,
                gamma=0.5,
            )

            meta = load_checkpoint(
                path=saved_path,
                model=restored_model,
                optimizer=restored_opt,
                scheduler=restored_sched,
                map_location="cpu",
            )

            self.assertEqual(meta["step"], 1)
            self.assertEqual(meta["extra_metadata"]["note"], "unit-test")
            self.assertEqual(meta["config"]["model"]["vocab_size"], 256)
            self.assertEqual(restored_sched.state_dict()["last_epoch"], 1)

            for (_, p_orig), (_, p_rest) in zip(
                model.named_parameters(),
                restored_model.named_parameters(),
                strict=True,
            ):
                self.assertTrue(torch.equal(p_orig, p_rest))

            self.assertEqual(
                len(restored_opt.state_dict()["state"]),
                len(optimizer.state_dict()["state"]),
            )

    def test_load_missing_checkpoint_raises(self) -> None:
        cfg = ModelConfig(vocab_size=64, context_length=16, n_layers=1, n_heads=2, d_model=16)
        model = BhonduTransformerLM(cfg)
        with self.assertRaises(FileNotFoundError):
            load_checkpoint("non_existent_checkpoint.pt", model)

    def test_rng_state_save_and_restore_and_legacy_compat(self) -> None:
        import random

        cfg = ModelConfig(vocab_size=64, context_length=16, n_layers=1, n_heads=2, d_model=16)
        model = BhonduTransformerLM(cfg)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)

        random.seed(12345)
        torch.manual_seed(67890)
        with tempfile.TemporaryDirectory() as tmpdir:
            ckpt_path = Path(tmpdir) / "rng.pt"
            save_checkpoint(
                path=ckpt_path,
                model=model,
                optimizer=optimizer,
                step=2,
                config={"model": cfg.__dict__},
                save_rng_state=True,
            )

            expected_py = random.random()
            expected_torch = torch.rand(4)

            # Mutate RNG state, then restore from checkpoint.
            random.seed(999)
            torch.manual_seed(111)
            meta = load_checkpoint(ckpt_path, model, optimizer=optimizer, restore_rng_state=True)
            self.assertTrue(meta["rng_state_restored"])
            self.assertEqual(random.random(), expected_py)
            self.assertTrue(torch.equal(torch.rand(4), expected_torch))

            # Legacy checkpoint without rng_state loads cleanly.
            legacy_path = Path(tmpdir) / "legacy.pt"
            payload = torch.load(ckpt_path, weights_only=False)
            payload.pop("rng_state", None)
            torch.save(payload, legacy_path)
            legacy_meta = load_checkpoint(legacy_path, model, restore_rng_state=True)
            self.assertFalse(legacy_meta["rng_state_restored"])
            self.assertEqual(legacy_meta["step"], 2)


if __name__ == "__main__":
    unittest.main()
