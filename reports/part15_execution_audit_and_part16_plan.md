# Bhondu AI — Part 15 Executed GPU Audit & Part 16 Conversational Direction

**Executed Kaggle Notebook:** `bhondu-ai_(5).ipynb` (`code_version = part15.0`)
**Run ID:** `bhondu_v1_part15_20261228_102158`
**Hardware:** Tesla T4 (`CC=(7, 5)`, `AMP=torch.float16`, `HF_TOKEN=True`)
**Private HF Backup:** `mouktik6782/Bhondu-AI/bhondu_v1_part15_20261228_102158`
**KV-Cache Parity:** `max_abs_logit_diff = 5.722e-06` (`VERIFIED=True`)
**Train/Infer `<|eos|>` Parity:** `PASS` (exact token-by-token prefix match)

---

## 1. Part 15 Verified GPU Results

### Phase 1 — Controlled `<|eos|>` Diagnosis (`part13_sft_best`, zero retraining)
| Mode | 36-turn v1 Score | `stale_repeats` | `neural_abst` | `guard_abst` |
|---|---:|---:|---:|---:|
| `p14_format_no_eos__raw` | 1/36 (2.8%) | 15 | 0 | 0 |
| **`p15_eos_fixed__raw`** | **8/36 (22.2%)** | **3** *(5× drop)* | 1 | 0 |
| `p15_eos_fixed__memory` | 11/36 (30.6%) | 2 | 0 | 4 |

### Phase 2 — Controlled 5-Example Overfit Proof
- Loss: `1.4948 → 0.0008`
- Exact greedy matches: **`5/5`** (`ov_fact`, `ov_mem`, `ov_corr`, `ov_json`, `ov_hi`) — **`PASSED=True`**
- **Conclusion:** Training pipeline, masking, `<|eos|>`, optimizer, and save/reload are verified clean.

### Phase 3 — Dataset Snapshot (Cell 7)
- Splits: `train=5,287`, `val=407`, `test=411` (`dropped: tr=21, va=5, te=0`)
- Cleaning drops: `too_verbose_drop=558`, `cliche_or_sorry_drop=49`, `script_or_empty_drop=16`
- Hinglish in train: `584`
- Raw supervised tokens: `en_human=349,378 (54.7%)`, `en_multiturn=265,595 (41.6%)`, `hi_retention=23,556 (3.7%)`
- Effective post-upsample tokens: `en_human=349,378 (38.6%)`, `en_multiturn=531,190 (58.8%)`, **`hi_retention=23,556 (2.6%)`**

### Phase 4 — Controlled Training Branches (Cell 8, `lr=1.0e-5`, `1.0` epoch, `193` steps)
- **Branch B (`p15_from_part13_sft_best`, parent `6e20f428df4a`):**
  - Base: `bal=2.8776 (en=2.4535/hi=3.8673)`, `INLOOP_GREEDY=8/20`
  - Step 193: `bal=2.8539 (en=2.441/hi=3.816)` *(loss improved smoothly)*, `INLOOP_GREEDY=5/20` *(dropped)* → saved `best_val_loss`
- **Branch C (`p15_from_part11_best`, parent `4af45392cd97`):**
  - Base: `bal=2.8196 (en=2.4326/hi=3.7227)`, `INLOOP_GREEDY=1/20`
  - Step 40: `bal=2.8408`, `INLOOP_GREEDY=4/20` → saved `best_skills`, early-stopped at step 193.

### Phase 5 — Strict Fair Re-Evaluation (Cell 9 — Raw Base Weights Only)
| Checkpoint | EN PPL | HI PPL | EN-20 | IL-20 | EVAL-210 | DIAG-110 | Hall. Fail (210) | Abst. (210) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `part11_best` | 11.65 | 42.24 | 4/20 | 3/20 | 41/151 | 24/80 | 11 | 6/17 |
| **`part13_sft_best`** | 11.87 | 48.36 | 8/20 | **7/20** | 70/151 | **40/80** | 6 | 11/17 |
| **`part13_dpo`** *(Cell 10 winner)* | 11.91 | 48.05 | 6/20 | 6/20 | **71/151** | **40/80** | **2** | **15/17** |
| `part14_best_skills` | 11.89 | 43.62 | 2/20 | 4/20 | 35/151 | 21/80 | 14 | 3/17 |
| `part14_best_val_loss` | **11.69** | **41.51** | 3/20 | 2/20 | 44/151 | 22/80 | 12 | 5/17 |
| `p15_from_part11_best__best_skills` | 11.79 | 43.68 | 2/20 | 3/20 | 37/151 | 24/80 | 14 | 3/17 |
| `p15_from_part13_sft_best__best_val_loss` | 11.76 | 45.67 | **10/20** | 5/20 | 63/151 | 38/80 | 9 | 8/17 |

### Phase 6 — Final 36-Turn Stress Tests (`part13_dpo`, Cell 11)
| Test | `raw_baseline` | `memory` | `stale` (raw → mem) | `neural_abst` / `guard` (mem) | All Gates |
|---|---:|---:|---:|---:|---|
| `v1` | 9/36 (25.0%) | 14/36 (38.9%) | 3 → 1 | 0 / 4 | `False` |
| `v2` | 11/36 (30.6%) | 12/36 (33.3%) | 5 → 4 | 0 / 2 | `False` |
| `v3` | 5/36 (13.9%) | 11/36 (30.6%) | 8 → 1 | 0 / 4 | `False` |

**RAG Status:** `UNAVAILABLE_0_VERIFIED_DOCS (skipped_pending=92, allow_unverified=False)`.
**Release Status:** `RAW_BASE_READY=False`, `APP_LAYER_MEMORY_READY=False`, `RAG_AVAILABLE=False`.

**Root Diagnosis Proven:** `p15_from_part13_sft_best` improved `bal`, `EN_PPL`, `HI_PPL`, and `EN-20` (`10/20`), yet lost `abstention` (`11/17 → 8/17`) and `EVAL-210` (`70 → 63/151`) because the training mix (`oasst`/`aya`/`qasc`/`csqa`) had **no new behavioral/abstention/context-use/correction data** and only **2.6%** effective Roman Hinglish tokens.

---

## 2. Locked Part 16 Direction — Build a Real Conversational AI (Raw Model Only)

**One Goal:** Make Bhondu genuinely conversational **using only its own weights and ordinary conversation history** — **NO** structured memory, **NO** RAG, **NO** hidden abstention guards, **NO** deterministic answer substitution.

### Six Core Capabilities
1. Understand how people actually ask questions (direct, indirect, incomplete, informal, misspelled, conversational).
2. Hold a natural conversation (follow-ups, topic continuity, natural transitions).
3. Understand context directly from the model's context window (no external memory DB).
4. Reduce hallucinations (admit uncertainty, correct false premises, never invent private info).
5. Know when to ask clarifying questions (when info is missing) vs answer directly (when clear).
6. Natural English and Roman Hinglish (including code-switching, no mechanical translation).

### Training Strategy
- Build an **original, human-reviewed pilot dataset of 300–500 diverse conversations** (zero template spam!) covering:
  - Natural dialogue, question paraphrasing, follow-ups, topic continuity, context utilization, clarification, verified factual answers, uncertainty/abstention, corrections, instruction following (JSON/bullets/exact words), natural EN & Roman Hinglish, social conversation.
- Expand later based on measured deficiencies.

### Part 16 Experiment Sequence
1. Preserve Part 15 `<|eos|>` inference fix + verify prompt/context/truncation baseline.
2. Build & validate approved 300–500 conversation EN + Roman Hinglish pilot dataset.
3. Run capability learning tests (follow-ups, context references, clarification, abstention, generalization).
4. Controlled SFT comparing **`part13_sft_best`** vs **`part13_dpo`** (optional **`part11_best`** control) on the exact same new dataset.
5. Strict **raw-model-only** evaluation: 5-turn, 10-turn, 20-turn, 36-turn (`v1`/`v2`/`v3`), unseen questions, ambiguity/clarification, unknown info, Roman Hinglish, topic switching.
6. Promote only the checkpoint improving raw conversation without factual/instruction/hallucination regressions.

### Part 16 Raw-Model Release Targets
- Raw 36-turn conversation: **`≥ 27/36`**
- Basic factual QA: **`≥ 80%`**
- Instruction following: **`≥ 80%`**
- Context utilization: **`≥ 80%`**
- Clarification quality: **`≥ 80%`**
- Unknown private info: **0 invented answers**
- Current-message truncation: **`0`**
- Generation errors: **`0`**
- Stale response repetitions: **`≤ 1`**

### Explicitly Out of Scope in Part 16
- More memory engineering
- More RAG infrastructure
- More generic scraped datasets
- Blind CPT / inadequate DPO
- Scaling parameter count without evidence
- Blind decoding sweeps
- Optimizing solely for perplexity
- Benchmark-specific hardcoding
