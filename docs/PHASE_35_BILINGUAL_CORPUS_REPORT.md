# Phase 35 — Bilingual Corpus Integration Report

**Date:** 2026-12-24  
**Output directory:** `data/processed/bilingual_balanced_staging_v5/`  
**Balance summary:** `data/processed/bilingual_balanced_staging_v5/balance_summary.json`  
**Leakage check:** `data/processed/bilingual_balanced_staging_v5/leakage_check.json`

> **Legal Status:** Gutenberg English books remain `human_legal_review_required`. All Hinglish records remain `synthetic` / `pending_review`. `approved_for_commercial_training = false`.

## 1. Balanced Corpus Metrics (`target_english_word_ratio = 0.70`)

Integrated Phase 33 accepted Hinglish (`999` rows) + Phase 35 accepted (`0` rows — pending live provider run) + provisional cleaned Gutenberg English staging:

| Metric | English | Roman Hinglish | Mixed | Total |
| --- | ---: | ---: | ---: | ---: |
| Word count | 77,649 | 22,607 | 10,658 | 110,914 |
| **Word-level %** | **70.01%** | **20.38%** | **9.61%** | **100.00%** |
| Record count | 1,268 | 780 | 259 | 2,307 |
| **Record-level %** | **54.96%** | **33.81%** | **11.23%** | **100.00%** |

- **Unselected English pool preserved separately:** `34,048` records
- **Splits (`80/10/10`, `seed=42`):** `train = 1,845`, `val = 231`, `test = 231`
- **Exact overlap:** `train_val = 0`, `train_test = 0`, `val_test = 0`
- **Near-duplicate leakage (3-gram Jaccard ≥ 0.55):** `train_val = 0`, `train_test = 0`, `val_test = 0`
