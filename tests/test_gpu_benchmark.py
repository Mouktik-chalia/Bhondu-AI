"""Unit tests for GPU/CPU benchmark utilities."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import torch

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from benchmark_gpu import detect_gpu_info, run_benchmark  # noqa: E402
from bhondu_ai.config import ProjectConfig  # noqa: E402


class TestGPUBenchmark(unittest.TestCase):
    def test_detect_gpu_info_structure(self) -> None:
        info = detect_gpu_info()
        self.assertEqual(info.cuda_available, torch.cuda.is_available())
        self.assertIsInstance(info.device_name, str)
        self.assertIsInstance(info.fp16_supported, bool)
        self.assertIsInstance(info.bf16_supported, bool)
        if not info.cuda_available:
            self.assertIsNone(info.vram_total_mb)

    def test_run_benchmark_cpu_smoke(self) -> None:
        cfg = ProjectConfig.from_yaml(
            "configs/model_benchmark.yaml",
            base_config_path="configs/base.yaml",
        )
        result = run_benchmark(
            config=cfg,
            device="cpu",
            batch_size=2,
            seq_len=32,
            warmup_steps=1,
            measure_steps=2,
            use_amp=False,
        )
        self.assertEqual(result.device, "cpu")
        self.assertEqual(result.precision, "fp32")
        self.assertGreater(result.total_parameters, 0)
        self.assertGreater(result.tokens_per_sec, 0.0)
        self.assertGreater(result.avg_step_ms, 0.0)
        self.assertIsNone(result.peak_memory_mb)
        report = result.format_report()
        self.assertIn("Bhondu AI Benchmark Report", report)

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA GPU not available on this machine")
    def test_run_benchmark_cuda(self) -> None:
        cfg = ProjectConfig.from_yaml(
            "configs/model_benchmark.yaml",
            base_config_path="configs/base.yaml",
        )
        result = run_benchmark(
            config=cfg,
            device="cuda",
            batch_size=2,
            seq_len=32,
            warmup_steps=1,
            measure_steps=2,
            use_amp=True,
        )
        self.assertEqual(result.device, "cuda")
        self.assertIsNotNone(result.peak_memory_mb)
        self.assertGreater(result.tokens_per_sec, 0.0)


if __name__ == "__main__":
    unittest.main()
