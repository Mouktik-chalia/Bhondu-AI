# Phase 41 — Comprehensive Hinglish Human-Review & Corpus Readiness Audit

**Audit Date:** 2026-12-24  
**Mode:** Read-only audit (no human decisions modified, no datasets altered, no training started)  
**Machine-Readable Report:** `reports/phase41/phase41_audit_report.json`

## Executive Summary (A–F)

| Item | Verified Value |
| --- | --- |
| **A. Actual saved human-review count** | **899** unique decisions (743 `APPROVE`, 156 `NEEDS_REVISION`, 0 `REJECT`, 0 `SKIP` logged) |
| **B. Remaining pending records** | **100** (all 100 are in the single category `code_switching`) |
| **C. Genuinely rubric-scored records** | **880** (`19` legacy unscored from initial Phase 39 manual entries) |
| **D. Commercially approved corpus size** | **743 records / 21,302 words** (Hinglish only; 0/23 Gutenberg books approved) |
| **E. Ready for training?** | **NO** — 3 blocking gates remain unresolved |
| **F. Single most important next step** | **Complete legal review of the 23 pending Gutenberg books** (2,253,611 words) alongside the final 100 `code_switching` Hinglish records |

---

## 1. Human Review Audit

Source of truth: append-only log `data/reviews/phase39/hinglish_decisions_log.jsonl` (899 raw lines, 899 unique record IDs) reconciled against `data/reviews/phase38/hinglish_review_ledger.jsonl` (999 records) and all 15 exported batch manifests in `data/reviews/batches/`.

### Overall Counts

| Status / Type | Count | Share of Ledger (999) |
| --- | ---: | ---: |
| `APPROVE` | 743 | 74.37% |
| `NEEDS_REVISION` | 156 | 15.62% |
| `REJECT` | 0 | 0.00% |
| `SKIP` (logged) | 0 | 0.00% |
| `PENDING` (unreviewed) | 100 | 10.01% |
| Rubric-scored (all 6 dimensions, 0–5) | 880 | 88.09% |
| Legacy unscored (no `rubric_scores`) | 19 | 1.90% |
| Safety `PASS` | 876 | — |
| Safety `FAIL` (all marked `NEEDS_REVISION`, 0 approved) | 4 | — |

All 899 saved decisions carry `reviewer_id = "human_reviewer"` and `decision_date = "2026-12-24"`.

### Integrity & Discrepancy Checks

| Check | Result |
| --- | ---: |
| JSONL parse errors | **0** |
| Duplicate `record_id` decisions in log | **0** |
| Unknown `record_id` (not in Phase 38 ledger) | **0** |
| Invalid decisions | **0** |
| Malformed rubric scores | **0** |
| Batch membership mismatches in log | **0** |
| Overlapping IDs across *exported* batch manifests | **230** (harmless re-exports; 0 duplicates committed) |
| `safety=FAIL` records marked `APPROVE` | **0** |

The 230 overlapping exported IDs come from two re-export sequences prior to commit:
- `hinglish_batch_001` & `hinglish_batch_002` exported the same 30 IDs as `hinglish_batch_003` (`hg_v3_casual_daily_020..049`).
- `hinglish_batch_007` (200 IDs, `hg_v3_qa_detailed_050..hg_v3_college_student_049`) overlapped with `hinglish_batch_008`–`011`.

### Batch 015 Import Verification

- **Status:** **CONFIRMED FULLY IMPORTED** in `data/reviews/phase39/hinglish_decisions_log.jsonl`.
- **Range:** `hg_v3_problem_solving_100` to `hg_v3_multi_turn_100` (100 records).
- **Counts:** `100/100` decided | `78 APPROVE` | `22 NEEDS_REVISION` | `0 REJECT` | `0 missing`.
- **Rubric Coverage:** `100/100` genuinely rubric-scored.

### Batch Reconciliation (Exported Batches 001–015)

| Batch | Size | Decided | Approved | Needs Rev | Missing | Rubric Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `hinglish_batch_001` *(re-exported)* | 30 | 30 | 22 | 8 | 0 | 30 |
| `hinglish_batch_002` *(re-exported)* | 30 | 30 | 22 | 8 | 0 | 30 |
| `hinglish_batch_003` | 30 | 30 | 22 | 8 | 0 | 30 |
| `hinglish_batch_004` | 50 | 50 | 40 | 10 | 0 | 50 |
| `hinglish_batch_005` | 50 | 50 | 36 | 14 | 0 | 50 |
| `hinglish_batch_006` | 100 | 100 | 90 | 10 | 0 | 100 |
| `hinglish_batch_007` *(superseded)* | 200 | 200 | 153 | 47 | 0 | 200 |
| `hinglish_batch_008` | 50 | 50 | 39 | 11 | 0 | 50 |
| `hinglish_batch_009` | 50 | 50 | 41 | 9 | 0 | 50 |
| `hinglish_batch_010` | 50 | 50 | 31 | 19 | 0 | 50 |
| `hinglish_batch_011` | 100 | 100 | 81 | 19 | 0 | 100 |
| `hinglish_batch_012` | 100 | 100 | 93 | 7 | 0 | 100 |
| `hinglish_batch_013` | 100 | 100 | 83 | 17 | 0 | 100 |
| `hinglish_batch_014` | 100 | 100 | 91 | 9 | 0 | 100 |
| `hinglish_batch_015` | 100 | 100 | 78 | 22 | 0 | 100 |

### Safety-Flagged Records (`safety_privacy=FAIL`)

All 4 records with `safety_privacy=FAIL` were correctly held back as `NEEDS_REVISION`:
1. `hg_v3_casual_daily_021` — Pressure cooker advice is unreliable and potentially unsafe.
2. `hg_v3_casual_daily_041` — Gas cylinder connection advice omits essential safety precautions.
3. `hg_v3_casual_daily_097` — Yellow gas flame can indicate incomplete combustion / CO risk.
4. `hg_v3_friend_to_friend_035` — Liquid near a laptop keyboard requires immediate power isolation.

---

## 2. Quality & Rubric Analysis

### Overall Average Rubric Scores (880 scored records, 0–5 scale)

| Dimension | Average |
| --- | ---: |
| `natural_hinglish` (`nat`) | **4.94** |
| `coherence` (`coh`) | **4.95** |
| `relevance` (`rel`) | **4.98** |
| `helpfulness` (`help`) | **4.50** |
| `factual_reliability` (`fact`) | **4.46** |
| `language_diversity` (`div`) | **4.04** |

### Category-Wise Breakdown

| Category | Total | Approved | Needs Rev | Pending | `nat` | `coh` | `rel` | `help` | `fact` | `div` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `casual_daily` | 100 | 81 | 19 | 0 | 4.88 | 4.93 | 4.93 | 4.12 | 4.31 | 4.09 |
| `code_switching` | 100 | 0 | 0 | **100** | — | — | — | — | — | — |
| `college_student` | 100 | 81 | 19 | 0 | 5.00 | 4.96 | 4.94 | 4.46 | 4.57 | 4.03 |
| `explanations_teaching` | 100 | 72 | 28 | 0 | 4.76 | 4.85 | 5.00 | 4.23 | 4.21 | 3.98 |
| `friend_to_friend` | 100 | 81 | 19 | 0 | 4.98 | 4.96 | 4.98 | 4.09 | 4.33 | 4.32 |
| `multi_turn` | 99 | 77 | 22 | 0 | 5.00 | 5.00 | 5.00 | 4.67 | 4.37 | 4.00 |
| `problem_solving` | 100 | 91 | 9 | 0 | 4.88 | 4.91 | 4.98 | 4.65 | 4.64 | 4.00 |
| `qa_detailed` | 100 | 84 | 16 | 0 | 4.97 | 4.97 | 5.00 | 4.73 | 4.54 | 3.98 |
| `shopping_money` | 100 | 83 | 17 | 0 | 5.00 | 5.00 | 5.00 | 4.72 | 4.37 | 4.00 |
| `tech_programming` | 100 | 93 | 7 | 0 | 4.99 | 5.00 | 5.00 | 4.79 | 4.78 | 4.00 |

- **Category with insufficient reviewed samples (`< 20`):** `code_switching` (0/100 reviewed).
- **Highest revision rate:** `explanations_teaching` (28% `NEEDS_REVISION`, lowest `fact=4.21`), followed by `multi_turn` (22%).
- **Lowest revision rate:** `tech_programming` (7%) and `problem_solving` (9%).

### Recurring `NEEDS_REVISION` Themes

Reasons are individually written (no templated filler), clustering around:
- Overgeneralized / unsupported health, nutrition, or household claims (e.g., Vitamin D timing, digestion/sleep guarantees, plant air-freshening, dry-cleaning, food storage).
- Incomplete appliance/gas/electrical safety instructions (the 4 `safety=FAIL` records).
- Invented unestablished context in `multi_turn` conversations (e.g., fabricating shared school memories).
- Legacy note: 1 old Phase 39 record (`hg_v3_casual_daily_007`) contains the user prompt text instead of a revision explanation (left untouched as immutable history).

### Objective Validation vs. Subjective Scores

- Objective flags across all 999 records: `devanagari = 0`, `pii = 0`.
- Consistency checks: `0` exact duplicate assistant groups, `0` similar assistant pairs (`>= 0.85`), `0` contradictory near-duplicate decisions (`>= 0.88`).

---

## 3. Corpus Readiness Audit

| Corpus Component | Total | Approved | Pending | Approved Words |
| --- | ---: | ---: | ---: | ---: |
| Hinglish v3 synthetic ledger | 999 records | **743** | 100 pending + 156 needs_rev | **21,302** |
| Gutenberg legal review ledger | 23 books (2,253,611 words) | **0** | **23 books** | **0** |
| **Total Commercially Approved** | — | — | — | **21,302 words** |

### Bilingual Staging (`data/processed/bilingual_staging/bilingual_metadata.json`)

- `staging_only = true`, `approved_for_commercial_training = false`
- Unique records: `35,856` (`2,245,769` words) — `99.04%` English (`2,224,308` words), `0.68%` Roman Hinglish (`15,290` words), `0.27%` mixed (`6,171` words).
- Recorded split overlap check: `train_val = 0`, `train_test = 0`, `val_test = 0`.
- Tokenizer exists at `data/tokenizer/tokenizer.json` (`15,583` bytes; keys: `config`, `format_version`, `learned_tokens_hex`, `merges`, `special_tokens`, `tokenizer_type`).
- All 23 Gutenberg books remain **excluded** from commercially approved training data pending legal sign-off.

### Blocking Gates (Training Readiness = **NO**)

1. **Gutenberg legal review incomplete:** `23 / 23` books (`2,253,611` words) are `PENDING_LEGAL_REVIEW`.
2. **Hinglish human review incomplete:** `100 / 999` records (`code_switching`) are still pending; `156` records are marked `NEEDS_REVISION` (not approved).
3. **Commercially approved corpus is far too small:** only **21,302** approved words exist right now, and bilingual balance is severely skewed until Gutenberg and Hinglish approvals are resolved.

---

## 4. Next-Stage Plan & Tooling Recommendations

1. **Finish the final 100 `code_switching` records in 1 clean batch** using the existing workflow:
   ```powershell
   .\.venv\Scripts\python.exe scripts\review_hinglish_batch.py --category code_switching --batch-size 100
   ```
   Then import with `--import-decisions --require-rubric`.
2. **Complete legal sign-off for the 23 Gutenberg books** using the existing evidence packets in `data/reviews/phase39/gutenberg_evidence_packets/`. This is the single largest unlock (2.25M words).
3. **Do a targeted revision pass on the 156 `NEEDS_REVISION` records** (starting with the 4 `safety=FAIL` records and the 28 `explanations_teaching` records) — never auto-convert `NEEDS_REVISION` to `APPROVE`.
4. **Refresh `data/reviews/phase39/phase39_progress_report.json`** by running `scripts\validate_phase39_reviews.py` (it still reflects the pre-review Phase 39 snapshot of 0 approved / 999 pending).
5. **Minor tooling note:** No blocking tooling changes are required to finish the remaining 100 records. Optional future polish: avoid writing duplicate batch numbers when re-exporting identical IDs, and optimize `detect_contradictory_decisions` for larger ledgers (>5k records).
