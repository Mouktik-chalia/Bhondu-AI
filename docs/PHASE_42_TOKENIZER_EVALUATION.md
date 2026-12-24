# Phase 42 — Tokenizer Evaluation (Active 501 vs. Experimental 8k Target)

**Date:** 2026-12-24  
**Active Tokenizer (READ-ONLY, untouched):** `data/tokenizer/tokenizer.json`  
**Experimental Tokenizer:** `reports/phase42/experimental_tokenizer_8k/tokenizer.json`  
**Machine-Readable Report:** `reports/phase42/tokenizer_comparison.json`

## 1. Evaluation Setup

- Active byte-level BPE tokenizer (`501` tokens, `241` merges) was loaded read-only and **not modified**.
- A separate experimental `BPETokenizer` (`vocab_size=8000` target, `min_frequency=2`) was trained strictly on `data/processed/phase42_approved/train.txt` (`583` records).
- Because the approved training split is small (`4,679` unique chunks), BPE stopped naturally at **`4,114` actual tokens** (`3,854` merges) before reaching `8,000`.
- Both tokenizers preserve identical special token IDs: `<|pad|>=256`, `<|unk|>=257`, `<|bos|>=258`, `<|eos|>=259`.

## 2. Held-Out Evaluation Set Comparison (`val + test`, 142 records)

| Metric | Active (`501` tok) | Experimental (`4,114` / 8k target) |
| --- | ---: | ---: |
| Actual vocab size | 501 | 4,114 |
| Learned merges | 241 | 3,854 |
| Total tokens | 20,526 | **10,919** (**46.8% reduction**) |
| Unknown tokens (`<|unk|>`) | 0 | 0 |
| Round-trip decode failures | 0 | 0 |
| Tokens / word | 5.152 | 2.741 |
| Chars / token | 1.216 | **2.286** |
| Seq length (min / p50 / mean / p90 / max) | 95 / 143 / 144.55 / 175 / 217 | 49 / 76 / 76.89 / 93 / 120 |
| Fit within `128` context window | 26.76% | **100.00%** |
| Fit within `256` context window | 100.00% | 100.00% |

## 3. Full Approved Corpus Comparison (725 records, 20,421 words)

| Metric | Active (`501` tok) | Experimental (`4,114` / 8k target) |
| --- | ---: | ---: |
| Total tokens | 105,206 | 52,898 |
| Tokens / word | 5.152 | 2.590 |
| Chars / token | 1.216 | 2.419 |
| Fit within `128` context window | 25.10% | 100.00% |

## 4. Migration Plan Note

- The active `501`-token tokenizer severely fragments Roman Hinglish (`5.15` tokens/word, `1.22` chars/token).
- The experimental tokenizer cuts sequence length nearly in half (**46.8% fewer tokens**) with zero UNKs and lossless UTF-8 round-tripping.
- Any future tokenizer migration must keep raw byte IDs `0–255` and special token IDs `256–259` unchanged and re-initialize/train model embeddings from scratch after corpus scaling.
