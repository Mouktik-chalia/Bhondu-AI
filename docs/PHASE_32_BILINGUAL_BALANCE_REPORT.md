# Phase 32 — Balanced Bilingual Corpus Report

> **Date:** `2026-12-24`
> **Staging Output:** `data/processed/bilingual_balanced_staging/`
> **Summary JSON:** [balance_summary.json](../data/processed/bilingual_balanced_staging/balance_summary.json)
> **Status:** Staging only — `approved_for_commercial_training: false`, `data/manifest.json` untouched. Zero Hinglish records were duplicated to inflate ratios; unselected English records are preserved separately in `unselected_english_pool.jsonl`.

## Pool & Selection Summary
- **Available English pool:** `35,274` paragraphs (`2,224,308` words) from 23 cleaned Gutenberg books *(unapproved)*
- **Available Hinglish + mixed pool:** `5,582` records (`272,399` words)
- **Duplicates removed before balancing/splitting:** `2` | **Rejected (`invalid_empty`):** `6`
- **Selected English:** `10,352` records (`635,635` words)
- **Excluded English saved separately:** `24,922` records (`unselected_english_pool.jsonl`)

## Measured Ratios (`15,934` Records / `908,034` Words)

| Language Class | Record Count | Record % | Word Count | Word % |
| --- | ---: | ---: | ---: | ---: |
| **`english`** | `10,352` | **`64.97%`** | `635,635` | **`70.00%`** |
| **`roman_hinglish`** | `5,486` | **`34.43%`** | `266,062` | **`29.30%`** |
| **`mixed`** | `96` | **`0.60%`** | `6,337` | **`0.70%`** |
| **Combined Hinglish + Mixed** | **`5,582`** | **`35.03%`** | **`272,399`** | **`30.00%`** |

## Deterministic 80/10/10 Splits (Zero Cross-Split Overlap)

| Split | Records | Words |
| --- | ---: | ---: |
| `train.jsonl` | `12,748` | `721,641` |
| `val.jsonl` | `1,593` | `93,465` |
| `test.jsonl` | `1,593` | `92,928` |

- **Overlap check:** `train_val = 0`, `train_test = 0`, `val_test = 0`.
