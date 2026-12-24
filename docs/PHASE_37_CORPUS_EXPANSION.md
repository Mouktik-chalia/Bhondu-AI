# Phase 37 — Commercial-Safe Corpus Expansion Report

**Date:** 2026-12-24  
**Scripts:**
- `scripts/audit_corpus_sources.py`
- `scripts/ingest_approved_datasets.py`
- `scripts/validate_corpus_quality.py`  
**Machine-readable reports:**
- `data/audits/phase37/existing_sources_audit.json`
- `data/audits/phase37/corpus_quality_report.json`

> **Strict Constraints Honored:** Zero paid APIs used, zero new large datasets downloaded automatically, zero training started, and `data/manifest.json`, `data/tokenizer/tokenizer.json`, model code, and existing checkpoints were NOT modified.

## 1. Existing Corpus Size (Verified On Disk)

| Corpus Pool | Files / Records | Words | Status |
| --- | ---: | ---: | --- |
| Commercially approved (`data/manifest.json`) | 0 | **0** | Pending legal review |
| Gutenberg cleaned English (`baseline` + `expansion`) | 23 books | **2,253,611** | Provisional (`human_legal_review_required`) |
| Phase 33 accepted synthetic Roman Hinglish | 999 records | **28,361** | Provisional (`pending_human_review`) |
| Phase 31+32 template Hinglish (`pilot_500` + `pilot_5000`) | 5,500 records | **266,573** | **Quarantined** (template collapse) |
| Phase 35 `pilot_10000_v5.jsonl` | 0 records | **0** | Empty (no provider configured) |

## 2. Validated Bilingual Staging v5 (`data/processed/bilingual_balanced_staging_v5/`)

- **Total records / words:** `2,307` / `110,914`
- **Word-level distribution:**
  - `english`: **`70.01%`**
  - `roman_hinglish`: **`20.38%`**
  - `mixed`: **`9.61%`**
- **Splits (`80/10/10`, `seed=42`):** `train = 1,845`, `val = 231`, `test = 231`
- **Duplicates:** `0` exact, `0` near-duplicates (3-gram Jaccard ≥ 0.55)
- **Quality flags:** `{'low_information_too_short': 1}`
- **Cross-split leakage:** `exact = 0/0/0`, `near_duplicate = 0/0/0`

## 3. Newly Downloaded / Processed External Datasets

- **`0` new large external datasets downloaded** in this phase, per the rule: *"Before downloading large datasets, report their size, source and license status."*
- Candidate sizes, sources, and license verdicts are documented in `docs/PHASE_37_LICENSE_AUDIT.md`.
- Once human review approves any candidate, `scripts/ingest_approved_datasets.py --spec <approved_spec.json> --execute` performs resumable HTTPS downloads with SHA-256 verification and strict license-gate enforcement.

## 4. Remaining Blockers Before Commercial Training

1. **Legal clearance:** Complete India-specific copyright/edition review for the 23 Gutenberg books and source-level review for any external English corpus (e.g., FineWeb, Common Pile).
2. **Roman Hinglish scale:** `28,361` usable synthetic words is far too small for fluent conversation. Collect licensed or original first-party human-authored Roman Hinglish conversations (or generate with a locally hosted model such as Ollama once installed).
3. **Human review:** Complete the 200-row `UNREVIEWED` worksheet from Phase 34 (`data/audits/hinglish/phase34/human_review_worksheet_200.csv`).
4. **Tokenizer retraining:** Retrain from `501` to `8,000` tokens on the approved training split only.
