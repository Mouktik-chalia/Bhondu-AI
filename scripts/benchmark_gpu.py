"""GPU (and CPU fallback) forward/backward benchmark for Bhondu AI.

Uses randomly generated synthetic token IDs only. Does not download any dataset
or perform real model training.

Example usage:
    python scripts/benchmark_gpu.py ^
        --config configs/model_benchmark.yaml ^
        --base-config configs/base.yaml ^
        --batch-size 8 --warmup-steps 2 --steps 5
"""

from __future__ import annotations

import argparse
import time
from contextlib import nullcontext
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import torch

from bhondu_ai.config import ProjectConfig
from bhondu_ai.model import BhonduTransformerLM


@dataclass
class GPUInfo:
    """Detected hardware and mixed-precision capabilities."""

    cuda_available: bool
    device_name: str
    vram_total_mb: float | None
    compute_capability: str | None
    fp16_supported: bool
    bf16_supported: bool
    torch_version: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BenchmarkResult:
    """Measured throughput, loss, and memory statistics."""

    device: str
    precision: str
    batch_size: int
    seq_len: int
    total_parameters: int
    non_embedding_parameters: int
    warmup_steps: int
    measure_steps: int
    avg_step_ms: float
    tokens_per_sec: float
    last_loss: float
    peak_memory_mb: float | None
    gpu_info: GPUInfo

    def format_report(self) -> str:
        lines = [
            "=== Bhondu AI Benchmark Report ===",
            f"PyTorch version:      {self.gpu_info.torch_version}",
            f"CUDA available:       {self.gpu_info.cuda_available}",
            f"Device:               {self.gpu_info.device_name} ({self.device})",
            f"VRAM total (MB):      {self.gpu_info.vram_total_mb if self.gpu_info.vram_total_mb is not None else 'N/A (CPU)'}",
            f"Compute capability:   {self.gpu_info.compute_capability or 'N/A'}",
            f"FP16 AMP supported:   {self.gpu_info.fp16_supported}",
            f"BF16 AMP supported:   {self.gpu_info.bf16_supported}",
            f"Active precision:     {self.precision}",
            f"Total parameters:     {self.total_parameters:,}",
            f"Non-embed parameters: {self.non_embedding_parameters:,}",
            f"Batch x Seq length:   {self.batch_size} x {self.seq_len}",
            f"Warmup / Measure:     {self.warmup_steps} / {self.measure_steps} steps",
            f"Avg step time (ms):   {self.avg_step_ms:.2f}",
            f"Throughput (tok/s):   {self.tokens_per_sec:,.1f}",
            f"Last synthetic loss:  {self.last_loss:.4f}",
            f"Peak GPU mem (MB):    {f'{self.peak_memory_mb:.2f}' if self.peak_memory_mb is not None else 'N/A (CPU)'}",
        ]
        return "\n".join(lines)


def detect_gpu_info() -> GPUInfo:
    """Inspect CUDA GPU availability, VRAM, and mixed-precision support."""
    cuda_ok = torch.cuda.is_available()
    if not cuda_ok:
        return GPUInfo(
            cuda_available=False,
            device_name="CPU",
            vram_total_mb=None,
            compute_capability=None,
            fp16_supported=False,
            bf16_supported=False,
            torch_version=torch.__version__,
        )

    props = torch.cuda.get_device_properties(0)
    bf16_ok = bool(torch.cuda.is_bf16_supported())
    return GPUInfo(
        cuda_available=True,
        device_name=props.name,
        vram_total_mb=round(props.total_memory / (1024 * 1024), 1),
        compute_capability=f"{props.major}.{props.minor}",
        fp16_supported=True,
        bf16_supported=bf16_ok,
        torch_version=torch.__version__,
    )


def _select_device(requested: str | None) -> torch.device:
    if requested is None or requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    device = torch.device(requested)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA device was requested, but no CUDA GPU is available.")
    return device


def run_benchmark(
    config: ProjectConfig,
    device: str | None = None,
    batch_size: int | None = None,
    seq_len: int | None = None,
    warmup_steps: int = 2,
    measure_steps: int = 5,
    use_amp: bool = True,
) -> BenchmarkResult:
    """Run synthetic forward/backward/optimizer timing steps and report stats."""
    gpu_info = detect_gpu_info()
    target_device = _select_device(device or config.device)

    bs = batch_size if batch_size is not None else config.training.batch_size
    length = seq_len if seq_len is not None else config.model.context_length
    if length > config.model.context_length:
        raise ValueError(
            f"seq_len ({length}) cannot exceed model.context_length "
            f"({config.model.context_length})."
        )

    torch.manual_seed(config.seed)
    if target_device.type == "cuda":
        torch.cuda.manual_seed_all(config.seed)
        torch.cuda.reset_peak_memory_stats(target_device)

    model = BhonduTransformerLM(config.model).to(target_device)
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=config.training.learning_rate)

    # Choose mixed precision only when running on CUDA and requested.
    amp_dtype: torch.dtype | None = None
    active_precision = "fp32"
    if target_device.type == "cuda" and use_amp:
        if config.training.precision == "bf16" and gpu_info.bf16_supported:
            amp_dtype = torch.bfloat16
            active_precision = "bf16"
        elif config.training.precision in ("fp16", "bf16"):
            amp_dtype = torch.float16
            active_precision = "fp16"

    scaler = torch.amp.GradScaler("cuda", enabled=(active_precision == "fp16"))

    def make_batch() -> tuple[torch.Tensor, torch.Tensor]:
        data = torch.randint(
            low=0,
            high=config.model.vocab_size,
            size=(bs, length),
            device=target_device,
            dtype=torch.long,
        )
        return data, data

    def step_once() -> float:
        inputs, targets = make_batch()
        optimizer.zero_grad(set_to_none=True)
        amp_ctx = (
            torch.amp.autocast(device_type="cuda", dtype=amp_dtype)
            if amp_dtype is not None
            else nullcontext()
        )
        with amp_ctx:
            _, loss = model(inputs, targets=targets)
        assert loss is not None

        if scaler.is_enabled():
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
        else:
            loss.backward()
            optimizer.step()
        return float(loss.detach().cpu().item())

    for _ in range(warmup_steps):
        step_once()

    if target_device.type == "cuda":
        torch.cuda.synchronize(target_device)

    last_loss = 0.0
    start = time.perf_counter()
    for _ in range(measure_steps):
        last_loss = step_once()
    if target_device.type == "cuda":
        torch.cuda.synchronize(target_device)
    elapsed_sec = time.perf_counter() - start

    avg_step_ms = (elapsed_sec / max(measure_steps, 1)) * 1000.0
    tokens_per_step = bs * length
    tokens_per_sec = (tokens_per_step * measure_steps) / max(elapsed_sec, 1e-9)

    peak_mem_mb: float | None = None
    if target_device.type == "cuda":
        peak_mem_mb = torch.cuda.max_memory_allocated(target_device) / (1024 * 1024)

    return BenchmarkResult(
        device=str(target_device),
        precision=active_precision,
        batch_size=bs,
        seq_len=length,
        total_parameters=model.count_parameters(non_embedding=False),
        non_embedding_parameters=model.count_parameters(non_embedding=True),
        warmup_steps=warmup_steps,
        measure_steps=measure_steps,
        avg_step_ms=avg_step_ms,
        tokens_per_sec=tokens_per_sec,
        last_loss=last_loss,
        peak_memory_mb=peak_mem_mb,
        gpu_info=gpu_info,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark Bhondu AI decoder-only Transformer on CUDA or CPU."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/model_benchmark.yaml"),
        help="Path to override YAML config (default: configs/model_benchmark.yaml).",
    )
    parser.add_argument(
        "--base-config",
        type=Path,
        default=Path("configs/base.yaml"),
        help="Path to base YAML config (default: configs/base.yaml).",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help="Device override: auto, cpu, or cuda.",
    )
    parser.add_argument("--batch-size", type=int, default=None, help="Batch size override.")
    parser.add_argument("--seq-len", type=int, default=None, help="Sequence length override.")
    parser.add_argument("--warmup-steps", type=int, default=2, help="Warmup iterations.")
    parser.add_argument("--steps", type=int, default=5, help="Measured iterations.")
    parser.add_argument(
        "--no-amp",
        action="store_true",
        help="Disable automatic mixed precision on CUDA.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = ProjectConfig.from_yaml(args.config, base_config_path=args.base_config)
    result = run_benchmark(
        config=cfg,
        device=args.device,
        batch_size=args.batch_size,
        seq_len=args.seq_len,
        warmup_steps=args.warmup_steps,
        measure_steps=args.steps,
        use_amp=not args.no_amp,
    )
    print(result.format_report())


if __name__ == "__main__":
    main()
