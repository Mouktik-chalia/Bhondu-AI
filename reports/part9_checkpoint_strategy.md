# Bhondu AI V1 Part 9 — Zero-Data-Loss Checkpoint & Recovery Strategy

Designed specifically to prevent the two real failures observed in Part 8:
1. **Kaggle Draft Session expiration** losing `bhondu_v1_part8_best.pt` overnight (2026-12-27).
2. **PyTorch 2.6+ `UnpicklingError`** when loading `resume`/`latest` checkpoints containing NumPy RNG/permutation arrays with `weights_only=True`.

## 1. Strict Separation of Roles (`checkpoints/part9/`)
- **`bhondu_v4_best_source_backup.pt`** (+ `source_manifest.json`): Immutable verified copy of the 33.7M V4 source checkpoint taken before any migration/training. Never modified.
- **`best.pt`**: Updated ONLY when validation loss strictly improves (`val_loss < previous_best_val`). Refuses worse overwrites via `ValueError`.
- **`latest.pt`**: Most recent evaluated step weights + primitive config/step/val_loss metadata.
- **`resume.pt` + `resume_meta.json`**: Split serialization!
  - `resume.pt` contains **ONLY** PyTorch tensors and pure primitive dicts (`model`, `opt`, optional `scaler`, `config`) so `torch.load(..., weights_only=True)` ALWAYS succeeds without unsafe pickle loading.
  - `resume_meta.json` stores JSON-safe non-tensor resume state (`global_step`, `stage`, `stage_idx`, `step_in_stage`, `best_val`, `resume_pt_sha256`, `saved_at`).
- **`final.pt`**: Created **ONLY** via explicit manual call `promote_to_final("best")` (or `"latest"`) after inspecting Cell 9 eval scores and Cell 10 live demo. Never auto-overwritten.
- **`checkpoint_manifest.json`**: Tracks bytes, SHA-256, role, step, val_loss, and `verified_weights_only_load` status for every saved file.

## 2. Atomic Write Protocol
Every save performs:
1. Write to `<path>.tmp`.
2. `flush()` + `os.fsync()`.
3. `os.replace(<path>.tmp, <path>)` (atomic POSIX rename).
4. Reopen strictly with `torch.load(path, map_location="cpu", weights_only=True)` and verify payload dict contains `"model"`.
5. Compute SHA-256 and atomically update `checkpoint_manifest.json`.

A mid-write crash or VM kill leaves the previous intact checkpoint untouched.

## 3. Multi-Layer External Backup (Cell 12)
1. **Verified Kaggle `FileLink` Downloads:** Displayed only for files that exist and pass SHA-256 verification.
2. **Verified Reports & Manifests ZIP:** Created and integrity-checked via `zipfile.testzip()`.
3. **Optional Private Hugging Face Hub Backup:** Controlled by `ENABLE_PRIVATE_HF_BACKUP = False` and `HF_BACKUP_REPO_ID`. Reads `HF_TOKEN` strictly from **Kaggle Secrets** (`kaggle_secrets.UserSecretsClient`), verifies `repo_info.private == True` (refuses public repos!), never logs/writes tokens, and leaves all local Kaggle outputs intact on upload error.
4. **Always use Kaggle `Save Version` (Run & Save)** before closing a session with trained checkpoints!
