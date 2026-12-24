"""Small CPU-only architecture benchmark; not a production performance estimate."""
# ruff: noqa
import sys
import json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import torch
from bhondu_ai.config import ModelConfig
from bhondu_ai.model import BhonduTransformerLM

cfg = ModelConfig(vocab_size=501, context_length=64, n_layers=2, n_heads=2, d_model=64, dropout=0.0)
model = BhonduTransformerLM(cfg).eval(); ids = torch.randint(0, cfg.vocab_size, (2, 64))
for _ in range(2): model(ids)
start = time.perf_counter();
with torch.no_grad(): logits, _ = model(ids)
elapsed = time.perf_counter() - start
Path("experiments/model_audit").mkdir(parents=True, exist_ok=True)
Path("experiments/model_audit/MODEL_BENCHMARK.json").write_text(json.dumps({"device":"cpu","parameters":model.count_parameters(),"batch":2,"sequence_length":64,"forward_seconds":elapsed,"logits_shape":list(logits.shape),"finite":bool(torch.isfinite(logits).all()),"note":"isolated diagnostic timing, not a production estimate"}, indent=2) + "\n", encoding="utf-8")
