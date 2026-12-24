# Phase 42 — Training Readiness & Model Configuration Audit

**Date:** 2026-12-24  
**Machine-Readable Report:** `reports/phase42/training_readiness.json`  
**Training Started?** **NO** (analysis and in-memory parameter counting only)

## 1. Commercial Approval vs. Technical Readiness

| Gate | Status |
| --- | --- |
| Commercial approval — Hinglish rubric-complete subset | **725 records / 20,421 words** (approved) |
| Commercial approval — Gutenberg books | **0 / 23 books approved** (strictly excluded) |
| Production commercial training approved? | **NO** |
| Technical readiness for general-purpose chat model? | **NO** |
| Technical readiness for tiny pipeline smoke experiment? | **YES** (engineering check only) |
| Existing checkpoints in `checkpoints/` | None found (`[]`) |

## 2. Model Profiles & Token-to-Parameter Ratios

| Profile | Vocab | Context | Layers / Heads / `d_model` | Total Params | FP32 Static Mem | Train Tokens | Tokens / Param | Chinchilla 20x Target |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| `configs/base.yaml` (8k) | 8,000 | 256 | 6 / 6 / 384 | 13,792,128 | 210.45 MB | 42,537 | **0.0031** | 275,842,560 |
| `configs/base.yaml` (501 active) | 501 | 256 | 6 / 6 / 384 | 10,912,512 | 166.51 MB | 84,600 | **0.0078** | 218,250,240 |
| `tiny_controlled_experiment` | 4,114 | 128 | 2 / 4 / 128 | 936,832 | 14.29 MB | 42,537 | **0.0454** | 18,736,640 |

*FP32 static memory estimate = 16 bytes/param (weights + gradients + AdamW first/second moments), excluding activations.*

## 3. Biggest Technical Limitations

1. **Extreme data scarcity (`CRITICAL` overfitting risk):** ~42.5k experimental training tokens (~84.6k with the active 501-token tokenizer) is orders of magnitude below even a tiny model's Chinchilla target (`18.7M` tokens for 0.94M params; `275.8M` for `base.yaml`). Multi-epoch training will rapidly memorize rather than generalize.
2. **Active tokenizer fragmentation:** The active `501`-token tokenizer uses `5.15` tokens/word (`1.22` chars/token) on Hinglish.
3. **Missing Gutenberg / English scale:** All `23` Gutenberg books (`2.25M` words) remain pending legal review and excluded.
4. **No general-purpose capability claim:** A model trained on 725 short synthetic conversations (~28 words avg) **cannot** achieve general-purpose conversational ability.

## 4. Controlled Experiment Plan (Optional Engineering Verification Only)

A tiny controlled experiment (`tiny_controlled_experiment`: 0.94M params, `max_steps=100`, `eval_interval=20`, CPU or single Colab T4) is **technically justified ONLY** to verify the end-to-end training pipeline (tokenization → batching → loss drop → checkpointing → eval). Do **not** launch full `configs/base.yaml` training until approved corpus scale reaches multi-million tokens.
