# ruff: noqa
import pytest
from bhondu_ai.config import ModelConfig
from bhondu_ai.training.scaling import benchmark_cpu, estimate_model

def test_estimates_and_context_validation():
    cfg = ModelConfig(vocab_size=32, context_length=16, n_layers=1, n_heads=2, d_model=8)
    result = estimate_model(cfg, 2, 8); assert result["parameters"] > 0 and result["memory_estimate_mb"]["total"] > 0
    with pytest.raises(ValueError): estimate_model(cfg, 1, 17)

def test_cpu_benchmark_shape_and_finite():
    result = benchmark_cpu(ModelConfig(vocab_size=32, context_length=8, n_layers=1, n_heads=2, d_model=8), 1, 4)
    assert result["finite"] and result["logits_shape"] == [1, 4, 32]
