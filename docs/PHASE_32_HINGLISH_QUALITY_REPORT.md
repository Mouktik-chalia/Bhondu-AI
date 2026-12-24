# Phase 32 — Roman Hinglish Quality & Diversity Report

> **Date:** `2026-12-24`
> **Machine-Readable Summary:** [quality_summary.json](../data/audits/hinglish/phase32/quality_summary.json)
> **Manual Review Sample:** `data/audits/hinglish/phase32/review_sample_100.jsonl` (`100` rows, `seed=42`)
> **Transparency Note:** Automated scores do **not** prove human-level naturalness. Both pilots (`500` + `5,000`) are deterministic template-composed **synthetic** data (`origin: "synthetic"`, `is_human_written: false`).

## Measured Metrics (`5,500` Total Synthetic Records)

| Metric | Value |
| --- | ---: |
| Total records | **`5,500`** (`500` Phase 31 + `5,000` Phase 32) |
| Empty / Malformed records | `0 / 0` |
| Exact duplicate rows | **`0`** |
| Near-duplicate rows (`Jaccard >= 0.75`) | **`2`** |
| Repeated 12-word prefix rows | `1` |
| Total words / Unique vocab words | `266,573` / **`1,149`** |
| Type-Token Ratio (TTR) | **`0.00431`** *(low diversity — expected for template composition)* |
| Avg sentence words (range) | `14.43` (`1` – `28`) |
| Avg Hinglish marker ratio | `0.2272` |
| Devanagari contaminated rows | **`0`** (`100.0%` Roman-script compliant) |
| Non-ASCII rows (em-dashes `—`) | `2,401` |
| PII pattern rows | **`0`** |
| Avg heuristic quality score | `100.0` *(structural compliance only)* |

## Honest Assessment & Limitations
- Structural hygiene is spotless (`0` exact dups, `0` Devanagari, `0` PII), **but** `TTR = 0.00431` and repeated endings (`422–500×` each across 10 assistant style templates) confirm this pilot is **NOT** a replacement for genuinely diverse human or reviewed natural Roman Hinglish conversations.
- Use `review_sample_100.jsonl` for manual inspection before any real training inclusion.
