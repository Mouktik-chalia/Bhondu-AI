# Phase 36 — Checkpoint and Generation Audit

**Date:** 2026-12-24  
**Checkpoint audited:** `experiments/local_smoke_chat/checkpoint.pt` (step `150`, epoch `0`)  
**Tokenizer audited:** `data/tokenizer/tokenizer.json` (`vocab_size = 501`)  
**Conclusion:** **NO implementation bug found** in checkpoint loading, causal masking, input-target shifting, tokenizer ID alignment, or decoding. Incoherent output is caused entirely by extreme **undertraining** (`150` steps ≈ `1.09` epochs), **tiny model capacity** (`474,368` params), **near-byte tokenizer** (`501` tokens, `1.27` chars/token), and **small corpus** (`999` synthetic rows).

## 1. Checkpoint Audit

| Check | Measured Value | Status |
| --- | --- | :---: |
| Format version | `1` (matches `CHECKPOINT_FORMAT_VERSION`) | PASS |
| Step / Epoch | `150` / `0` | PASS |
| Model config | `vocab_size=501`, `context_length=128`, `n_layers=2`, `n_heads=4`, `d_model=128`, `dropout=0.1`, `bias=False`, `use_weight_tying=True` | PASS |
| Parameter count | `474,368` | PASS |
| NaN / Inf tensors | `0` NaN / `0` Inf | PASS |
| `token_embedding.weight` shape | `(501, 128)` | PASS |
| `lm_head.weight` shape | `(501, 128)` | PASS |
| Optimizer state keys | `['state', 'param_groups']` (1 group) | PASS |
| Tokenizer special token IDs | `pad=256`, `unk=257`, `bos=258`, `eos=259` | PASS |
| Checkpoint metadata | `experiment=local_smoke_chat`, `approved_for_commercial_use=False`, `data_source=data/audits/hinglish/phase33/accepted_records.jsonl` | PASS |

## 2. Training Audit

- **Dataset used:** `data/audits/hinglish/phase33/accepted_records.jsonl` (`999` curated synthetic Roman Hinglish records, `141,289` encoded tokens including EOS separators).
- **Formatting:** Each record is `"User: ...\nAssistant: ..."` followed by `eos_token_id = 259`.
- **Input-target shifting:** `x = data_tensor[s : s + 128]`, `y = data_tensor[s + 1 : s + 1 + 128]` (exact next-token shift).
- **Causal mask verification:** Modifying token position `4` (`50 → 99`) produced:
  - Max logit diff at positions `0..3`: **`0.0`** (strictly causal)
  - Max logit diff at position `4`: **`12.5599`**
- **Training loss history (logged during smoke run):**
  - Step `1`: `6.2162` (`≈ ln(501) = 6.2166`)
  - Step `30`: `3.7829`
  - Step `60`: `3.4346`
  - Step `90`: `3.3860`
  - Step `120`: `3.1883`
  - Step `150`: `3.1519`
- **Loss vs. random initialization (fixed 8×128 sample from training data):**
  - Random init: **`6.1840`**
  - Checkpoint step `150`: **`3.0402`** (`-3.14` nats improvement)

## 3. Inference Audit (`scripts/chat.py` & `generator.py`)

- **Prompt format:** `f"User: {user_msg}\nAssistant:"` — matches training format exactly.
- **EOS stopping:** `tokenizer.eos_token_id = 259` matches training EOS separator (`259`).
- **Vocab clamping:** `generate_text()` passes `valid_vocab_size = tokenizer.get_vocab_size() = 501`.
- **Decoding controls:** Greedy (`temperature=0.0`), temperature scaling, `top_k`, `top_p`, and `seed` all work as designed.
- **Observation (missing feature, not a bug):** `generator.py` does not currently implement a `repetition_penalty`, so greedy decoding at step 150 loops on `" ha ha ha ..."`.

## 4. Controlled 4-Prompt Evaluation

| Prompt | Checkpoint Greedy (`temp=0.0`) | Checkpoint Sample (`temp=0.7, top_p=0.9, top_k=40, seed=42`) | Random Init Greedy |
| --- | --- | --- | --- |
| `Hello` | `" ha sssssi ha ha ha ha ha ha ha "` | `" sser: si l ssi p sssse."` (EOS=True) | `"::::रररररररररररररररर"` |
| `What is your name?` | `" ha ha ha ha ha ha ha ha ha sssi"` | `" sser: sicl sss p ssssser: m ssistan"` | `":::"` |
| `Explain gravity in simple words.` | `" ha ha ha ha si ha ha ha ha ha h"` | `" sser: sic ss s kot: de."` (EOS=True) | `"::::::::::::::::::::"` |
| `Bhai kya haal hai?` | `" ha ha ha sistant: ha ha ha ha ha "` | `" sser: siclt: h p sssistant: simo n"` | `":"` |

**Interpretation:**
- The checkpoint is **measurably better than random** (dropped loss from `6.18 → 3.04`, emits ASCII/Latin characters, punctuation, `.` + EOS, and partial structural tokens like `sistant:`).
- The checkpoint has **NO conversational understanding** at step 150.

## 5. Confirmed Root Causes & Remaining Blockers

1. **Severe undertraining:** `150` steps × `8` × `128` = `153,600` token exposures (`1.09` epochs).
2. **Tiny model capacity:** `474K` params (`2` layers, `d_model=128`).
3. **Near-byte tokenizer:** `501` active tokens (`1.27` chars/token), forcing character-level prediction.
4. **Small training corpus:** `999` synthetic rows (`~28K` words).
5. **No repetition penalty** in `generator.py` (optional future enhancement).

## 6. Fixes Applied

- **Zero code bugs found** in Transformer, checkpoint, tokenizer, or generation code — no artificial patches applied.
- Added regression tests in `tests/test_phase36_audit.py` verifying causal masking, finite checkpoint weights, embedding/head dimensions, and special token alignment.
- Preserved `experiments/local_smoke_chat/checkpoint.pt`, `data/tokenizer/tokenizer.json`, and `data/manifest.json` untouched.
