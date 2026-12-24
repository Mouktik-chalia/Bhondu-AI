"""Analytical scaling estimates and bounded runtime probes."""
# ruff: noqa
from __future__ import annotations

import time
from typing import Any
import torch
from bhondu_ai.config import ModelConfig
from bhondu_ai.model import BhonduTransformerLM


def estimate_model(config: ModelConfig, batch_size: int, sequence_length: int, precision: str = "fp32", grad_accumulation: int = 1) -> dict[str, Any]:
    if sequence_length < 1 or sequence_length > config.context_length: raise ValueError("sequence_length exceeds context_length")
    model = BhonduTransformerLM(config); params = model.count_parameters(); emb = config.vocab_size * config.d_model + config.context_length * config.d_model
    attention = config.n_layers * (4 * config.d_model * config.d_model); ffn = config.n_layers * (8 * config.d_model * config.d_model)
    bytes_per = 2 if precision in {"fp16", "bf16"} else 4
    parameter_mb = params * bytes_per / 1048576; gradient_mb = params * bytes_per / 1048576
    optimizer_mb = params * 8 / 1048576; activation_mb = batch_size * sequence_length * config.d_model * config.n_layers * bytes_per * 8 / 1048576
    return {"parameters": params, "embedding_parameters": emb, "attention_parameters_estimate": attention, "feed_forward_parameters_estimate": ffn, "checkpoint_mb_estimate_fp32": params * 4 / 1048576, "memory_estimate_mb": {"parameters": parameter_mb, "gradients": gradient_mb, "optimizer_fp32": optimizer_mb, "activations_estimate": activation_mb, "total": parameter_mb + gradient_mb + optimizer_mb + activation_mb}, "inputs": {"batch_size": batch_size, "sequence_length": sequence_length, "precision": precision, "gradient_accumulation": grad_accumulation}}


def benchmark_cpu(config: ModelConfig, batch_size: int = 1, sequence_length: int | None = None) -> dict[str, Any]:
    seq = sequence_length or config.context_length; model = BhonduTransformerLM(config).cpu(); ids = torch.randint(0, config.vocab_size, (batch_size, seq)); model.eval()
    with torch.no_grad(): model(ids)
    start = time.perf_counter();
    with torch.no_grad(): logits, _ = model(ids)
    forward = time.perf_counter() - start; model.train(); start = time.perf_counter(); _, loss = model(ids, ids); loss.backward(); step = time.perf_counter() - start
    return {"device": "cpu", "forward_seconds_measured": forward, "training_step_seconds_measured": step, "tokens_per_second_forward_measured": batch_size * seq / max(forward, 1e-9), "logits_shape": list(logits.shape), "finite": bool(torch.isfinite(loss) and torch.isfinite(logits).all())}
