# Phase 31 — Tokenizer Readiness Audit & Retraining Plan

> **Date:** `2026-12-24`
> **Machine-Readable Audit:** [tokenizer_readiness.json](../data/audits/hinglish/tokenizer_readiness.json)
> **Status:** Read-only audit — **`data/tokenizer/tokenizer.json` was NOT modified or retrained.**

---

## 1. Current Tokenizer State

| Property | Current Value | Target |
| --- | ---: | ---: |
| Active vocab size | **`501`** | **`8000`** |
| Special token IDs | `pad=256`, `unk=257`, `bos=258`, `eos=259` | **Preserve unchanged** |
| UTF-8 lossless round-trip | **PASS** (5/5 probes) | PASS |

## 2. Live Compression Probes (Current 501-Token Sample Vocab)

| Probe Text | Chars | Tokens | Chars / Token |
| --- | ---: | ---: | ---: |
| `Hello, how are you doing today?` | `31` | `23` | `1.35` |
| `Bhai kya haal hai? Aaj ka plan kya hai?` | `39` | `35` | `1.11` |
| `Mujhe simple words mein explain kar.` | `36` | `29` | `1.24` |
| `This concept samajhna kaafi easy hai.` | `37` | `33` | `1.12` |
| `SQLite FTS5 & Python 3.11 — test (100%).` | `40` | `36` | `1.11` |

> **Diagnosis:** The current sample tokenizer runs at **~1.1–1.3 chars/token** (nearly raw bytes), slashing effective context length by ~3× and wasting ~93.7% of the `8000`-token embedding table.

## 3. Retraining Plan (Execute Only After Approved Corpus Is Ready)

1. Wait until the **approved** English + Roman Hinglish corpus reaches a realistic mix (closer to `70%` EN / `30%` Roman Hinglish) inside `data/manifest.json`.
2. Export the approved `train.jsonl` split text into a clean UTF-8 `.txt` corpus.
3. Retrain `BPETokenizer` targeting **`8000`** active tokens while keeping `DEFAULT_SPECIAL_TOKENS` at `256..259`:
   ```powershell
   python -m bhondu_ai.tokenizer.train_tokenizer --corpus data/processed/<approved_run>/tokenizer_train.txt --output data/tokenizer --vocab-size 8000 --min-frequency 2 --seed 42
   ```
4. Re-run the 5 probes above and confirm compression improves to **~3.2–4.2 chars/token** with lossless UTF-8 round-trip, contractions, spelling variants, and technical terms intact.
