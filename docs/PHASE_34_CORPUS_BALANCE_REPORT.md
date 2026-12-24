# Phase 34 — English + Roman Hinglish Corpus Balance Report

**Date:** 2026-12-24  
**Output directory:** `data/processed/bilingual_balanced_staging_v4/`  
**Balance summary:** `data/processed/bilingual_balanced_staging_v4/balance_summary.json`  
**Leakage check:** `data/processed/bilingual_balanced_staging_v4/leakage_check.json`

> **Legal Status:** Gutenberg English books remain `human_legal_review_required`. All Hinglish rows remain `synthetic` / `pending_review`. `approved_for_commercial_training = false`.

## 1. Sources Used

- Cleaned Gutenberg English staging (`data/processed/gutenberg/` + `expansion/`): `35,316` unique English paragraphs (`2,225,230` words)
- Phase 33 accepted Hinglish records (`data/audits/hinglish/phase33/accepted_records.jsonl`): `999` records
- Phase 34 expanded Hinglish (`pilot_10000_v4.jsonl`): `0` records (pending configured provider or curated batches; see `docs/PHASE_34_HINGLISH_EXPANSION_REPORT.md`)

## 2. Balance Metrics (`target_english_word_ratio = 0.70`, zero duplication)

| Metric | English | Roman Hinglish | Mixed | Total |
| --- | ---: | ---: | ---: | ---: |
| Word count | 77,649 | 22,607 | 10,658 | 110,914 |
| **Word-level %** | **70.01%** | **20.38%** | **9.61%** | **100.00%** |
| Record count | 1,268 | 780 | 259 | 2,307 |
| **Record-level %** | **54.96%** | **33.81%** | **11.23%** | **100.00%** |

- **Unselected English pool preserved separately:** `34,048` records in `unselected_english_pool.jsonl` (nothing silently discarded)
- **Duplicates removed before splitting:** `2`
- **Empty/invalid rejected:** `6`

## 3. Train / Val / Test Splits (`80 / 10 / 10`, `seed=42`)

| Split | Records | Words |
| --- | ---: | ---: |
| `train.jsonl` | 1,845 | 89,562 |
| `val.jsonl` | 231 | 10,592 |
| `test.jsonl` | 231 | 10,760 |

## 4. Cross-Split Leakage Verification

| Check | `train_val` | `train_test` | `val_test` |
| --- | ---: | ---: | ---: |
| Exact overlap | 0 | 0 | 0 |
| Near-duplicate leakage (3-gram Jaccard ≥ 0.55) | 0 | 0 | 0 |
| Semantic embedding check | Not performed (no local embedding library installed) | — | — |
