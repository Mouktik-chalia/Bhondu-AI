# Phase 45 — Commercially-Safe English Corpus Expansion

**Date:** 2026-12-24  
**Registry JSON:** `reports/phase45/english_source_registry.json`  
**Comparison JSON:** `reports/phase45/source_comparison.json`  
**Downloads Executed?** **NO** (all downloads disabled by default)

## 1. Objective & Governance

Expand Bhondu AI's English training-data pipeline using legally defensible, scalable sources so the project is not solely dependent on Gutenberg legal clearance. Every source is evaluated on repository license, underlying content rights, attribution, share-alike, non-commercial restrictions, PII risks, and Indian copyright considerations.

- No dataset is marked `APPROVED` automatically.
- `HuggingFaceH4/no_robots` is explicitly **`REJECTED`** due to its `CC-BY-NC-4.0` non-commercial restriction.

## 2. Newly Audited Phase 45 English Sources

| Source | Origin | License | Intended Use | SA / NC | Classification |
| --- | --- | --- | --- | --- | --- |
| [OpenStax Textbooks](https://openstax.org/) | `licensed_third_party` | `CC-BY-4.0` | Pretraining | None / No NC | `CONDITIONAL` |
| [U.S. GovInfo Publications](https://www.govinfo.gov/) | `licensed_third_party` | US PD (17 U.S.C. § 105) | Pretraining | None / No NC | `NEEDS_LEGAL_REVIEW` |
| [Standard Ebooks](https://standardebooks.org/) | `licensed_third_party` | CC0 (formatting) / US PD | Pretraining | None / No NC | `NEEDS_LEGAL_REVIEW` |
| [The Stack v2 (Permissive)](https://huggingface.co/datasets/bigcode/the-stack-v2) | `licensed_third_party` | Per-repo OSS (MIT/Apache/BSD) | Pretraining | Filter out GPL / No NC | `NEEDS_LEGAL_REVIEW` |
| [Common Pile v0.1 (Non-Gutenberg)](https://huggingface.co/common-pile) | `licensed_third_party` | Open Def 2.1 / PD per subset | Pretraining | Subset-dependent / No NC | `NEEDS_LEGAL_REVIEW` |
| [HuggingFaceH4/no_robots](https://huggingface.co/datasets/HuggingFaceH4/no_robots) | `human_authored` | `CC-BY-NC-4.0` | SFT | None / **NC Blocked** | **`REJECTED`** |

## 3. Separate Corpus Scale Targets (Words)

| Corpus Stream | Stage 2 (Small-Model Exp) | Stage 3 (`base.yaml` Baseline) |
| --- | ---: | ---: |
| General English pretraining | 3,500,000 | 35,000,000 |
| English conversational SFT | 500,000 | 5,000,000 |
| Roman Hinglish instruction | 1,500,000 | 15,000,000 |

**Cost & Storage Notes:** No paid APIs are required for `CC-BY-4.0`, `Apache-2.0`, or public-domain sources. Exact storage and bandwidth figures depend on which subsets are cleared and are not fabricated prior to download.
