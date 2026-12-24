# Phase 33 — Hinglish Rebuild & Bilingual Staging v3 Report

**Date:** 2026-12-24  
**Dataset:** `data/synthetic/hinglish/pilot_1000_v3.jsonl`  
**Metadata:** `data/synthetic/hinglish/pilot_1000_v3_metadata.json`  
**SHA-256:** `abf18b7959c07ac1...` (full digest in `pilot_1000_v3_metadata.json`)  
**Origin:** `synthetic` (`is_human_written: false`, `generation_method: model_assisted_authoring_v3`)  
**Commercial Training Approval:** `false` (`pending_review`)

## 1. Category Breakdown (`pilot_1000_v3.jsonl`)

| Category | Records | Turns |
| --- | ---: | ---: |
| `casual_daily` | 100 | 1 |
| `friend_to_friend` | 100 | 1 |
| `qa_detailed` | 100 | 1 |
| `explanations_teaching` | 100 | 1 |
| `college_student` | 100 | 1 |
| `tech_programming` | 100 | 1 |
| `shopping_money` | 100 | 1 |
| `problem_solving` | 100 | 1 |
| `multi_turn` | 100 | 2 |
| `code_switching` | 100 | 1 |
| **Total** | **1,000** | `900` single-turn + `100` 2-turn |

## 2. Phase 33 Filtering Exports (`data/audits/hinglish/phase33/`)

| File | Records | Purpose |
| --- | ---: | --- |
| `accepted_records.jsonl` | 999 | Clean, diverse v3 records used for bilingual staging v3 |
| `rejected_records.jsonl` | 1 | `hg_v3_multi_turn_078` (`incoherent_short_reply`) |
| `manual_review_sample.jsonl` | 100 | Deterministic sample (`seed=42`) for human review |
| `quality_summary.json` | — | Full objective metrics, component scores, and penalties |

## 3. Bilingual Balanced Staging v3 (`data/processed/bilingual_balanced_staging_v3/`)

Built via `scripts/balance_bilingual_corpus.py` using **only** `data/audits/hinglish/phase33/accepted_records.jsonl` alongside cleaned Gutenberg staging (still `human_legal_review_required`, NOT approved for commercial training). Phase 32 staging (`data/processed/bilingual_balanced_staging/`) was kept untouched.

- **Target English word ratio:** `0.70` (zero duplication of Hinglish!)
- **Balanced total:** `2,307` records / `110,914` words
- **Word-level distribution:**
  - `english`: `77,649` words (`70.01%`)
  - `roman_hinglish`: `22,607` words (`20.38%`)
  - `mixed`: `10,658` words (`9.61%`)
  - Combined Hinglish + mixed: `33,265` words (`29.99%`)
- **Record-level distribution:**
  - `english`: `1,268` records (`54.96%`)
  - `roman_hinglish`: `780` records (`33.81%`)
  - `mixed`: `259` records (`11.23%`)
- **Unselected English pool saved separately:** `34,048` records in `unselected_english_pool.jsonl` (nothing silently discarded)
- **Duplicates removed:** `2`
- **Invalid/empty rejected:** `6`

### Train / Val / Test Splits (`80 / 10 / 10`, `seed=42`)

| Split | Records | Words |
| --- | ---: | ---: |
| `train.jsonl` | 1,845 | 89,562 |
| `val.jsonl` | 231 | 10,592 |
| `test.jsonl` | 231 | 10,760 |

**Cross-split overlap check:** `train_val = 0`, `train_test = 0`, `val_test = 0`.

## 4. Safety & Governance Status

- `data/manifest.json`: **Not modified**
- `data/tokenizer/tokenizer.json`: **Not modified** (`501/8000` active tokens)
- Transformer architecture / weights: **Not modified**
- Model training: **Not started**
- Phase 31/32 datasets & Gutenberg files: **Preserved untouched**

## 5. Remaining Work Before First Real Training Run

1. Human review of `manual_review_sample.jsonl` and formal legal review of English corpus sources (especially India-specific public-domain/edition checks for Gutenberg).
2. Scale up natural Roman Hinglish volume beyond the 1,000-record pilot (e.g., licensed conversational datasets or additional curated/human-reviewed batches) while maintaining v3 diversity thresholds.
3. Retrain the byte-level BPE tokenizer to `8,000` active tokens on the approved training split only (preserving `PAD=256`, `UNK=257`, `BOS=258`, `EOS=259`).
4. Populate `data/manifest.json` with approved sources and run `scripts/train.py` in dry-run mode before any T4 execution.
