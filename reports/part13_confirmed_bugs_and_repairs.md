# Bhondu AI Part 13 — Confirmed Bugs & Repairs Report

**Date:** `2026-12-27`  
**Recoverable Backups Saved:** `backups/pre_part13_repair/` (`trainer.py.bak`, `transformer.py.bak`, `evaluator.py.bak`, `generator.py.bak`, `app.py.bak`)  
**Historical Notebooks Preserved Untouched:** Parts 2–12 (`.ipynb` files verified intact).  
**Production Tokenizer Preserved Untouched:** `tokenizer_8k.json` (`vocab=8192`, `sha256=5201306d0eb08075...`).

## Confirmed Bugs Fixed

### 1. Part 12 Notebook — Step-1 Checkpoint Lock (`CRITICAL`, Confirmed in Executed Logs)
- **Where:** Executed `bhondu-ai (1).ipynb` Cell 7 / `scripts/build_part12_notebook.py`.
- **What:** `best.pt` (`d009e7dc`) saved at **step 1/409 (`lr=6.25e-7`, `bal=2.7921`)**; all 516 subsequent steps were discarded because `part8` val loss rose `+0.007` as new data entered. Stage 2 early-stopped without saving.
- **Fix (in Part 13):** Post-warmup gate (`step_i >= warm_steps`), separate `best_val_loss.pt` and `best_skills.pt`, dual selection using held-out `INLOOP-20` + bounded PPL guard (`en<=1.15×`, `hi<=1.25×`).

### 2. Part 12 / 11 Notebook — Non-Contiguous `.view(-1)` Crash (`HIGH`, Confirmed in Executed Logs)
- **Where:** Part 11 Cell 6 CPT (`bt[:, 1:]`).
- **What:** `RuntimeError: view size is not compatible... Use .reshape(...) instead`. Zero CPT ran in Parts 11 & 12.
- **Fix:** `.reshape(-1)` verified in `BhonduLLM.forward()`, Stage 0 CPT Cell 9, Cell 4 regression test, and `src/bhondu_ai/model/transformer.py`.

### 3. `bhondu-hf-space/app.py` — 3 Confirmed Bugs (`CRITICAL`/`HIGH`)
- **Bug 3a:** Line 259 threw away `history` completely (stateless single-turn chat!). **Fix:** Turn-boundary-aware multi-turn history builder keeping current user turn intact within `block_size - max_new_tokens`.
- **Bug 3b:** `ByteBPETokenizer.encode()` allowed raw `<|assistant|>` / `<|eos|>` inside user messages (prompt injection). **Fix:** Added `allow_special_tokens=False` for user text; stripped all 4 stop tokens on output.
- **Bug 3c:** `RMSNorm.forward()` computed `pow(2)/rsqrt` directly in `float16`. **Fix:** Upcast reduction to `float32`, then cast back to `x.dtype` (zero `state_dict` change!).

### 4. `src/bhondu_ai/training/trainer.py` — 4 Confirmed Bugs (`HIGH`/`MEDIUM`)
- Weighted microbatch train & val losses by `targets.numel()` (including padding!) instead of non-ignored target tokens. **Fixed.**
- Checked `torch.isfinite(param.grad)` *before* `scaler.unscale_()` (crashes on benign FP16 overflow). **Fixed.**
- Called `self.scheduler.step()` even when `GradScaler` skipped `optimizer.step()`. **Fixed** via `scaler.get_scale() < old_scale`.
- Applied `weight_decay` to 2D embedding tensors. **Fixed** (`embedding` / `tok_emb` excluded).

### 5. `src/bhondu_ai/model/transformer.py` — 2 Confirmed Bugs (`MEDIUM`)
- All-masked attention query row yielded `F.softmax(all -inf) = NaN` (contaminates backward). **Fixed** with `all_masked` zero-fill guard.
- Used `.view(...)` instead of `.reshape(...)` in cross-entropy loss. **Fixed.**

### 6. `src/bhondu_ai/evaluation/evaluator.py` — 1 Confirmed Bug (`MEDIUM`)
- Counted `targets.numel()` instead of non-ignored tokens; lacked optional `pad_token_id` parameter. **Fixed** (backwards-compatible default `None`).

### 7. `src/bhondu_ai/generation/generator.py` — 1 Confirmed Bug (`HIGH`)
- Applied `_apply_repetition_penalty` and `_ban_repeated_ngrams` to **ALL `input_ids` (including user prompt tokens!)**, suppressing echoing user facts like names/colors/JSON keys. **Fixed** to slice `input_ids[:, prompt_len:]` (generated tokens only) and fixed `generated_count`.

### 8. Part 12 Evaluation & Conversation Truncation Bugs (`HIGH`)
- `part12_evaluation.py` + `part12_en20_baseline.json` gave false positives (`"Los Angeles, France"`, `"Say goodbye to the sun"`, `"list of all my phone numbers"`, `"I don't have the ability to..."`). **Fixed** in `part13_evaluation.py` + `part13_en20_baseline.json` (original Part 12 files preserved untouched).
- Part 12 Cell 9/10 sliced raw tokens `[-(block_size-160):]` mid-header with room mismatch (`352` vs `332`). **Fixed** in `scripts/bhondu_conversation.py`.
- Part 12 `BAD_ASST_RE` missed `"I'm sorry, but I don't have access..."` / `"don't have the ability to"`. **Fixed** in Part 13 Cell 8 (`16` dropped vs `9`).

## Architectural Mismatch Documented (NOT Changed — Intentional)
- Legacy `src/bhondu_ai/model/transformer.py` (`LayerNorm`, `GELU`, learned pos emb) and `src/bhondu_ai/tokenizer/bpe_tokenizer.py` (bytes `0..255`, special `256..259`, 2-tuple merges) **differ completely** from production `BhonduLLM` (`26L/512D/GQA/RoPE/SwiGLU/RMSNorm`) and `tokenizer_8k.json` (special `0..3`, bytes `4..259`, 3-tuple merges). Left separate deliberately to avoid breaking legacy tests or production checkpoints.

## Honest Validation Status
- **Local Windows (Python `3.11.9`, no `torch`/CUDA):** All 5 repaired `.py` files **AST-valid**; `scripts/validate_part13.py`: **`PASS=36 | FAIL=0`**; cross-cell undefined names: **`[]`**.
- **Not Executed Locally:** PyTorch runtime unit tests (`pytest`), CUDA FP16 `RMSNorm` / `GradScaler` execution, and Kaggle T4 training/eval. All must run on Kaggle T4 (Cells 4, 5, 9, 10).
