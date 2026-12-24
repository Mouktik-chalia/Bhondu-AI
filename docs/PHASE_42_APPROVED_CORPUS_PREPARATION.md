# Phase 42 — Approved Hinglish Corpus Preparation & Quality Audit

**Date:** 2026-12-24  
**Script:** `scripts/prepare_phase42_approved_corpus.py`  
**Output Dataset:** `data/processed/phase42_approved/`  
**Machine-Readable Report:** `reports/phase42/corpus_quality_report.json`

## 1. Strict Extraction Summary

Only records from `data/reviews/phase39/hinglish_decisions_log.jsonl` satisfying **all** gates were extracted:
- `decision == "APPROVE"`
- Complete 6-dimension rubric scores (integers `0–5`)
- `safety_privacy == "PASS"`
- Non-empty `reviewer_id`, ISO `decision_date`, and `decision_reason`
- Zero Devanagari characters, zero PII patterns, zero duplicates
- Gutenberg books strictly **excluded**

| Category | Records |
| --- | ---: |
| Phase 38 Hinglish ledger total | 999 |
| Unique decisions in append-only log | 899 |
| Remaining pending (unreviewed, `code_switching`) | 100 |
| Excluded — `NEEDS_REVISION` | 156 |
| Excluded — legacy unscored `APPROVE` (missing rubric) | 18 |
| **Extracted rubric-complete approved subset** | **725** |

Excluded legacy unscored `APPROVE` IDs (no rubric scores in Phase 39 manual entries):
`hg_v3_casual_daily_001`–`006`, `008`–`019` (18 records; untouched in the append-only log).

> **Provenance Disclosure:** All 725 approved records originate from synthetic generation (`origin="synthetic"`, `human_written=false`) and were human-reviewed. They are **not** human-authored conversations.

## 2. Reproducible Splits (`seed=42`, stratified by category)

| Split | Records | Words |
| --- | ---: | ---: |
| `train` | 583 | 16,437 |
| `val` | 71 | 2,032 |
| `test` | 71 | 1,952 |
| **Total** | **725** | **20,421** |

- **Split leakage check:** `0` ID overlaps, `0` exact text overlaps, `0` normalized text overlaps across all split pairs.

## 3. Dataset Quality Audit

### Language Distribution (lexical marker classifier)

| Class | Records | Words | Share of Words |
| --- | ---: | ---: | ---: |
| `roman_hinglish` | 660 | 18,733 | 91.73% |
| `mixed` | 60 | 1,562 | 7.65% |
| `english` | 5 | 126 | 0.62% |

### Category Balance (9 approved categories; `code_switching` has 0 reviewed)

| Category | Records |
| --- | ---: |
| `tech_programming` | 93 |
| `problem_solving` | 91 |
| `qa_detailed` | 84 |
| `shopping_money` | 83 |
| `college_student` | 81 |
| `friend_to_friend` | 81 |
| `multi_turn` | 77 |
| `explanations_teaching` | 72 |
| `casual_daily` | 63 |

### Diversity, Lengths & Rubric Averages

- **Vocabulary diversity:** `20,453` alpha tokens, `4,471` unique alpha types, **TTR = `0.2186`**.
- **Conversation words:** min `15`, p50 `27.0`, mean `28.17`, p90 `34.0`, max `44` (user mean `8.50`, assistant mean `17.67`).
- **Conversation chars:** min `106`, p50 `176.0`, mean `176.49`, p90 `215.0`, max `271`.
- **Average rubric scores (0–5):** `nat=4.99`, `coh=5.00`, `rel=5.00`, `help=4.75`, `fact=4.84`, `div=4.06`.
- **Integrity checks:** `0` exact duplicates, `0` normalized duplicates, `0` near-duplicates (`>= 0.88`), `0` malformed records, `0` Devanagari, `0` PII, `0` safety failures.
