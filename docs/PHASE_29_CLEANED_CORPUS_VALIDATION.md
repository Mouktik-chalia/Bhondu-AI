# Phase 29 — Cleaned Gutenberg Corpus Validation

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Validator:** [validate_cleaned_gutenberg.py](../scripts/validate_cleaned_gutenberg.py) | **Tests:** [test_validate_cleaned_gutenberg.py](../tests/test_validate_cleaned_gutenberg.py)
> **Machine-Readable Results:** [validation_summary.json](../data/audits/gutenberg/validation_summary.json)
> **Status:** Read-only validation — **no raw or cleaned books modified, no books approved, `data/manifest.json` untouched.**

---

## 1. Exact Validation Metrics (All 3 Books)

| ID | Book | Status | SHA-256 (In / Out) | Body Word Ret. | Body Char Ret. | Para Ret. | Chapters (Raw → Clean) | Quotes (Raw → Clean) | Passages Matched | Boilerplate Hits | 1894 Caption Hits | Ends Cleanly |
| ---: | --- | :---: | :---: | ---: | ---: | ---: | :---: | :---: | :---: | ---: | ---: | :---: |
| `11` | *Alice's Adventures in Wonderland* | **`PASS`** | `True / True` | **`100.0%`** | `97.66%` | `100.0%` | `24 → 24` | `2,231 → 2,231` | **`20 / 20`** | `0` | `0` | **`True`** *(`THE END`)* |
| `84` | *Frankenstein* | **`PASS`** | `True / True` | **`100.0%`** | `98.24%` | `100.0%` | `56 → 56` | `773 → 773` | **`20 / 20`** | `0` | `0` | **`True`** |
| `1342` | *Pride and Prejudice* | **`PASS`** | `True / True` | **`99.89%`** | `97.81%` | `98.68%` | `61 → 61` | `3,806 → 3,806` | **`20 / 20`** | `0` | **`0`** | **`True`** |

---

## 2. Phase 29.1 Corrections Applied

- **`id=11` (*Alice*):** `validate_cleaned_gutenberg.py` now recognizes standalone trailing `THE END` as a valid literary book ending (`THE END` is preserved inside the cleaned file).
- **`id=1342` (*Pride and Prejudice*):** `clean_gutenberg.py` now strips inline and multiline-wrapped `[_Copyright 1894 by George\nAllen._]` spans (`33 → 35` captions removed) while preserving surrounding text (`“The entreaties of several”` and any legitimate prose mentioning the word *copyright* remain intact).
- **Suspicious deletions:** **None.** All 3 books pass with **`0` boilerplate hits**, **`0` 1894 caption hits**, **`60 / 60` matched passages**, identical chapter counts, and identical quote counts.
