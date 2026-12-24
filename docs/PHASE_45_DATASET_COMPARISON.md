# Phase 45 — English Source Comparison (Pretraining vs. SFT)

**Date:** 2026-12-24  
**Machine-Readable Report:** `reports/phase45/source_comparison.json`

## Top 5 Promising English Sources

| Priority | Source | Intended Use | Format | License | Scale Note | Verdict |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `openstax_textbooks_cc_by` | Pretraining | Long-form educational prose | `CC-BY-4.0` | Dozens of textbooks (multi-M words; unverified) | `CONDITIONAL` |
| 2 | `openassistant_oasst1` | SFT | Multi-turn human dialogue trees | `Apache-2.0` | 161,443 msgs / 10k+ trees (~160 MB on card) | `CONDITIONAL` |
| 3 | `databricks_dolly_15k` | SFT | Instruction / response pairs | `CC-BY-SA-3.0` | ~15k records (~13.1 MB JSONL on card) | `CONDITIONAL` |
| 4 | `local_gutenberg_23_books` | Pretraining | Classic literature (already local) | US PD (India review pending) | 2,253,611 cleaned words | `NEEDS_LEGAL_REVIEW` |
| 5 | `common_pile_comma_v01_non_gutenberg` | Pretraining | Curated diverse PD/CC-BY/OSS | Open Def 2.1 / PD | ~8 TB full raw (subset-selectable) | `NEEDS_LEGAL_REVIEW` |

## Key Trade-Offs

- **OpenStax (`CC-BY-4.0`)** is the strongest *modern explanatory* English pretraining candidate because it avoids share-alike obligations and provides peer-reviewed educational structure (just strip embedded third-party figures/sidebars).
- **OASST1 (`Apache-2.0`)** is the strongest English *multi-turn SFT* candidate (permissive, human-authored, no SA), requiring PII/toxicity filtering before ingestion.
- **Dolly-15k (`CC-BY-SA-3.0`)** is clean and compact but requires accepting CC-BY-SA obligations.
- **Local Gutenberg (23 books)** is already downloaded and SHA-256 verified, requiring only Indian copyright + edition sign-off.
- **No Robots (`CC-BY-NC-4.0`)** is rejected outright for commercial training.
