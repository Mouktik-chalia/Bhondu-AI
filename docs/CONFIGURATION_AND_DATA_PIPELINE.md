# Bhondu AI — Configuration & Data Pipeline Strategy

This document records the canonical configuration alignment established in Phase 9.

## 1. Vocabulary Size Strategy

- **Target vocabulary size:** `8000` across `base.yaml`, `model_small.yaml`, `model_benchmark.yaml`, `train_colab.yaml`, `BPETokenizerConfig`, and `ProjectConfig`.
- **Why `8000` instead of `4096` or `8192`?**
  - Matches the existing Colab benchmark preset (`model_benchmark.yaml`), training preset (`train_colab.yaml`), `BPETokenizerConfig`, and the target stored in `data/tokenizer/tokenizer.json`.
  - Allows small local presets (`model_small.yaml`) to share the exact same tokenizer artifact while scaling down only Transformer dimensions (`d_model`, `n_layers`, `n_heads`, `context_length`, `batch_size`).
- **Active vocabulary vs. model embedding capacity:**
  - `tokenizer.get_vocab_size()` is the count of **active token IDs** (`256` raw bytes + `len(special_tokens)` + learned merges). The current sample artifact `data/tokenizer/tokenizer.json` has `501` active tokens because it was trained on a tiny corpus.
  - `model.config.vocab_size` (`8000`) is the size of `token_embedding` and `lm_head`.
  - **Safety invariant:** `tokenizer.get_vocab_size() <= model.config.vocab_size` is enforced during checkpoint inference (`load_model_for_inference`), and `generate_text()` passes `valid_vocab_size=tokenizer.get_vocab_size()` to `generate_tokens()` so logits at unused IDs (`>= active_vocab_size`) are masked to `-inf` and the model cannot emit undecodable token IDs.

## 2. Special Token Strategy

Single source of truth: `DEFAULT_SPECIAL_TOKENS` in `src/bhondu_ai/tokenizer/tokenizer_config.py`, imported by `src/bhondu_ai/config.py` and mirrored in `configs/base.yaml`.

| Token ID | Token | Role |
| ---: | --- | --- |
| `0..255` | raw UTF-8 bytes | Lossless byte-level fallback for all Unicode text (English, Hindi/Devanagari, punctuation, symbols) |
| `256` | `<|pad|>` | Padding token |
| `257` | `<|unk|>` | Unknown token fallback |
| `258` | `<|bos|>` | Beginning-of-sequence token |
| `259` | `<|eos|>` | End-of-sequence token (used for generation stopping) |

- Reserved for future SFT tokenizer retraining: `CONVERSATIONAL_SPECIAL_TOKENS = ("<|user|>", "<|assistant|>")`. They are **not** included in the active pretraining tokenizer yet to avoid altering existing token IDs.
- `ProjectConfig.validate()` enforces no duplicate special tokens and confirms all four canonical tokens are present.

## 3. Three-Way Dataset Split Strategy

Default ratios in `DataConfig` and `configs/base.yaml`:
- **Training (`train.jsonl`):** `80%` (`0.8`)
- **Validation (`val.jsonl`):** `10%` (`0.1`)
- **Held-out Test (`test.jsonl`):** `10%` (`0.1`)

Pipeline order (`DatasetPreparationPipeline.run_splits()`):
1. Load raw UTF-8 text read-only (`load_raw_texts`).
2. Normalize line endings, apply Unicode **NFC** normalization (preserving Hindi/Devanagari combining marks), strip control characters (`normalize_text`).
3. Filter empty and invalid records (`filter_texts`).
4. Remove **exact duplicates before splitting** (`deduplicate_exact`) so no duplicate can leak across splits.
5. Deterministically shuffle with `seed` and split into `train`, `val`, and `test` (`split_train_val_test`), guaranteeing zero overlap and non-empty active splits.
6. Export `train.jsonl`, `val.jsonl`, `test.jsonl`, and `metadata.json` with full split counts, character counts, ratios, seed, and `min_length`.

## 4. Dataset Manifest Integration

`src/bhondu_ai/data/manifest.py` provides `verify_manifest_for_category()`, invoked by `python -m bhondu_ai.data.prepare_data --manifest data/manifest.json --dataset-category pretraining_text`.

- Pending (`pending_review`), rejected, unknown-license, or prohibited-for-AI/ML entries are rejected before data preparation begins.
- `pretraining_text` and `sft_conversations` remain strictly separated by category.

## 5. Retraining the Tokenizer (Future Step)

Once an approved corpus is recorded in `data/manifest.json` and placed in `data/raw/`, retrain the tokenizer with:

```powershell
python -m bhondu_ai.tokenizer.train_tokenizer --corpus data/raw/<approved_corpus>.txt --output data/tokenizer --vocab-size 8000 --min-frequency 2 --seed 42
```

Verify the resulting `data/tokenizer/tokenizer.json` reaches ~`8000` active tokens (matching `model.vocab_size`) and preserves all four canonical special tokens (`256..259`).

## 6. How Future Training Consumes the Three Splits

- `train.jsonl` -> training `DataLoader` via `load_token_ids_from_jsonl()` + `TokenSequenceDataset`.
- `val.jsonl` -> periodic evaluation during training (`Trainer.evaluate` / `evaluate_model`) for checkpoint selection and learning-rate / hyperparameter tuning.
- `test.jsonl` -> untouched until final evaluation of a chosen checkpoint using `scripts/evaluate.py --checkpoint <path> --data data/processed/<run>/test.jsonl`.
