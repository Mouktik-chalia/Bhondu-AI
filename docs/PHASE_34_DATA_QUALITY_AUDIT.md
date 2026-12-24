# Phase 34 — Deep Data Quality Audit

**Date:** 2026-12-24  
**Script:** `scripts/audit_phase34.py`  
**Machine-readable summary:** `data/audits/hinglish/phase34/deep_audit_summary.json`  
**Human review worksheet (200 rows, ALL `UNREVIEWED`):**
- `data/audits/hinglish/phase34/human_review_worksheet_200.jsonl`
- `data/audits/hinglish/phase34/human_review_worksheet_200.csv`

> **Honesty Note:** No human review has been performed in this phase. Every record in the 200-row worksheet is explicitly marked `review_decision: "UNREVIEWED"`.

## 1. Existing Corpus Sources Audited (`6,500` total pool records)

| Source | Path | Records | Total Words | Unique Words | TTR |
| --- | --- | ---: | ---: | ---: | ---: |
| `pilot_500` | `data/synthetic/hinglish/pilot_500.jsonl` | 500 | 15,635 | 770 | 0.04925 |
| `pilot_5000` | `data/synthetic/hinglish/pilot_5000.jsonl` | 5,000 | 250,938 | 637 | 0.00254 |
| `pilot_1000_v3` | `data/synthetic/hinglish/pilot_1000_v3.jsonl` | 1,000 | 28,402 | 5,489 | 0.19326 |
| `phase33_accepted` | `data/audits/hinglish/phase33/accepted_records.jsonl` | 999 | 28,361 | 5,484 | 0.19336 |
| `phase33_rejected` | `data/audits/hinglish/phase33/rejected_records.jsonl` | 1 | 41 | 36 | 0.87805 |
| `phase33_manual_review` | `data/audits/hinglish/phase33/manual_review_sample.jsonl` | 100 | 2,815 | 1,314 | 0.46679 |

## 2. Human Review Worksheet Composition (`200` rows, `seed=42`)

| Source File | Included Rows | Status |
| --- | ---: | --- |
| `data/audits/hinglish/phase33/rejected_records.jsonl` | 1 (all rejected) | `UNREVIEWED` |
| `data/synthetic/hinglish/pilot_500.jsonl` | 20 | `UNREVIEWED` |
| `data/synthetic/hinglish/pilot_5000.jsonl` | 40 | `UNREVIEWED` |
| `data/audits/hinglish/phase33/manual_review_sample.jsonl` | 100 | `UNREVIEWED` |
| `data/audits/hinglish/phase33/accepted_records.jsonl` | 39 | `UNREVIEWED` |
| **Total** | **200** | **200 `UNREVIEWED`** |

## 3. Quality Engine Findings (`quality_v4/quality_summary.json`)

Evaluated on the `999` Phase 33 accepted records with the upgraded scorer:
- **Objective compliance score:** `100.0 / 100` (`0` Devanagari, `0` PII, `0` empty/malformed, `0` exact duplicates)
- **Structural diversity score:** `100.0 / 100` (`unique_skeleton_ratio=0.95596`, `unique_trigram_ratio=0.96872`)
- **Vocabulary diversity score:** `100.0 / 100` (`TTR=0.20959`, `5,484` unique content words)
- **Conversation quality heuristic:** `94.01 / 100`
- **Overall heuristic score:** `97.88 / 100`
- **Category diversity:** `10` categories, normalized entropy score `100.0` (`99`–`100` per category)
- **Response length diversity:** `medium = 927`, `short = 72`, `long = 0` (note: adding longer multi-paragraph answers in future v4 batches is recommended)
- **Semantic embeddings:** `semantic_embedding_available = false`, `semantic_dedup_performed = false`
