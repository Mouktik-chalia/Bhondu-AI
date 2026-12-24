# Phase 43 — Staged Corpus Scale & Diversity Plan

**Date:** 2026-12-24  
**Machine-Readable Targets:** `reports/phase43/corpus_targets.json`

## 1. Current Verified Approved Baseline (from Phase 42)

- **English approved:** `0` words (`23` Gutenberg books totaling `2,253,611` words remain `PENDING_LEGAL_REVIEW`)
- **Roman Hinglish approved:** `20,421` words (`725` rubric-complete, safety-`PASS`, **synthetic** human-reviewed records)
- **Total commercially approved:** **`20,421` words**

## 2. Staged Corpus Targets & Exact Gaps

| Stage | Purpose | English Target | Hinglish Target | Total Target | Mix (EN / HI-Latn) | Total Gap vs. Current |
| --- | --- | ---: | ---: | ---: | :---: | ---: |
| **Stage 1: Pipeline Smoke** | End-to-end training/eval/checkpoint check | 100,000 | 20,000 | 120,000 | 83.3% / 16.7% | **100,000** |
| **Stage 2: Small-Model Experiment** | Meaningful ~1M–3M param bilingual experiment | 3,500,000 | 1,500,000 | 5,000,000 | 70.0% / 30.0% | **4,979,579** |
| **Stage 3: Base Model Baseline** | First credible `configs/base.yaml` (13.8M params) | 35,000,000 | 15,000,000 | 50,000,000 | 70.0% / 30.0% | **49,979,579** |

## 3. Diversity Priorities & Missing Patterns

Existing Phase 42 approved records (`725` conversations, `91.73%` Roman Hinglish / `7.65%` mixed / `0.62%` English, avg `28.17` words) are clean and well-reviewed, **but lack**:
- **Scale & long-form context:** max length is `44` words (`271` chars) — no multi-paragraph explanations or reasoning chains.
- **True multi-turn depth:** mostly single user/assistant exchange pairs.
- **Code-switching category:** `0 / 100` reviewed (still pending in Phase 38 ledger).
- **Natural human-authored variety:** all `725` records are `origin="synthetic"` (`human_written=false`); future growth must prioritize `human_authored` and `licensed_third_party` sources and avoid template collapse.
- **Script policy:** Roman script only; Devanagari remains excluded from the target corpus.
