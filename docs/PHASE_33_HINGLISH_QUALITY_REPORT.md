# Phase 33 — Hinglish Quality Scoring & Before/After Report

**Date:** 2026-12-24  
**Scorer:** `scripts/score_hinglish_quality.py` (schema version 3)  
**Machine-readable summaries:**
- Baseline (Phase 31+32 re-scored): `data/audits/hinglish/phase33/baseline_phase32_rescored/quality_summary.json`
- Phase 33 v3: `data/audits/hinglish/phase33/quality_summary.json`

> **Honesty Note:** Automated scores are transparent heuristics only; they do **NOT** prove human-level naturalness. All v3 records are explicitly labelled `origin="synthetic"`, `is_human_written=False`, and `generation_method="model_assisted_authoring_v3"`.

## 1. Apples-to-Apples Comparison (Repaired Phase 33 Scorer)

| Metric | Phase 31+32 (`5,500` rows) | Phase 33 v3 (`1,000` rows) | Change |
| --- | ---: | ---: | --- |
| Total records | 5,500 | 1,000 | Curated rebuild |
| Content words | 254,573 | 26,202 | Shorter, denser diversity |
| Unique vocabulary words | 1,147 | 5,489 | **+4.78×** unique words despite 5.5× fewer rows |
| Type-Token Ratio (TTR) | 0.00451 | 0.20949 | **+46.4×** |
| Exact duplicates | 0 | 0 | Same |
| Normalized duplicates | 0 | 0 | Same |
| Near-duplicates (3-gram Jaccard >= 0.55) | 4,912 (89.3%) | 0 (0.0%) | **Eliminated** |
| Unique 3-gram ratio | 0.09684 | 0.96868 | **+10.0×** |
| Unique skeleton ratio | 0.05691 | 0.95600 | **+16.8×** |
| Repeated 6-word openings | 350 (max 200) | 0 (max 1) | **Eliminated** |
| Repeated 6-word endings | 5,424 (max 500) | 0 (max 1) | **Eliminated** |
| Repeated 5-word assistant endings | 5,425 (max 525) | 0 (max 1) | **Eliminated** |
| Repeated multi-turn structures | 156 | 0 | **Eliminated** |
| Devanagari contamination | 0 | 0 | Compliant |
| PII pattern hits | 0 | 0 | Clean |
| Accepted / Rejected | 588 / 4,912 | 999 / 1 | **99.9% pass rate** |

## 2. Component Scores & Penalties

| Component / Penalty | Phase 31+32 | Phase 33 v3 |
| --- | ---: | ---: |
| Structural diversity score (0–100) | 9.49 | 100.00 |
| Vocabulary diversity score (0–100) | 2.25 | 100.00 |
| Opening/ending diversity score (0–100) | 0.00 | 100.00 |
| Script compliance score (objective) | 100.00 | 100.00 |
| Readability score (heuristic) | 92.71 | 97.84 |
| Code-switching naturalness (subjective heuristic) | 81.65 | 88.02 |
| Conversation coherence (subjective heuristic) | 100.00 | 99.95 |
| Template reuse penalty | −35.00 | −1.76 |
| Repetition penalty | −35.00 | 0.00 |
| Near-duplicate penalty | −40.00 | 0.00 |
| Artificial marker penalty | 0.00 | 0.00 |
| **Overall quality score (heuristic)** | **0.00** | **97.88** |

## 3. Single Rejected Record Analysis

- `hg_v3_multi_turn_078` was rejected with reason `["incoherent_short_reply"]` because its first assistant turn is the 2-word clarifying question `"Example bata?"` before giving a detailed follow-up answer (`"Wo hata do! Code khud 'what' batata hai; comments sirf non-obvious 'why' aur edge cases ke liye rakho."`).
- This is a **minor heuristic false positive** on short clarifying questions, kept unedited so the pipeline remains transparent and conservative.

## 4. Honest Limitations

1. Automated metrics measure surface diversity, lexical variety, script compliance, and shingle overlap — they **cannot** certify naturalness, cultural fluency, or factual accuracy.
2. `data/audits/hinglish/phase33/manual_review_sample.jsonl` (100 rows) is exported specifically for human review.
3. Because v3 is `1,000` records (`26,202` content words), it is a **high-quality pilot**, not yet a large-scale training corpus.
