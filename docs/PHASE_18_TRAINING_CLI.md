# Phase 18 — Training CLI & Checkpoint Reliability

This document describes the safe training entrypoint ([scripts/train.py](../scripts/train.py)) and the RNG reproducibility upgrade in [checkpoint.py](../src/bhondu_ai/training/checkpoint.py).

## 1. CLI Commands

### Dry-Run Validation (Default — Safe)
```powershell
python scripts/train.py --config configs/train_colab.yaml --base-config configs/base.yaml --manifest data/manifest.json
```
Without `--execute`, `scripts/train.py` validates every prerequisite, prints the resolved configuration and dataset window counts, and exits `0` **without creating a model or starting training**.

### Explicit Training Execution
```powershell
python scripts/train.py --config configs/train_colab.yaml --base-config configs/base.yaml --manifest data/manifest.json --execute
```

### Resume From an Existing Checkpoint
```powershell
python scripts/train.py --config configs/train_colab.yaml --base-config configs/base.yaml --manifest data/manifest.json --resume checkpoints/checkpoint_step_1000.pt --execute
```

## 2. Manifest & Prerequisite Validation

Before either dry-run or execution proceeds, `validate_training_prerequisites()` verifies:
1. `ProjectConfig` loads cleanly and passes `validate()`.
2. `data/manifest.json` exists, is valid JSON, and passes `require_approved=True` for **all three** split categories:
   - `pretraining_text`
   - `validation_data`
   - `test_data`
3. `train.jsonl`, `val.jsonl`, and `test.jsonl` exist, use `.jsonl`, and contain valid non-empty records with enough tokens for `seq_len + 1`.
4. `BPETokenizer` loads cleanly and `tokenizer.get_vocab_size() <= model.vocab_size`.
5. If `--resume` is passed, the checkpoint file exists.
6. If `checkpoint_dir` already contains `.pt` files and neither `--resume` nor `--allow-existing-checkpoints` is set, execution refuses to run so existing checkpoints are **never silently overwritten**.

## 3. Checkpoint RNG Reproducibility

- `save_checkpoint(..., save_rng_state=True)` captures:
  - Python `random.getstate()`
  - NumPy `np.random.get_state()` *(if NumPy is installed)*
  - PyTorch CPU `torch.get_rng_state()`
  - PyTorch CUDA `torch.cuda.get_rng_state_all()` *(if CUDA is available)*
- `load_checkpoint(..., restore_rng_state=True)` restores every available state safely and reports `"rng_state_restored": bool` in the returned metadata dictionary.
- **Backward compatibility:** `CHECKPOINT_FORMAT_VERSION` remains `1`. Older checkpoints lacking `"rng_state"` load cleanly with `"rng_state_restored": False`.

## 4. Known Limitations

- **Exact GPU determinism** is not guaranteed across different hardware/CUDA versions even with restored RNG states.
- **DataLoader mid-epoch iterator position** is not yet serialized; resuming replays from the start of the saved epoch while preserving step, epoch, optimizer, scheduler, scaler, and RNG states.
- **No real `data/manifest.json` or approved corpus exists yet**, so real `--execute` runs remain blocked until human licensing approval and tokenizer retraining are complete.
