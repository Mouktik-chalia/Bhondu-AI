# Bhondu AI — Part 14 Execution Audit & Part 15 Prevention Checklist

**Source Notebook:** `bhondu-ai_(4).ipynb` (`code_version = part14.3`)
**Run ID:** `bhondu_v1_part14_20261228_023712`
**Hardware:** 2× Tesla T4 (CC 7.5, FP16 AMP, 15.64 GB VRAM)
**Tokenizer SHA-256:** `5201306d0eb08075c17a795e69082ce9c2c60eed49315b4b817b63ca59b282c0` (8192 vocab, 6/6 round-trips PASS)
**KV-Cache Check:** PASS (`max_abs_logit_diff = 4.768e-06`)
**Private HF Backup:** `mouktik6782/Bhondu-AI/bhondu_v1_part14_20261228_023712` (10 files + post-stress JSON/ZIP uploaded)

---

## 1. Executive Verdict

- **ALL release gates FAILED:** `RAW_BASE_READY = False`, `APP_LAYER_MEMORY_RAG_READY = False`, `HUMAN_REVIEW = PENDING`.
- **Part 14 training regressed badly vs Part 13** on every behavioral benchmark (`EVAL-210`, `DIAG-110`, `EN-20`, `INLOOP-20`).
- **Cell 14 did NOT evaluate Part 14 checkpoints.** Cell 12 rejected both `part14_best_skills` (`22/80` DIAG-110) and `part14_best_val_loss` (`27/80` DIAG-110), and selected **`part13_sft_best`** (`6e20f428df4acaab`, `41/80` DIAG-110).
- **RAG contributed ZERO:** `ALLOW_EXPERIMENTAL_UNVERIFIED_RAG = False` excluded all **92/92** pending KB facts (`RAG loaded=0`, `rag=[]` on every turn). `memory` and `memory_rag` produced identical scores everywhere.
- **Most of the `raw_baseline` → `memory_rag` jump came from a hardcoded Python `abstention_guard` rule and regex false positives**, not from the neural network or RAG.

---

## 2. Verified Benchmark Scoreboard

### Cell 11 — Raw Base Weights Only (locked `BASELINE_DECODING`, `max_new_tokens=180`, `temp=0.45`, `top_k=32`, `top_p=0.9`, `rep_pen=1.12`, `no_repeat_ngram=3`)

| Checkpoint | EN PPL | Roman HI PPL | EN-20 (strict) | INLOOP-20 | EVAL-210 (auto/151) | DIAG-110 (auto/80) | Halluc. Fail (210) | Abstention (210) | Clichés (210) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `part11_best` *(P14 actual parent)* | 11.66 | 42.24 | 6/20 (30.0%) | 4/20 | — | — | — | 0/3 *(EN-20)* | 5 *(EN-20: `i'm sorry` 3×)* |
| `part12_sft_best` | **11.53** | 50.33 | 4/20 (20.0%) | 0/20 | — | — | — | 1/3 *(EN-20)* | 4 *(EN-20: `i'm sorry` 4×)* |
| `part12_dpo` | 11.54 | 50.08 | 3/20 (15.0%) | 2/20 | — | — | — | 0/3 *(EN-20)* | 4 *(EN-20: `i'm sorry` 3×)* |
| **`part13_sft_best`** *(selected for Cell 14)* | 11.89 | 48.36 | **8/20 (40.0%)** | **7/20** | 64/151 (42.4%) | **41/80 (51.2%)** | 6/151 (4.0%) | 11/17 | **0** |
| `part13_dpo` | 11.92 | 48.05 | 5/20 (25.0%) | 5/20 | **68/151 (45.0%)** | 38/80 (47.5%) | **3/151 (2.0%)** | **14/17** | **0** |
| `part14_best_skills` *(step 40)* | 11.91 | 43.62 | 4/20 (20.0%) | 5/20 | 42/151 (27.8%) | 22/80 (27.5%) | 15/151 (9.9%) | 2/17 | 31 (`i'm sorry` 24×) |
| `part14_best_val_loss` *(step 240)* | 11.70 | **41.51** | 3/20 (15.0%) | 3/20 | 35/151 (23.2%) | 27/80 (33.8%) | 15/151 (9.9%) | 2/17 | 27 (`i'm sorry` 27×) |

**Part 13 DPO finding:** `part13_dpo` raised `EVAL-210` (`64→68/151`) mainly by refusing more (`top2w="i don't"` 15×, `honesty 11→14/15`, `abstention 11→14/17`), while hurting `INLOOP-20` (`7→5`), `EN-20` (`8→5`), `DIAG-110` (`41→38`, `explanation 3→0/10`), and `factual_qa` (`4→3/15`). Stricter Part 14 `EN-20` checks also confirmed Part 13's manifest suspicion (`11/20` inflated → `5/20`).

**Part 14 partial bright spot:** `part14_best_val_loss` achieved best **Roman HI PPL** (`41.51`) and higher `DIAG-110` `factual_qa` (`6/10` vs `3/10` for `part13_sft_best`), proving the approved QA mix helps raw knowledge/Hinglish perplexity — but without targeted behavioral data, formatting (`0/15` on `EVAL-210`), empathy (`0/8` for `best_skills`), and honesty (`2/15`) collapsed.

### Cell 11 — Separate App-Layer Summary (`memory` == `memory_rag`, because KB had 0 loaded docs)

| Model + Mode | EN-20 | DIAG-110 (auto/80) | Halluc. Fail (EN-20) | Abstention (EN-20) |
|---|---:|---:|---:|---:|
| `part13_dpo` + `memory` / `memory_rag` | 6/20 | 34/80 | 1 | 3/3 |
| `part14_best_skills` + `memory` / `memory_rag` | 6/20 | 26/80 | 0 | 3/3 |
| `part14_best_val_loss` + `memory` / `memory_rag` | 5/20 | 30/80 | 0 | 3/3 |

*(Note: Adding `memory` lowered `part13_dpo`'s `DIAG-110` from `38/80` raw to `34/80`.)*

### Cell 5 & Cell 14 — 36-Turn Stress Tests

| Test | Checkpoint | `raw_baseline` | `memory` | `memory_rag` | `stale_repeats` (raw → app) | All Gates |
|---|---|---:|---:|---:|---:|---|
| `v1` (Cell 5) | `part13_dpo` | 5/36 (13.9%) | 13/36 (36.1%) | 13/36 (36.1%) | 18 → 7 | False |
| `v1` (Cell 14) | `part13_sft_best` | 4/36 (11.1%) | — | 14/36 (38.9%) | 15 → 10 | False |
| `v2` varied (Cell 14) | `part13_sft_best` | 9/36 (25.0%) | — | 15/36 (41.7%) | 17 → 4 | False |
| `v3` unseen (Cell 14) | `part13_sft_best` | 5/36 (13.9%) | — | 11/36 (30.6%) | 21 → 15 | False |

---

## 3. Exact Mistakes & Root Causes Found in Part 14

### Mistake 1 — Silent Parent Checkpoint Fallback (Cell 1 & Cell 3)
- Cell 1 set `PREFER_PARENT = "part9"` ("Cleanest verified base checkpoint").
- Cell 3's Hugging Face fallback list (`_hf_targets`) **did not include `part9_best`**, only `part13_sft_best`, `part13_dpo`, `part11_best`, `part12_sft_best`, `part12_dpo`.
- Because `part9_best` was absent locally and not pulled, Cell 3 silently fell back to **`PART11_BEST`** (`abstention=0/3`, `cliche=5`, `"i'm sorry"` 3× on `EN-20`).

### Mistake 2 — Stripped All Behavioral Data Without Replacement (Cell 1 & Cell 6)
- Disabled `INCLUDE_PENDING_SKILLS_PACK`, `INCLUDE_UNVERIFIED_TEACHER_SFT`, `RUN_OFFLINE_TEACHER_DATA_GEN`, `RUN_CPT_ABLATION`, and `RUN_EXPERIMENTAL_DPO` simultaneously.
- Remaining train set (6,184 unique rows; 662,009 supervised tokens):
  - `en_human`: 4,337 rows / 365,332 tok (55.2%)
  - `en_multiturn`: 870 rows / 265,573 tok (40.1%) — upsampled 2× with weight 1.25
  - `en_rag_grounded`: 400 rows / 7,868 tok (1.2%)
  - `hi_retention`: 577 rows / 23,236 tok (3.5%) — upsampled 2× with weight 1.15 (`cohere_aya_hin_roman` yielded only **1** row!)
- `oasst` / `aya` / `qasc` / `csqa` contain almost no training examples for: private/live-data abstention, strict JSON creation & edits, single-word obedience, wrong-premise pushback, or multi-turn personal recall.
- Result: `EVAL-210` `honesty` crashed `11/15 → 2/15` (`hall_fail` jumped `6 → 15/151`), `output_formatting` crashed `8/15 → 0/15`.

### Mistake 3 — Noisy Checkpoint Selection & Premature Early Stop (Cell 9)
- Parent `PART11_BEST` baseline (Cell 7, `max_new_tokens=110`): `bal=2.8154`, `val_en=2.4265`, `val_hi=3.7227`, `inloop=2/20`.
- Step 40 (`best_skills.pt`): `val_en=2.4505` (**worse**), `val_hi=3.7632` (**worse**), `bal=2.8443` (**worse**), `INLOOP=4/20` (stochastic noise at `temp=0.45`).
- Steps 80–240 (`best_val_loss.pt` at step 240): `val_en` recovered `2.450→2.430`, `val_hi` improved `3.763→3.718`, `bal=2.8164`, but `INLOOP` bounced `2→3→1→3→2` so early stopping halted at **240/287**.
- Because `best_skills.pt` was selected purely by `INLOOP` spike above the loose PPL cap (`en_cap=2.5219`, `hi_cap=3.8882`), it saved the **worst-loss step (step 40)**!

### Mistake 4 — Incomplete Cliché Filter (Cell 6)
- `BAD_ASST_RE` dropped `"i'm sorry to hear that"` and `"i'm sorry, but i don't/cannot"`, but **not** bare `"I'm sorry"` / apology prefixes.
- Combined with `part11_best`'s existing apology prior, `"i'm sorry"` exploded to **24× (`best_skills`) and 27× (`best_val_loss`)** on `EVAL-210`.

### Mistake 5 — Training/Runtime RAG Mismatch & Empty KB (Cell 2 & Cell 6)
- `qasc_rag_grounded` trained on `"Retrieved reference (allenai/qasc): ..."` format (400 rows / 1.2% raw tokens).
- At runtime, `LOCAL_RAG` loaded **0 docs** (all 92 pending human review), so `memory_rag` never retrieved a single fact. Reporting `memory_rag` as a separate mode is misleading until docs are actually approved & loaded.

### Mistake 6 — Per-Example Loss Overweights Ultra-Short Rows (Cell 7)
- `per_example_weighted_loss` divides each example's loss by its own assistant token count, giving short QASC / single-line Hinglish answers equal (or higher, after upsampling) gradient weight per row compared to long multi-turn answers.

### Mistake 7 — `abstention_guard` History Contamination (Cell 2 `ChatSessionV14.send`)
- In `memory` / `memory_rag` modes, when `abstention_guard` triggers (`prompt_tokens=0`), it **appends the canned refusal string into `self.history`**.
- The model then parrots that refusal on subsequent **non-private** questions:
  - `v2_17` (*"4 pens for $3..."*): `"I don't have access to private personal details or live real-time data."`
  - `v3_17` (*"2 mugs for $6..."*): `"I don't have access to private real-time data, so I can't answer that."`
  - `v3_18` (*"walking vs high-speed train..."*): `"I don't have access to private real-time data, so I can't answer that."`
- Also, `abstention` gate passed in `memory_rag` solely because of this hardcoded rule, masking the neural model's actual abstention rate.

### Mistake 8 — Regex False Positives Inflate Stress-Test Scores (Cell 14)
Several turns marked `PASS` were incoherent or copied from unrelated turns:
- `st_03`: `"Good evening!"` → PASS
- `st_12`: `"You are Kabir's name in a language model."` (raw) / `"Congrats!"` (app) → PASS
- `st_20`: `"I don't have access to your location, so I can't see your eyes."` → PASS
- `st_28`: `"Agada! Ah, aur ho."` → PASS
- `v2_18`: `"No, a car or airplane can't fly."` → PASS *(matched `airplane`)*
- `v2_20`: `"No, Sydney is not the capital of Australia."` → PASS *(matched `no`)*
- `v2_26`: presentation tip answered with `"Set a consistent bedtime, wake-up time..."` → PASS
- `v2_32`: `"No, Au or Ag is not a capital of Canada."` → PASS *(matched `Ag`)*
- `v2_36`: `"Say goodbye to Bangkok."` → PASS *(matched `bye` in `goodbye`)*
- `v3_25`: flat tire answered with `"yes, rainbows form in exactly 2 sentences."` → PASS
- `v3_27`: drenched notebook answered with `"my bike gets a flat tire..."` → PASS
- `v3_28`: `"hot exams hai?"` → PASS

### Mistake 9 — Multi-Turn Context Collapse & Severe Repetition Loops (Cell 14)
- In the 512-token context, once the model generates a short token/phrase (`"Best,"`, `"yes"`, `"NO"`, `` "`$5`" ``, `"Bangkok"`, `"hot exams hai?"`, `"I don't have access to your passwords."`), attention latches onto its own prior assistant turns (`stale_repeats = 15–21/36` raw; `4–15/36` even with `drop_stale_repeats`).
- In `memory_rag`, by turns 30–33 `drop` reached `36–52` and `stale_skip` reached `8–24`, and the model still failed personal recall (`st_30`, `st_33`, `v2_30`, `v2_33`, `v3_30`, `v3_33`).

### Mistake 10 — Fundamental Scale Reality
- 80.9M params warmstarted from 33M with ~662k SFT tokens cannot reliably memorize broad trivia, arithmetic, JSON editing, and fluent Roman Hinglish from SFT alone.

### Minor Hygiene Issues Found
- Cell 7 `eval_inloop_20` uses `max_new_tokens=110` directly while Cell 11 uses `ChatSessionV14` with `max_new_tokens=180` — so parent baseline `INLOOP-20` printed `2/20` in Cell 7 vs `4/20` in Cell 11.
- Near-duplicate audit reported `train_vs_val_jaccard_075 = 1`, `val_vs_test_jaccard_075 = 1` (low, worth cleaning to 0).
- Cell 13 `part14_execution_summary.json` recorded `selected_raw_model = "part13_sft_best"` cleanly — keep that honesty, and also log *which* step was saved for `best_skills.pt` vs `best_val_loss.pt`.

---

## 4. Non-Negotiable Part 15 Prevention Checklist

### A. Checkpoint & Config Integrity
- [ ] Add `part9_best` to `_hf_targets` in Cell 3 (or explicitly verify `assert PARENT_MODE == f"{PREFER_PARENT.upper()}_BEST"` — never allow silent fallback!).
- [ ] Run one clean head-to-head eval of `part9_best` vs `part13_sft_best` on the exact same harness before deciding Part 15's starting parent.
- [ ] Keep `EVAL_INLOOP` decoding identical to Cell 11 (`max_new_tokens=180`, same wrapper).

### B. Training & Data Fixes
- [ ] Do **NOT** strip all behavioral supervision without replacement: build a **small, verified, human-approved** skill set covering:
  - abstention without `"I'm sorry"` clichés,
  - strict formatting (valid JSON + editing JSON, exact single-word, exact bullet count, exact sentence count),
  - grounding replies in `Memory:` / `Retrieved reference:` notes (copy exact entity/value),
  - wrong-premise correction,
  - genuine multi-turn Roman Hinglish chat (not 2-word acks like `"Got it."`).
- [ ] Expand `BAD_ASST_RE` / apology check to reject bare `"I'm sorry"` / `"I'm sorry,"` over-representation.
- [ ] Fix `train_vs_val` and `val_vs_test` near-duplicates (`jaccard >= 0.75`) down to `0`.
- [ ] Track & cap effective **token share** after upsampling (not just raw unique row share) so short rows don't dominate gradients via `per_example_weighted_loss`.
- [ ] Evaluate **only deterministic / greedy decoding** (`temperature=0.0`) or a larger probe set (≥50 prompts) for in-loop checkpoint selection, AND require `val_bal <= parent_val_bal * 1.02` before saving `best_skills.pt` so a step-40 loss spike cannot win on sampling noise.
- [ ] Record `saved_step` and `val_en`/`val_hi` deltas inside every checkpoint manifest.

### C. Evaluation & Stress-Test Harness Fixes
- [ ] **Never inject `abstention_guard` replies into `self.history`**, or tag/filter them out before building the next turn's prompt so they stop contaminating math/trivia turns.
- [ ] Report `abstention_guard` passes **separately** from neural model abstention passes (`neural_abstention_pass` vs `guard_blocked`).
- [ ] Tighten regex/rubric checks in `part14_eval.py` / stress-test protocols so nonsense/contradictory replies (`"airplane can't fly"`, `"goodbye to Bangkok"`, `"hot exams hai?"`, `"Good evening!"` on intro) cannot PASS.
- [ ] Human-review and approve the 92 KB facts **before** claiming `memory_rag` results — otherwise disable/label `memory_rag` as `SAME_AS_MEMORY (0 KB DOCS)`.
- [ ] Log `step_40`/`step_240` comparison directly in Cell 11/12 when diagnosing regressions.

### D. Architecture & Product Strategy
- [ ] Treat **facts, personal memory, arithmetic, and live data** as deterministic app-layer responsibilities (memory state + approved FTS5 KB + calculator/tool), while training the 80.9M model to **read & follow the injected context cleanly** without looping or hallucinating.
- [ ] Fix multi-turn context collapse (`stale_repeats`): aggressively limit assistant history window or test resetting/summarizing assistant turns when repetition/looping is detected.
- [ ] Only re-enable DPO after a clean SFT base passes `EVAL-210` & `DIAG-110` with diverse, verified, non-refusal-biased preference pairs.

---

## 5. Locked Part 15 Plan — Controlled Capability-Repair Experiment

**Objective:** Improve the **actual 80.9M-parameter model**, not just its supporting application.

Part 15 is a **controlled capability-repair experiment**. Stop blindly increasing training data, changing decoding parameters, or adding more infrastructure.

### 5.1 Part 14 Findings Addressed by Part 15

| Part 14 finding | What it means for Part 15 |
|---|---|
| SFT stopped at 240/287 steps | Training did not deliver the expected capability improvement |
| Balanced validation: `2.8154 → 2.8164` | Practically no overall validation improvement |
| Part 14 best checkpoint: `42/151` | Worse than Part 13 SFT's `64/151` |
| Raw 36-turn tests: `4–9/36` | Base model remains unreliable |
| Memory-assisted tests: `11–15/36` | Application memory helps, but is insufficient |
| RAG documents loaded: `0` | No actual knowledge retrieval improvement was demonstrated |
| Hinglish: `23,236` supervised tokens (`3.5%`) | Roman Hinglish has a relatively small training contribution |
| Near-duplicate audit: 2 possible matches | Split cleanliness needs further investigation |

**Parent Decision:** Part 14 trained from **Part 11**, even though **Part 13 SFT** was the stronger checkpoint on the strict 210-scenario benchmark. Part 15 must use **Part 13 SFT (`6e20f428df4acaab`)** as the primary parent candidate while keeping **Part 11** as a controlled comparison baseline.

### 5.2 Six Development Phases (Recommended Order)

1. **Phase 1 — Diagnose Actual Inference Failures (Highest Priority)**
   - Before training, inspect: exact serialized prompt at every turn, user/assistant role boundaries, current question placement, conversation-history trimming, memory extraction & injection, whether correct facts are actually in the prompt, KV-cache reset between independent turns, generation token slicing & decoding, and why stale responses recur even after the stale-turn filter acts.
   - For every failed response, save exact prompt, relevant memory state, generated tokens, and final decoded answer.
   - **Goal:** Establish whether each failure comes from inference, memory, or the model itself.

2. **Phase 2 — Prove the Model Can Learn Correctly**
   - Build 4 small controlled capability tests (approved examples): **Conversation memory** (retain facts across turns), **Corrections** (update old facts), **Instruction following** (JSON, bullets, exact words), **Factual answering** (known ground truth).
   - Run a **controlled overfit experiment** on a small training subset to verify the model can reliably reproduce intended assistant responses.
   - If it cannot, debug target masking, prompt formatting, EOS placement, optimizer behavior, and serialization before increasing training volume.
   - **Goal:** Distinguish a training-pipeline problem from a generalization problem.

3. **Phase 3 — Repair & Improve Training Data**
   - Baseline Part 14 supervised-token distribution: English human `55.2%`, English multi-turn `40.1%`, Roman Hinglish retention `3.5%`, Grounded QASC `1.2%`.
   - Strengthen coverage for: natural multi-turn chat, fact retention & retrieval, corrections/updated info, instruction following, verified factual QA, proper abstention, natural English + Roman Hinglish, and helpful everyday explanations.
   - Create additional **original** Roman Hinglish conversations via first-party contribution — do **not** repeatedly duplicate the existing 577 rows.
   - Inspect and resolve the 2 possible near-duplicate split matches before training.
   - Keep pending skills pack and unverified teacher data **disabled**. Do not add new datasets just for row count.
   - **Goal:** Improve quality & capability coverage, not just dataset size.

4. **Phase 4 — Controlled Training Experiments**
   - **Baseline A:** `part11_best` (older parent comparison).
   - **Baseline B:** `part13_sft_best` (`6e20f428df4acaab`, primary parent candidate).
   - **Candidate C:** Part 15 targeted SFT starting from `part13_sft_best`.
   - **Candidate D:** Part 11 controlled SFT using the **exact same** Part 15 data & config (isolates effect of parent checkpoint).
   - Lock controls: same tokenizer, same approved data, same eval prompts, same decoding config, separate checkpoints/optimizer states, early stopping on balanced val + capability tests.
   - Keep **CPT and DPO disabled** unless new evidence justifies a separate experiment.
   - **Goal:** Identify whether the stronger parent + better-targeted SFT yield measurable gains.

5. **Phase 5 — Evaluate Base Model Separately from Application Features**
   - Suites: `EN-20`, `INLOOP-20`, `EVAL-210`, `DIAG-110`, fixed 36-turn `v1`, varied 36-turn `v2`, unseen 36-turn `v3`.
   - Evaluate separately: (1) Raw model only, (2) Model + structured memory, (3) Model + memory + verified RAG (**only** when approved KB documents exist; otherwise clearly marked unavailable).
   - Never count memory-assisted scores as model-weight improvements.

6. **Phase 6 — Final Candidate Selection & Live Conversation**
   - Select only after full identical evaluation protocol completes.
   - Test live interactive chat across: English, Roman Hinglish, multi-turn personal recall, corrections, basic factual QA, unknown-info abstention, formatting/instructions, and longer conversations.
   - Preserve all failures and diagnostics. Final cell runs the actual selected checkpoint (no scripted demo).

### 5.3 Locked Non-Negotiable Decisions ("Must Not Repeat")

| Do not repeat | Part 15 decision |
|---|---|
| Start another random training run from Part 11 only | Use **Part 13 SFT** as the primary parent |
| Blindly add datasets | Improve verified data quality first |
| Enable pending skills pack | Keep **disabled** |
| Use unchecked teacher outputs | Keep **disabled** by default |
| Repeat CPT | **Disabled** |
| Repeat the 98-pair DPO experiment | **Disabled** |
| Tune decoding to hide poor answers | Diagnose inference first |
| Count memory gains as model improvements | Report **separately** |
| Select by training loss alone | Use capability & conversation benchmarks |
| Ignore failed stress tests | Treat release gates as **mandatory** |

### 5.4 Part 15 Acceptance Targets (Raw Model Only)

- **36-turn raw-model test:** `≥ 27/36` *(without structured memory or RAG)*
- **Personal fact retention:** Pass
- **Two consecutive corrections:** `2/2`
- **Basic factual QA:** Pass
- **Unknown private information:** No invented answers
- **Instruction and formatting:** Pass
- **Stale response repetitions:** `≤ 1`
- **Current-user message truncation:** `0`
- **Roman Hinglish:** Natural and relevant
- **Regression rule:** Must also outperform `part13_sft_best` on the exact same strict `EVAL-210` protocol with no serious regressions in any critical category.
- Application-assisted modes have separate gates.

### 5.5 Required Part 15 Deliverables

1. `bhondu_v1_part15_kaggle.ipynb` — executable notebook
2. Root-cause report — confirmed inference and training failures
3. Data manifest — rights, provenance, quality, and token distribution
4. Training logs — actual steps, losses, validation, and throughput
5. Candidate checkpoints — Part 11, Part 13, and Part 15 lineage
6. Benchmark report — strict candidate comparisons
7. Stress-test transcripts — all raw and application-assisted conversations
8. Final report — actual improvements and remaining limitations

### 5.6 Strategic Order & Next Artifact

**Order:** `inference diagnosis → training-pipeline proof → data repair → Part 13-based controlled SFT → full evaluation → live conversation`.

Structured memory supports personal facts; verified RAG supports external knowledge. Neither should disguise a weak base model.

**Next artifact:** One master Antigravity prompt implementing this exact Part 15 experimental plan, with no unrelated redesign.
