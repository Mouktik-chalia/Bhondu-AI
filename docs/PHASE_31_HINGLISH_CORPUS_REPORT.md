# Phase 31 — Roman Hinglish Corpus & Bilingual Staging Report

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Transparency Note:** The 500-example pilot is **deterministic template-composed synthetic data** (`origin: "synthetic"`, `is_human_written: false`, `generation_method: "deterministic_template_composer_v1"`). It is **NOT** human-written or LLM-generated conversation and is **NOT** approved for commercial training.

---

## 1. Pilot Generation & Validation (`data/synthetic/hinglish/pilot_500.jsonl`)

| Category | Target % | Generated |
| --- | ---: | ---: |
| `everyday_conversations` | 30% | **`150`** |
| `simple_explanations` | 20% | **`100`** |
| `questions_and_answers` | 20% | **`100`** |
| `indian_everyday_contexts` | 15% | **`75`** |
| `technical_educational` | 15% | **`75`** |
| **Total** | **100%** | **`500`** (`15,635` words) |

Validation (`scripts/validate_hinglish_corpus.py` -> `data/audits/hinglish/validation_summary.json`):
- **Status:** **`PASS`** (`valid=500`, `invalid=0`, `duplicates=0`, `Devanagari=0`, `PII patterns=0`).

---

## 2. Unified English + Hinglish Staging Results (`data/processed/bilingual_staging/`)

*(Staging only — `approved_for_commercial_training: false`, `data/manifest.json` untouched.)*

| Metric | Measured Value |
| --- | ---: |
| Unique records after exact dedup | **`35,856`** (`2` exact duplicates removed) |
| Total words | **`2,245,769`** |
| **English share (words)** | **`99.04%`** |
| **Roman Hinglish share (words)** | **`0.68%`** |
| **Mixed-language share (words)** | **`0.27%`** |
| Train split (`80%`) | `28,684` records (`1,798,695` words) |
| Val split (`10%`) | `3,586` records (`219,625` words) |
| Test split (`10%`) | `3,586` records (`227,449` words) |
| Cross-split overlap | `train_val=0`, `train_test=0`, `val_test=0` |

> **Honest Gap vs. Provisional 70/30 Target:** Current Roman Hinglish + mixed content is only **~0.95%** of total words — far below the provisional `30%` target. Substantial natural, approved Roman Hinglish conversational data is still needed before real bilingual training.

---

## 3. Known Limitations

- Because no external generation LLM/API was called offline, `generate_hinglish_corpus.py` uses deterministic slot composition over curated Roman Hinglish frames; it validates the pipeline cleanly but has lower diversity than natural human dialogues.
- All 23 Gutenberg books remain pending India-specific copyright & edition clearance and are **not** included in `data/manifest.json`.
