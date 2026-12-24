# Phase 34 — Tokenizer Readiness Audit

**Date:** 2026-12-24  
**Script:** `scripts/audit_tokenizer_phase34.py`  
**Machine-readable summary:** `data/audits/hinglish/phase34/tokenizer_readiness_v4.json`  
**Tokenizer modified?** `false` (`data/tokenizer/tokenizer.json` untouched)

## 1. Overall Measurements vs. Prior Audit (Phase 31)

| Metric | Phase 31 Audit (5 probes) | Phase 34 Audit (`2,307` staged rows) |
| --- | ---: | ---: |
| Active vocabulary size | 501 | 501 |
| Target vocabulary size | 8,000 | 8,000 |
| Special token IDs | `PAD=256, UNK=257, BOS=258, EOS=259` | `PAD=256, UNK=257, BOS=258, EOS=259` |
| Total characters audited | 183 | 609,124 |
| Total tokens | 156 | 480,206 |
| Avg chars / token | 1.1731 | **1.2685** |
| Avg tokens / record | — | **208.15** (max `1,964`) |
| Unknown token count (`UNK=257`) | 0 | **0** (`0.0%`) |
| UTF-8 round-trip accuracy | 100.0% | **100.0%** (`2,307 / 2,307`) |

## 2. Per-Language Group Efficiency

| Language Group | Records | Chars | Tokens | Avg Chars / Token | Avg Tokens / Record | UNK | Round-Trip OK |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `english` | 1,268 | 413,980 | 321,474 | 1.2878 | 253.53 | 0 | 100.0% |
| `mixed` | 259 | 57,898 | 47,167 | 1.2275 | 182.11 | 0 | 100.0% |
| `roman_hinglish` | 780 | 137,246 | 111,565 | 1.2302 | 143.03 | 0 | 100.0% |

## 3. Context-Length Compatibility

| Context Window | Records Fitting | Fit % | Records Exceeding |
| --- | ---: | ---: | ---: |
| `256` | 1,865 | 80.84% | 442 |
| `512` | 2,127 | 92.20% | 180 |
| `1024` | 2,276 | 98.66% | 31 |
| `2048` | 2,307 | 100.00% | 0 |

## 4. Vocabulary Size Recommendation

- **Recommended future vocabulary size:** `8,000` tokens (matching existing model YAML configs).
- **Rationale:** At `501` active tokens, compression is near raw byte-level (`1.27` chars/token), inflating sequence lengths so `19.2%` of staged records exceed a `256`-token context window. Retraining to `8,000` tokens on the approved bilingual training split only will materially improve chars/token while keeping embedding memory compact for Google Colab Free T4 training.
