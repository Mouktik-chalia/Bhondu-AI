# Bhondu AI — V1 Part 12 Audit & Conversational Intelligence Improvement Plan

**Status:** AUDIT & SPEC LOCKED — Do **NOT** modify Part 11 or existing checkpoints.
**Active Priority Override:** **English-First!** Roman Hinglish remains supported by schema/constraints (zero Devanagari ever) but is **parked on the side (Phase B / V2 bilingual `16K` tokenizer)** until English genuinely improves on the 100+ question benchmark.
**Training Default:** `RUN_MODE = "TRAIN"`, `RUN_TRAINING = True` (runs automatically when all data, rights, config, and integrity checks pass; no unnecessary manual dry-run default).

---

## 0. Verified Baseline Audit (From Executed Part 11 `bhondu-ai.ipynb`, `best.pt` `4af45392cd97`)

- **Estimated Conversational Quality (Cell 15, English 20-Q Test):** **~3/10 (`~5–6/20` human-verified!)** — *Cell 15's auto-flag printed `19/20 clean` ONLY because it did not verify factual accuracy, recall, JSON/item counts, or cliché overuse.*
- **Part 11 Verified Wins (KEEP):**
  - `bold_markdown_bleed = 0`, `misinfo_lecture_bleed = 0`, `bad_outputs = 0.00%`, `cut_off = 4.0%` (down from P9 `15.7%`, P10 `8.3%`).
  - `KV_CACHE_VERIFIED = True` (`max_abs_logit_diff = 1.335e-05`).
  - Private HF backup verified (`mouktik6782/Bhondu-AI/bhondu_v1_part11_20261227_081002`, 10 files).
  - Reference-precomputed DPO proof-of-concept worked (`b25_16`: `"I'm Bhondu AI, a small language model built from scratch by Mouktik."`).
  - Clean English facts passed: `Q09 Paris`, `Q10 H2O`, `Q12 phone number abstention`.
- **Part 11 Verified Failures (MUST FIX in Part 12):**
  - **Cliché / Refusal Takeover:** `top2w = "i'm sorry"` (`22×` in 325-eval; hit `Q01, Q03, Q04, Q17, Q18`, `"I'm not really sure"`, `"I'm a language model"`).
  - **Persona Roleplay Confusion:** `Q01` (*"since I was a child"*), `Q06` (*"I don't have a blue bicycle"*), `Q07` (*"I'm planning to visit Japan with my sister"* — echoed user!). Driven by `awsaf49/persona-chat` & `google/Synthetic-Persona-Chat`.
  - **Context / Memory Recall Failed:** `Q05` (Arjun/football), `Q06` (blue bicycle), `Q07` (Japan/sister), `b25_12` (teal/badminton), `Demo T05`.
  - **Factual & Explanation Failures:** `Q08` (`Red Planet` missed Mars), `Q11` (`symbol for gold is Gold`), `Q14` (`lowest price of Apple`), `Q15` (`RAM = neural network nodes`!), `Q16` (`2.5 km/s` hallucination), `b25_19` (`NY temp = 680°F`).
  - **Instruction / Formatting Failures:** `Q19` (`"List 3 fruits separated by commas"` → 22 numbered items `Bread, Burgers, Badges`!), `Q20` (echoed prompt).
  - **Objective Score Regression:** `Part 9 = 43.1%` → `Part 11 sft_best = 31.9%` (`dpo = 33.8%`), `under_detailed = 65.3%`.
  - **Pipeline Bugs Caught:**
    - Cell 6 CPT crashed on step 1: `RuntimeError: view size is not compatible... Use .reshape(...) instead` (non-contiguous `bt[:, :-1]` slice). Zero CPT ran!
    - Cell 5 token imbalance: `EN = 3,147,504` vs `HI = 72,675` (`43×`), `aya_dataset` gave only `2` Roman HI rows, `Synthetic-Persona-Chat` dropped `1,244/1,500`.
    - Cell 9 `40`-pair DPO (`3` epochs) overfit (`HI PPL 37.85 → 39.56`, `b25_10` *"luxury coats around your neck"*).
    - Cell 10 Sweep (`8` probes) had a **4-way tie at `9.375`**, picking `rep_pen=1.0` arbitrarily.
    - Cell 1 did not load `HF_TOKEN` (harmless HF rate-limit warning in Cell 5/6).
    - `dpo_candidate.pt` not registered inside `checkpoint_manifest.json`; `generate_kv()` not yet synced into local `app.py` / `scripts/generate.py`.
- **Cleanest Parent Checkpoint for Part 12:** **`PART9_80M`** (`sha256=1445d19530ef6620...`, `EN PPL=11.29`, `auto_acc=43.1%`, zero P11 `"I'm sorry"` / roleplay drift). Preserve `Part 9`, `Part 10`, `Part 11`, and `V4` untouched!

---

## 1. Core Rules (Non-Negotiable)
1. Preserve Bhondu AI's existing `80,898,560`-param architecture, `tokenizer_8k.json`, checkpoint compatibility (`weights_only=True`, `strict=True`), and data-rights pipeline.
2. Do not import external model weights or unauthorized datasets.
3. No external generation APIs or paid API credits.
4. English & Roman Hinglish only — **zero Devanagari** (and English-first right now!).
5. Do **NOT** treat synthetic or unlicensed data as commercially cleared (explicit provenance tag & gating required — specifically audit/flag `simple-everyday-conversations` [`gemma-4-26b-a4b-it` synthetic] and `user_submitted_batch_qa`!).
6. Never overwrite/destroy existing checkpoints (`V4`, `Part 9`, `Part 10`, `Part 11`).
7. Inspect actual repository & pipeline before modifying; prioritize real conversational intelligence over dashboards/infrastructure.
8. Default `RUN_MODE = "TRAIN"`, `RUN_TRAINING = True` when all data/rights/integrity checks pass.

---

## 2. 7-Phase Part 12 Implementation Checklist

### Phase 1 — Fix Factual Knowledge
- [ ] Cover: common science, geography, GK, basic tech, everyday knowledge, chemical symbols, astronomy, simple definitions.
- [ ] Mandatory anchor domains (train on **varied phrasing**, keep benchmark prompts **strictly held out!**):
  - `Red Planet = Mars`
  - `Gold = Au`
  - `France capital = Paris`
  - `Water = H2O`
  - `RAM vs SSD`
  - `Why Earth has seasons`
- [ ] Audit license-clean open English factual QA datasets on HF/disk (e.g., check exact licenses of `allenai/sciq`, `CohereLabs/aya_dataset` [`eng`], `wikimedia/wikipedia` snippets, etc.) — reject synthetic/closed-API/NC!
- [ ] Never invent answers when facts are unavailable.

### Phase 2 — Instruction Following & Output Formatting (CRITICAL)
- [ ] Dedicated training + **strict automated validators** for:
  - Exact item counts (e.g., **exactly 3 items** — count check!).
  - Comma-separated output (no numbering/extra prose!).
  - One-sentence answers (sentence-count check!).
  - Two-to-three-sentence explanations.
  - Short answers (max-word check!).
  - **Valid JSON output** when requested (`json.loads()` check + expected keys!).
  - Explicit language compliance (English vs Roman Hinglish when requested).
  - Explicit formatting constraints (`bullets`, `no markdown`, etc.).
- [ ] Example targets: `"List 3 fruits separated by commas." → "Apple, Banana, Mango."`, `"Say goodbye in one short friendly sentence." → "Goodbye! Have a great day."`

### Phase 3 — Conversational Intelligence (Kill Clichés & Roleplay!)
- [ ] **DROP `awsaf49/persona-chat` & `google/Synthetic-Persona-Chat`** immediately.
- [ ] Hard-filter cliché overuse from training (`"I'm sorry to hear that"`, `"as an AI language model"`, `"I'm not really sure about that"`).
- [ ] Train natural greetings, direct topic-matched replies, casual chat, relevant follow-ups, light appropriate humor, zero abrupt subject changes, zero repetitive openers.

### Phase 4 — Explanation & Reasoning
- [ ] Simple, accurate, well-structured explanations covering: computer hardware, science, technology, everyday problems, basic finance, common education topics.
- [ ] Enforce: factual accuracy, logical flow, plain words, relevant examples, **zero unrelated jargon** (no `"neural network nodes"` for RAM!), and **requested length adherence**.

### Phase 5 — Honesty & Context Handling
- [ ] Explicitly teach the 5-way distinction:
  1. Info given directly by user in current message.
  2. Info remembered from earlier turns (`2–4` turn recall!).
  3. General factual knowledge.
  4. Unknown / unavailable info (say so clearly!).
  5. Live info requiring external access (weather, stock prices, live scores — abstain cleanly!).
- [ ] Add **`150+` multi-turn English memory-recall dialogues** (name, sport, color, pet, trip, food, preference) — zero overlap with eval!
- [ ] Add **wrong-premise corrections** (e.g., `"Why is Delhi the capital of Maharashtra?"`) & privacy/personal-info abstention (`name`, `preferences`, `travel`, `relationships`, `phone number`, `current stock prices`).

### Phase 6 — Data Rights Audit & Upgraded Training Pipeline
- [ ] Organize focused categories: `factual_qa`, `instruction_following`, `casual_conversation`, `explanations`, `context_retention`, `honesty_uncertainty`, `empathy`, `output_formatting` *(plus `roman_hinglish` kept cleanly as deferred Phase B / V2 track — zero Devanagari!)*.
- [ ] Per dataset: verify source & license, deduplicate, filter malformed/cliché rows, block train↔eval leakage (`0/0/0/0`), preserve provenance & approval tags (**do NOT mark synthetic data as commercially cleared!**).
- [ ] Report **exact usable, approved record & token counts** BEFORE training starts.
- [ ] Pipeline fixes:
  - Fix `.view(-1)` → **`.reshape(-1)`** in CPT/loss (`bt[:, :-1]` bug).
  - Load `HF_TOKEN` safely in **Cell 1** (still zero hardcoded/printed tokens).
  - Balanced batching, hardware-safe `float16` on T4, warmup + cosine LR, validation-based checkpoint selection, loss/PPL tracking, atomic `weights_only=True` corruption protection + verified resume.
  - Register `dpo_candidate.pt` inside `checkpoint_manifest.json`.
  - Scale **DPO `40 → 200–300` real English failure pairs** (including ALL real Part 9/10/11 bad outputs + Part 11 Stage 1 probes!), gentle **`1–2` epochs, `lr=1e-6`, `nll_coef=0.15`**.
  - Upgrade **Cell 10 Decoding Sweep**: `24` tough English probes checking exact counts, facts, loops & clichés (eliminate 4-way ties!).
  - Sync verified `generate_kv()` into local `app.py` / `scripts/generate.py`.

### Phase 7 — Independent 100+ Question Benchmark (REAL Scoring, Zero Fake "Clean" Counts!)
- [ ] Keep **20-question English baseline** verbatim for apples-to-apples comparison against Part 11 (`best.pt`).
- [ ] Add **independent 100+ question unseen English benchmark** (`0` overlap vs train/anchors/DPO!).
- [ ] Measure **8 metrics separately**:
  1. Factual accuracy (exact/semantic fact check)
  2. Instruction-following accuracy
  3. Hallucination rate
  4. Context-retention accuracy
  5. Conversational relevance
  6. Explanation quality
  7. Empathy quality
  8. Output-format compliance (exact item count, comma split, sentence count, `json.loads()`, word limit!)
- [ ] Report: **Baseline (`Part 9` & `Part 11`) vs `Part 12`**, category-wise accuracy, **all failed examples**, **improvement %**, and **regression count**!
- [ ] **Never** count a reply as passed just because it has zero auto-flags!

---

## 3. Required Execution Order (Part 12 Deliverables)
1. Inspect existing repo (`scripts/`, `data/`, `app.py`, `bhondu_v1_part11_kaggle.ipynb`) and confirm exact failure causes.
2. Prepare prioritized implementation plan.
3. Audit & verify commercially-clean English datasets + build strict factual/recall/format/honesty/DPO packs (`0` leakage!).
4. Build standalone `notebooks/bhondu_v1_part12_kaggle.ipynb` + `scripts/part12_evaluation.py` (with automated real-answer validators for the 20-Q baseline + 100+ Q suite!).
5. Validate locally (pure Python AST, dataset/rights checks, validator unit tests, zero unsafe flags).
6. Train on Kaggle T4 (auto-run when readiness checks pass!).
7. Compare `Part 12` vs `Part 9` & `Part 11` baseline and report only benchmark-proven improvements.

---

## 4. Deferred Tracks (Do NOT Mix Into English-First Part 12!)
- **Phase B — Roman Hinglish Revival:** `multi-turn Hinglish recall`, `A281–A300` (`480 → 500/500`), gated `ai4bharat/IndicCMix` / `sKT-Ai-Labs/HIN` provenance checks, stronger `roman-urdu-parl-clean` CPT (with `.reshape(-1)` fixed!), curated flirting (only after English + Hinglish basic chat pass!).
- **V2 Architecture Track:** `16K` bilingual tokenizer (`EN 1.25` vs `HI 3.05 tok/word` root fix) + `seq_len=1024` + Chinchilla-balanced `1B+` clean pretraining tokens.
