# Phase 23 — Cosmopedia Filter Calibration & Corpus Decision

> **Date:** `2026-12-24`
> **Project:** Bhondu AI (`C:\Users\Mouktik\Desktop\LLM\bhondu-ai`)
> **Manifest Status:** `data/manifest.json` untouched — **NO dataset is legally approved.**

---

## 1. Root-Cause Findings & Surgical Rule Fixes

| Finding | Subset / Row | Exact Cause | Change Applied in `scripts/clean_cosmopedia.py` |
| --- | --- | --- | --- |
| **Substring false positive (`"as an ai"`)** | `stories` `448`, `594`, `991` | Raw substring matched `"w`**`as an ai`**`r"` (`448`, `594`) and `"w`**`as an ai`**`rcraft"` (`991`) | Replaced raw substring checks with **word-bounded regex** (`\bas an ai\b`, `\bi cannot fulfill\b`, `\[your name\]`, `\[your username\]`, `\[insert(?:\s|\])`, `\blorem ipsum\b`). |
| **Trailing display LaTeX equation** | `openstax` `757` | Ended cleanly with `$$x\_f = 190\ \text{m}$$` | Exempted balanced trailing `$$...$$` display math lines. |
| **Trailing parenthetical note** | `openstax` `566` | Ended cleanly with `(omitted for this format)` | Exempted complete balanced trailing `(...)` lines. |
| **Confirmed true positives (kept rejected)** | `openstax` `337`, `846` | `[Insert picture of blank coordinate plane...]`, `[Insert Figure 1 caption here: ...]` | Kept rejected under `\[insert(?:\s|\])`. |

---

## 2. Before / After Cleaning Comparison (2,000 Existing Samples)

| Subset | Metric | Before (Phase 21) | After (Phase 23) | Delta |
| --- | --- | ---: | ---: | ---: |
| **`openstax`** | Accepted | `903` | **`906`** | **`+3`** |
| **`openstax`** | Rejected | `97` | **`94`** | **`-3`** |
| **`openstax`** | Retention % | `90.3%` | **`90.6%`** | **`+0.3%`** |
| **`openstax`** | `mid_sentence_truncation` | `52` | `49` | `-3` |
| **`stories`** | Accepted | `992` | **`995`** | **`+3`** |
| **`stories`** | Rejected | `8` | **`5`** | **`-3`** |
| **`stories`** | Retention % | `99.2%` | **`99.5%`** | **`+0.3%`** |
| **`stories`** | `excessive_boilerplate` | `5` | `2` | `-3` |

*(Remaining `openstax` reasons: `mid_sentence_truncation: 49`, `broken_year_citation: 26`, `base64_garbage: 12`, `broken_latex: 4`, `html_clutter: 4`, `excessive_boilerplate: 3`, `repeated_line_spam: 3`. Remaining `stories` reasons: `mid_sentence_truncation: 3`, `excessive_boilerplate: 2`, `broken_year_citation: 1`, `garbled_multilingual: 1`.)*

---

## 3. Separate Corpus Decisions

| Dimension | Decision | Rationale |
| --- | --- | --- |
| **`openstax` — English Pretraining Quality** | **`ACCEPTABLE FOR ENGLISH PRETRAINING`** *(cleaned)* | Clean, well-structured English (`90.6%` retention after removing truncations, base64 loops, HTML/LaTeX errors, and `[Insert ...]` blanks). |
| **`stories` — English Pretraining Quality** | **`ACCEPTABLE FOR ENGLISH PRETRAINING`** *(cleaned, monitor tropes)* | Highest retention (`99.5%`), fluent narrative/forum English. Still contains repetitive Mixtral tropes (`Once upon a time`, `bustling`, `quaint`), so consider blending/down-weighting if desired. |
| **Legal Seed-Data Clearance** | **`PENDING HUMAN LEGAL REVIEW`** | `openstax` (`seed_data=openstax`, CC BY outlines) has stronger provenance than `stories` (`seed_data=ultrachat` 576 + `openhermes2.5` 424). Neither is approved solely from the Hugging Face Apache 2.0 badge. |
| **Commercial-Use Readiness** | **`NOT YET CLEARED`** | Do not use commercially or mark `approved` in `data/manifest.json` until you personally review the upstream seed-dataset terms (`openstax` vs. `ultrachat` / `openhermes2.5`) and confirm acceptance. |

---

## 4. Next Step

Complete your personal legal sign-off for the chosen English subset(s) (starting with **`openstax`** is lowest risk) alongside a **Roman Hinglish** source plan, record approved entries in `data/manifest.json`, and then prepare the starter English + Roman Hinglish corpus and retrain `data/tokenizer/tokenizer.json` to `8000` active tokens.
