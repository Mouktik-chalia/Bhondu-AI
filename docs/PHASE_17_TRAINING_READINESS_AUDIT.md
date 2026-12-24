# Phase 17 — Bhondu AI Model Training Readiness Audit

> **Audit Date:** `2026-12-24`
> **Project Directory:** `C:\Users\Mouktik\Desktop\LLM\bhondu-ai`
> **Mode:** Audit & documentation only (no training started, no source/manifest/tokenizer files modified).

---

## A. Overall Readiness

**Status: `READY WITH BLOCKERS` (Code/Engine Ready; Data/Tokenizer/CLI Prerequisites Blocked)**

The Python training engine, configuration system, dataset loader, checkpointing, evaluation, generation, and RAG integration are all implemented and verified (`71 passed, 4 skipped`). However, **no real approved dataset, full-vocabulary tokenizer, or trained checkpoint exists yet**, so the first real Colab T4 training run **cannot** start until the critical blockers below are resolved.

---

## B. Critical Blockers (Must Resolve Before First Real Training Run)

1. **No approved dataset manifest (`data/manifest.json` does not exist).**
   - `data/manifest_template.json` exists with a `pending_review` placeholder only.
   - `data/raw/` contains only `.gitkeep`.
   - `data/processed/` contains only `sample_test/` (synthetic test output, not approved training data).
2. **No real pretraining corpus prepared (`train.jsonl`, `val.jsonl`, `test.jsonl`).**
   - `DatasetPreparationPipeline.run_splits()` is ready, and `load_token_ids_from_jsonl()` matches its `{"text": ...}` JSONL schema, but no approved corpus has been processed.
3. **Current tokenizer artifact is a tiny sample vocabulary (`501` active tokens vs. `8000` target).**
   - `data/tokenizer/tokenizer.json` has `target_vocab=8000` but only **501 active tokens** (`256` bytes + `4` special tokens + `241` merges).
   - Training an `8000`-vocab embedding table with only `501` active IDs wastes ~93.7% of `token_embedding` / `lm_head` capacity.
   - The tokenizer must be retrained on the approved training split **before** real training starts.
4. **No standalone `scripts/train.py` CLI entrypoint wired to `Trainer` and `configs/train_colab.yaml`.**
   - `notebooks/bhondu_ai_colab.ipynb` Section 8 is currently a commented-out placeholder.
   - A clean, manifest-checked training entrypoint is recommended so Colab does not rely on ad-hoc inline notebook code.

---

## C. Non-Critical Issues & Observations (Recommendations Only)

1. **RNG state not saved in checkpoints (`src/bhondu_ai/training/checkpoint.py`).**
   - `save_checkpoint` / `load_checkpoint` persist `model_state_dict`, `optimizer_state_dict`, `scheduler_state_dict`, `scaler_state_dict`, `step`, `epoch`, `config`, and `extra_metadata`, but **do not save Python/PyTorch/CUDA RNG states**. Mid-run resume preserves optimization state, not exact DataLoader/dropout RNG continuation.
2. **Two pre-existing Ruff `I001` import-sorting warnings in untouched files:**
   - `src/bhondu_ai/tokenizer/__init__.py`
   - `tests/test_gpu_benchmark.py`
3. **Outdated `.venv\Scripts\*.exe` launchers on local Windows.**
   - Folder rename (`LLM Model` -> `LLM`) left `.exe` wrappers pointing at the old path. `python -m pytest` and `python -m ruff` work cleanly; reinstalling editable package or rebuilding `.venv` is optional.
4. **Uncommitted working tree changes.**
   - Phases 6–16 changes are local and uncommitted on `main` (HEAD `9925c93`). Colab pulling from GitHub will not see these modules until you commit and push when ready.
5. **Minor wording mismatch in `notebooks/bhondu_ai_colab.ipynb` Section 8.**
   - No cell can accidentally start training or overwrite checkpoints (Section 8 is safely commented out), though its markdown still reads like pre-Phase 6 notes.
6. **Colab notebook paths & `num_workers`.**
   - `configs/train_colab.yaml` points to `/content/drive/MyDrive/bhondu-ai/...` — verify those directories exist in Drive before training.
   - `train_colab.yaml` sets `num_workers: 2` (fine on Linux Colab; keep `0` on local Windows).
7. **SFT conversational tokens not in active tokenizer.**
   - `CONVERSATIONAL_SPECIAL_TOKENS = ("<|user|>", "<|assistant|>")` are reserved for future SFT tokenizer retraining and intentionally absent from the current pretraining tokenizer.

---

## D. Exact Files & Configurations Reviewed

- **Training engine:** `src/bhondu_ai/training/trainer.py`, `dataset.py`, `scheduler.py`, `checkpoint.py`, `__init__.py`
- **Model & tokenizer:** `src/bhondu_ai/model/transformer.py`, `src/bhondu_ai/tokenizer/bpe_tokenizer.py`, `tokenizer_config.py`, `data/tokenizer/tokenizer.json`
- **Generation, evaluation & RAG:** `src/bhondu_ai/generation/generator.py`, `inference.py`, `src/bhondu_ai/evaluation/evaluator.py`, `src/bhondu_ai/rag/answer.py`
- **Configs:** `configs/base.yaml`, `configs/model_small.yaml`, `configs/model_benchmark.yaml`, `configs/train_colab.yaml`, `src/bhondu_ai/config.py`
- **Notebook & docs:** `notebooks/bhondu_ai_colab.ipynb`, `docs/DATASET_LICENSING.md`, `docs/PHASE_11_HUMAN_LICENSING_REVIEW.md`, `docs/CONFIGURATION_AND_DATA_PIPELINE.md`, `docs/HYBRID_ARCHITECTURE.md`, `docs/RAG_IMPLEMENTATION.md`
- **Directories:** `data/raw/`, `data/processed/`, `data/tokenizer/`, `checkpoints/`

---

## E. Verified Compatibility Checks

| Check | Result |
| --- | --- |
| Vocab size across all YAML configs (`base`, `model_small`, `model_benchmark`, `train_colab`) | **PASS** — all `8000` |
| Special tokens across `tokenizer_config.py`, `config.py`, `base.yaml`, `tokenizer.json` | **PASS** — `("<\|pad\|>", "<\|unk\|>", "<\|bos\|>", "<\|eos\|>")` at IDs `256..259` |
| `data.block_size <= model.context_length` | **PASS** — `256 <= 256` (`128 <= 128` in `model_small.yaml`) |
| `model.d_model % model.n_heads == 0` | **PASS** — `128 % 4 == 0`, `384 % 6 == 0` |
| Data JSONL format (`pipeline.py` -> `load_token_ids_from_jsonl`) | **PASS** — both use `{"text": "..."}` UTF-8 JSONL |
| Tokenizer encode/decode safety (English, Hindi/Devanagari, Hinglish) | **PASS** — byte-level BPE with NFC-safe pretokenization |
| Checkpoint save/load compatibility (`Trainer` <-> `load_model_for_inference`) | **PASS** — shared `CHECKPOINT_FORMAT_VERSION = 1` & `config.model` dict |
| Generation safety with active vocab < model vocab | **PASS** — `generate_text()` masks logits `>= tokenizer.get_vocab_size()` |
| Scheduler (`cosine` / `linear` / `constant` + linear warmup) | **PASS** — unit tested in `test_trainer.py` |
| Notebook safety (accidental training or checkpoint overwrite) | **PASS** — Section 6 runs synthetic benchmark only; Section 8 is a harmless placeholder |
| Full test suite (`python -m pytest -q`) | **PASS** — `71 passed, 4 skipped in 4.80s` |
| Ruff (`python -m ruff check src tests`) | **2 pre-existing `I001` warnings** in untouched files only |

---

## F. Estimated T4 VRAM Requirements *(Estimates — Not Measured Benchmarks)*

*All figures below are analytical back-of-the-envelope estimates for NVIDIA T4 (**16 GB VRAM**). Always verify with `scripts/benchmark_gpu.py` on the real T4 before full training.*

For `configs/train_colab.yaml` (**1,844,352 params**, `d_model=128, n_layers=4, n_heads=4, ctx=256, vocab=8000, batch_size=16, precision=fp16`):
- **Model weights:** ~7.4 MB (FP32 master) / ~3.7 MB (FP16 autocast copy)
- **Gradients:** ~7.4 MB
- **AdamW states (m + v in FP32):** ~14.8 MB
- **Logits tensor (`16 × 256 × 8000 × 2–4 bytes`):** ~65–131 MB
- **Attention scores + activations (4 layers, `16 × 4 × 256 × 256`):** ~100–300 MB (rough upper bound)
- **CUDA context & allocator overhead:** ~300–600 MB
- **Estimated total peak VRAM:** **~0.5–1.2 GB** (leaves **>14 GB headroom** on a 16 GB T4).

For `configs/base.yaml` shape (**13,792,128 params**, `d_model=384, n_layers=6, n_heads=6, ctx=256, vocab=8000, batch_size=16, precision=fp16`):
- **Weights + Grads + AdamW states:** ~220 MB (FP32 master + m + v + grads)
- **Activations + Logits + overhead:** ~0.5–1.5 GB (estimate)
- **Estimated total peak VRAM:** **~1–2.5 GB** (comfortably fits on T4; measure first).

---

## G. Dataset & Tokenizer Readiness

- **Dataset:** **NOT READY** — no approved dataset recorded in `data/manifest.json`; `data/raw/` is empty.
- **Tokenizer:** **NOT READY for full training** — `data/tokenizer/tokenizer.json` has only `501` active tokens and must be retrained on the approved `train.jsonl` corpus (or raw approved text) to reach ~`8000` active tokens.
- **Note on `train_colab.yaml`:** `batch_size=16, grad_accum_steps=4` gives an effective batch of `64 × 256 = 16,384` tokens/step. `warmup_steps=500`, `max_steps=10000`, `lr=3e-4`, `min_lr=3e-5`, `precision=fp16` are reasonable starting defaults for a 1.84M–13.8M model, though `warmup_steps` and `max_steps` should be scaled to the actual approved corpus size once known.

---

## H. Recommended First Training Configuration

Start with **`configs/train_colab.yaml`** (`1.84M` params, `ctx=256`, `vocab=8000`, `fp16` on T4) as an initial **real-data smoke/baseline run** (e.g., `500–2,000` steps, evaluating every `100–250` steps and checkpointing every `250–500` steps) before scaling to `base.yaml` (`13.79M` params) or longer context windows (`512` / `1024`).

---

## I. Exact Actions Required Before Training

1. Complete personal legal sign-off on initial datasets using [PHASE_11_HUMAN_LICENSING_REVIEW.md](PHASE_11_HUMAN_LICENSING_REVIEW.md).
2. Create `data/manifest.json` from `data/manifest_template.json` and mark approved entries `approved`.
3. Download approved dataset(s) into `data/raw/` (or Google Drive).
4. Run `python -m bhondu_ai.data.prepare_data --input data/raw/<corpus>.txt --output data/processed/<run> --manifest data/manifest.json --dataset-category pretraining_text`.
5. Retrain `BPETokenizer` to `vocab_size=8000` on the approved training split and verify active token count.
6. Create a minimal `scripts/train.py` CLI wrapping `Trainer` + `build_dataloaders` + `verify_manifest_for_category` (and optionally add RNG state saving to `checkpoint.py`).
7. Commit local changes before running on Colab, verify `paths` in `configs/train_colab.yaml`, and run `scripts/benchmark_gpu.py` on the T4 first.

---

## J. Final First-Run Checklist

- [ ] `data/manifest.json` exists and passes `verify_manifest_for_category(..., "pretraining_text")`
- [ ] `train.jsonl`, `val.jsonl`, `test.jsonl`, `metadata.json` generated with 0 overlap
- [ ] `data/tokenizer/tokenizer.json` retrained on approved training data (~`8000` active tokens)
- [ ] Special tokens confirmed: `256=<|pad|>`, `257=<|unk|>`, `258=<|bos|>`, `259=<|eos|>`
- [ ] `scripts/train.py` CLI implemented and smoke-tested on CPU
- [ ] Colab T4 GPU benchmark run (`scripts/benchmark_gpu.py`) with FP16 stability confirmed
- [ ] Google Drive checkpoint directory verified and writable
- [ ] Local pytest suite passes (`python -m pytest -q`)
