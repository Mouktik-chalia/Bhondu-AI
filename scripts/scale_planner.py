"""Print bounded scaling estimates; does not train or write checkpoints."""
# ruff: noqa
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from bhondu_ai.config import ModelConfig
from bhondu_ai.training.scaling import estimate_model, benchmark_cpu

ROOT = Path(__file__).resolve().parents[1]
specs = {"tiny": (2, 2, 64), "small": (4, 4, 128), "medium": (8, 8, 256), "large": (12, 6, 512)}
out = {name: estimate_model(ModelConfig(vocab_size=501, context_length=ctx, n_layers=layers, n_heads=heads, d_model=dim), 1, min(ctx, 128)) for name, (layers, heads, ctx, dim) in []}
out = {}
for name, (layers, heads, ctx) in specs.items():
    dim = {"tiny":64,"small":128,"medium":256,"large":384}[name]
    cfg = ModelConfig(vocab_size=501, context_length=ctx, n_layers=layers, n_heads=heads, d_model=dim)
    out[name] = estimate_model(cfg, 1, min(ctx, 128))
(ROOT / "experiments/scaling").mkdir(parents=True, exist_ok=True)
(ROOT / "experiments/scaling/MODEL_SIZE_COMPARISON.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
(ROOT / "experiments/scaling/MEMORY_ESTIMATES.json").write_text(json.dumps({k:v["memory_estimate_mb"] for k,v in out.items()}, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"tiny_cpu_benchmark": benchmark_cpu(ModelConfig(vocab_size=501, context_length=64, n_layers=2, n_heads=2, d_model=64), 1, 64)}, indent=2))
